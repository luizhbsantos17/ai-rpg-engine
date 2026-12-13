"""Escolhe o provedor e o modelo a partir da configuração."""

from __future__ import annotations

from app.config import Settings
from app.providers.base import AIProvider, GenerationOptions
from app.providers.errors import ModelNotFoundError
from app.providers.free_services import FREE_SERVICES
from app.providers.ollama import OllamaProvider


def build_provider(settings: Settings) -> AIProvider:
    if settings.ai_provider == "ollama":
        return OllamaProvider(settings.ollama_base_url, think=settings.ollama_think)
    if settings.ai_provider == "openai_compat":
        from app.providers.openai_compat import OpenAICompatProvider

        return OpenAICompatProvider(settings.openai_compat_base_url, settings.openai_compat_api_key,
                                    paid=settings.openai_compat_paid)
    if settings.ai_provider in FREE_SERVICES:
        from app.providers.openai_compat import OpenAICompatProvider

        service = FREE_SERVICES[settings.ai_provider]
        return OpenAICompatProvider(service.base_url, settings.free_service_api_key, paid=False, service=service,
                                    auto_fallback=not settings.ai_model)
    if settings.ai_provider == "fake":
        from app.providers.fake import FakeProvider

        return FakeProvider()
    raise ValueError(f"Provedor desconhecido: {settings.ai_provider}")


def resolve_model(provider: AIProvider, configured_model: str | None) -> str:
    """Modelo configurado em AI_MODEL ou, se vazio, o escolhido pelo provedor entre os disponíveis."""
    if configured_model:
        return configured_model
    model = provider.choose_model(provider.list_models())
    if not model:
        raise ModelNotFoundError(
            "Nenhum modelo de IA disponível. No Ollama, instale um com: ollama pull <nome-do-modelo>. "
            "Em outro servidor, defina AI_MODEL no .env."
        )
    return model


def generation_options(settings: Settings, model: str) -> GenerationOptions:
    return GenerationOptions(
        model=model,
        temperature=settings.ai_temperature,
        max_output_tokens=settings.ai_max_output_tokens,
        context_window=settings.ai_context_window,
        timeout_seconds=settings.ai_timeout_seconds,
    )
