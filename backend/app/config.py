"""Configuração da aplicação, lida das variáveis de ambiente e do arquivo `.env`.

Prioridade: variável de ambiente real > arquivo `.env` (na raiz do projeto) > valor padrão.
Caminhos relativos (DATA_DIR e banco SQLite) são resolvidos a partir da raiz do projeto,
para o programa funcionar igual não importa de qual pasta ele seja iniciado.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

from dotenv import dotenv_values

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ENV_FILE = PROJECT_ROOT / ".env"

VALID_ENVS = ("development", "test", "production")
# Valores de exemplo do .env.example: aceitos no desenvolvimento, recusados em produção.
PLACEHOLDER_VALUES = frozenset({"troque-por-um-texto-aleatorio-longo", "troque-esta-senha"})
DEV_SECRET_KEY = "dev-only-insecure-secret-key"
SQLITE_PREFIX = "sqlite:///"
# "fake" (respostas roteirizadas) só é aceito em APP_ENV=test: nunca simula IA de verdade.
# gemini, groq e openrouter: serviços na internet com uso gratuito (D-054; ver providers/free_services.py).
FREE_SERVICE_KEYS = {"gemini": "GEMINI_API_KEY", "groq": "GROQ_API_KEY", "openrouter": "OPENROUTER_API_KEY"}
FREE_SERVICE_KEY_URLS = {"gemini": "https://aistudio.google.com/apikey", "groq": "https://console.groq.com/keys",
                         "openrouter": "https://openrouter.ai/keys"}
AI_PROVIDERS = ("ollama", "openai_compat", *FREE_SERVICE_KEYS, "fake")


class ConfigError(Exception):
    """Configuração inválida. A mensagem diz qual variável corrigir."""


@dataclass(frozen=True)
class Settings:
    app_env: str
    data_dir: Path
    database_url: str
    ollama_base_url: str
    ollama_think: bool  # deixa modelos como o gemma4 "pensarem" antes de responder (mais lento)
    openai_compat_base_url: str | None
    openai_compat_paid: bool  # o servidor no formato OpenAI cobra? (padrão: sim, por segurança)
    ai_provider: str
    ai_model: str | None  # None: usa o primeiro modelo instalado no provedor
    ai_temperature: float
    ai_max_output_tokens: int
    ai_context_window: int
    ai_timeout_seconds: float
    # Motor de regras nos turnos (intérprete + operações). Desligar = só narração (1 chamada à IA).
    ai_mechanics: bool
    ai_json_attempts: int  # tentativas quando a IA devolve JSON inválido (D-008)
    ai_summary_every: int  # a cada quantos turnos a IA resume a história (0 = nunca)
    ai_simulation_minutes: int  # tempo mínimo passado num turno para simular o mundo fora de cena (0 = nunca)
    auto_snapshot_every: int  # snapshot automático da campanha a cada N turnos concluídos (0 = nunca)
    ai_spend_limit_per_session: Decimal
    image_provider: str
    frontend_dist: Path | None  # pasta do frontend compilado servida pelo backend (hospedagem); None = desligado
    # Segredos: repr=False impede que apareçam em logs ou mensagens de erro.
    secret_key: str = field(repr=False)
    admin_password: str | None = field(repr=False)
    openai_compat_api_key: str | None = field(repr=False)
    free_service_api_key: str | None = field(repr=False)  # chave do serviço gratuito escolhido (Gemini, Groq...)
    anthropic_api_key: str | None = field(repr=False)
    image_api_key: str | None = field(repr=False)


def load_settings(
    environ: Mapping[str, str] | None = None,
    env_file: Path | None = DEFAULT_ENV_FILE,
) -> Settings:
    """Monta as configurações. `environ` e `env_file` existem para os testes."""
    values: dict[str, str] = {}
    if env_file is not None and env_file.is_file():
        values.update({k: v for k, v in dotenv_values(env_file).items() if v is not None})
    values.update(os.environ if environ is None else environ)

    def get(key: str, default: str | None = None) -> str | None:
        value = values.get(key, "").strip()
        return value or default

    app_env = get("APP_ENV", "development")
    if app_env not in VALID_ENVS:
        raise ConfigError(f"APP_ENV={app_env!r} inválido. Use um de: {', '.join(VALID_ENVS)}.")

    data_dir = _resolve_path(get("DATA_DIR", "./data"))
    database_url = _resolve_sqlite_url(
        get("DATABASE_URL") or SQLITE_PREFIX + (data_dir / "rpg.db").as_posix()
    )

    ai_provider = get("AI_PROVIDER", "ollama")
    if ai_provider not in AI_PROVIDERS:
        raise ConfigError(f"AI_PROVIDER={ai_provider!r} inválido. Use um de: {', '.join(AI_PROVIDERS)}.")
    if ai_provider == "fake" and app_env != "test":
        raise ConfigError("AI_PROVIDER=fake só pode ser usado nos testes automatizados (APP_ENV=test).")

    openai_compat_paid = _parse_bool("OPENAI_COMPAT_PAID", get("OPENAI_COMPAT_PAID", "true"))
    if ai_provider == "openai_compat":
        if not get("OPENAI_COMPAT_BASE_URL"):
            raise ConfigError("AI_PROVIDER=openai_compat precisa de OPENAI_COMPAT_BASE_URL (ex.: http://localhost:1234/v1).")
        if openai_compat_paid:
            # D-053: sem controle de gasto implementado, serviço pago nenhum é usado sem autorização do dono.
            raise ConfigError("Serviços de IA pagos ainda estão bloqueados: o controle de gasto não existe. "
                              "Para um servidor gratuito ou local no formato OpenAI (LM Studio, llama.cpp, "
                              "Ollama em /v1), use OPENAI_COMPAT_PAID=false.")

    free_service_api_key = None
    if ai_provider in FREE_SERVICE_KEYS:
        key_name = FREE_SERVICE_KEYS[ai_provider]
        free_service_api_key = get(key_name)
        if not free_service_api_key:
            raise ConfigError(f"AI_PROVIDER={ai_provider} precisa da chave {key_name} no .env. "
                              f"Crie uma de graça em {FREE_SERVICE_KEY_URLS[ai_provider]}.")
        model = get("AI_MODEL")
        if ai_provider == "openrouter" and model and not model.endswith(":free"):
            raise ConfigError(f"AI_MODEL={model!r} não é gratuito na OpenRouter (só nomes terminados em ':free'). "
                              "Modelos pagos estão bloqueados.")

    image_provider = get("IMAGE_PROVIDER", "none")
    if image_provider not in ("none", "fake"):
        raise ConfigError(f"IMAGE_PROVIDER={image_provider!r} inválido. Por enquanto só existe 'none' (desligado).")
    if image_provider == "fake" and app_env != "test":
        raise ConfigError("IMAGE_PROVIDER=fake só pode ser usado nos testes automatizados (APP_ENV=test).")

    frontend_dist = _resolve_path(get("FRONTEND_DIST")) if get("FRONTEND_DIST") else None
    if frontend_dist is not None and not (frontend_dist / "index.html").is_file():
        raise ConfigError(f"FRONTEND_DIST={frontend_dist} não tem index.html. Rode 'npm run build' no frontend.")

    secret_key = get("APP_SECRET_KEY")
    admin_password = get("ADMIN_PASSWORD")
    if app_env == "production":
        _require_real_secret("APP_SECRET_KEY", secret_key)
        _require_real_secret("ADMIN_PASSWORD", admin_password)

    return Settings(
        app_env=app_env,
        data_dir=data_dir,
        database_url=database_url,
        ollama_base_url=get("OLLAMA_BASE_URL", "http://localhost:11434"),
        ollama_think=_parse_bool("OLLAMA_THINK", get("OLLAMA_THINK", "false")),
        openai_compat_base_url=get("OPENAI_COMPAT_BASE_URL"),
        openai_compat_paid=openai_compat_paid,
        ai_provider=ai_provider,
        ai_model=get("AI_MODEL"),
        ai_temperature=_parse_number("AI_TEMPERATURE", get("AI_TEMPERATURE", "0.8"), float, 0, 2),
        ai_max_output_tokens=_parse_number("AI_MAX_OUTPUT_TOKENS", get("AI_MAX_OUTPUT_TOKENS", "1024"), int, 16, 1_000_000),
        ai_context_window=_parse_number("AI_CONTEXT_WINDOW", get("AI_CONTEXT_WINDOW", "8192"), int, 512, 10_000_000),
        ai_timeout_seconds=_parse_number("AI_TIMEOUT_SECONDS", get("AI_TIMEOUT_SECONDS", "600"), float, 1, 86_400),
        ai_mechanics=_parse_bool("AI_MECHANICS", get("AI_MECHANICS", "true")),
        ai_json_attempts=_parse_number("AI_JSON_ATTEMPTS", get("AI_JSON_ATTEMPTS", "2"), int, 1, 5),
        ai_summary_every=_parse_number("AI_SUMMARY_EVERY", get("AI_SUMMARY_EVERY", "8"), int, 0, 100),
        ai_simulation_minutes=_parse_number("AI_SIMULATION_MINUTES", get("AI_SIMULATION_MINUTES", "360"), int,
                                            0, 10_000_000),
        auto_snapshot_every=_parse_number("AUTO_SNAPSHOT_EVERY", get("AUTO_SNAPSHOT_EVERY", "20"), int, 0, 10_000),
        ai_spend_limit_per_session=_parse_spend_limit(get("AI_SPEND_LIMIT_PER_SESSION", "0")),
        image_provider=image_provider,
        frontend_dist=frontend_dist,
        secret_key=secret_key or DEV_SECRET_KEY,
        admin_password=admin_password,
        openai_compat_api_key=get("OPENAI_COMPAT_API_KEY"),
        free_service_api_key=free_service_api_key,
        anthropic_api_key=get("ANTHROPIC_API_KEY"),
        image_api_key=get("IMAGE_API_KEY"),
    )


def _resolve_path(raw: str) -> Path:
    path = Path(raw)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()


def _resolve_sqlite_url(url: str) -> str:
    """Torna absoluto o caminho de um banco SQLite relativo. Outros bancos ficam como estão."""
    if not url.startswith(SQLITE_PREFIX):
        return url
    raw_path = url[len(SQLITE_PREFIX):]
    if raw_path in ("", ":memory:"):
        return url
    return SQLITE_PREFIX + _resolve_path(raw_path).as_posix()


def _parse_spend_limit(raw: str) -> Decimal:
    try:
        limit = Decimal(raw)
    except InvalidOperation:
        raise ConfigError(f"AI_SPEND_LIMIT_PER_SESSION={raw!r} não é um número.") from None
    if not limit.is_finite() or limit < 0:
        raise ConfigError("AI_SPEND_LIMIT_PER_SESSION deve ser um número maior ou igual a 0.")
    return limit


def _parse_bool(name: str, raw: str) -> bool:
    lowered = raw.strip().lower()
    if lowered in ("1", "true", "sim", "yes", "on"):
        return True
    if lowered in ("0", "false", "nao", "não", "no", "off"):
        return False
    raise ConfigError(f"{name}={raw!r} inválido. Use true ou false.")


def _parse_number(name: str, raw: str, kind: type, minimum: float, maximum: float):
    try:
        value = kind(raw)
    except ValueError:
        raise ConfigError(f"{name}={raw!r} não é um número válido.") from None
    if not minimum <= value <= maximum:
        raise ConfigError(f"{name} deve estar entre {minimum} e {maximum}.")
    return value


def _require_real_secret(name: str, value: str | None) -> None:
    if not value or value in PLACEHOLDER_VALUES:
        raise ConfigError(f"{name} precisa de um valor próprio em produção (não o do exemplo).")
