# CHANGELOG

## [0.10.0] — Linux e Gemma 4 na placa de vídeo
- O projeto agora roda no **Linux** (Arch do dono): `./instalar.sh` e `./iniciar.sh` fazem o papel dos `.cmd`.
- IA local recomendada: **`gemma4:12b`** no Ollama com Vulkan (RX 9060 XT 16 GB, 100% na placa).
- Nova opção `OLLAMA_THINK` (padrão `false`): desliga o "pensamento" de modelos como o gemma4, que deixava
  cada resposta bem mais lenta. Medido no PC do dono: 1ª jogada 99 s (inclui carregar o modelo e criar a
  ficha), "outra versão" 12 s, jogada seguinte 13 s.

## [0.9.0] — Pedidos do dono depois de testar
- **Outra versão da narração** (botão "↻ Outra versão"): reescreve o texto da última jogada sem refazer dados
  nem operações; se falhar, a anterior fica.
- **IA gratuita na internet**: `AI_PROVIDER=gemini`, `groq` ou `openrouter` (só modelos `:free`), com espera
  automática no limite de pedidos e JSON que se adapta ao modelo.
- Narrador mais coerente: recebe a cena atual (local, hora, quem está presente) e regras de ofício (vozes
  próprias, detalhes concretos, história sempre andando, sem clichês).
- Ficha inicial mais completa: 5 a 10 atributos (energia, nível/experiência quando o universo é estilo jogo),
  habilidades e itens iniciais (já equipados quando faz sentido); regra de progressão no intérprete.
- Guia do desenvolvedor/administrador: `docs/GUIA_DO_DESENVOLVEDOR.md`.
- Temporários e caches na pasta do projeto (`.tmp/`, `.cache/`), nada no disco C:.
- Testado com as chaves gratuitas do dono: Groq e Gemini funcionando; troca automática de modelo quando o
  escolhido está sobrecarregado ou sem cota; erros do Gemini legíveis; JSON da IA não é mais cortado.

## [0.8.0] — Depois da Etapa 7
- Equipamentos: itens com espaço (`slot`) e bônus; `item.equip`/`item.unequip`; um item por espaço; o bônus vale
  nos testes do motor; seção "Equipamento" na ficha.
- Classe e raça/espécie do protagonista na ficha e no contexto da IA (a preparação da campanha pede as duas).
- Provedor `openai_compat` (servidores no formato OpenAI: LM Studio, llama.cpp, Ollama /v1...); serviços pagos
  bloqueados até existir controle de gasto. Testado com o Ollama em /v1.

## [0.7.0] — Etapa 7 (concluída)
- Segurança: limite de 50 MB por pedido, bloqueio de 60 s após 5 senhas de administrador erradas.
- Snapshot automático a cada `AUTO_SNAPSHOT_EVERY` jogadas (padrão 20), mantendo os 5 automáticos mais recentes.
- Teste real de ponta a ponta com o Ollama, incluindo reinício do backend (tempos em AI_PROVIDERS.md).
- Correção: falha no snapshot automático não impede o resumo da história.
- Desempenho em campanhas longas: contagens pelo banco, índice das lembranças de NPC, missões limitadas no
  contexto da IA, snapshot automático em segundo plano; script de medição `scripts/benchmark_large_campaign.py`.
- Snapshots e exportações de versões anteriores do programa são convertidos automaticamente ao restaurar/importar.
- Hospedagem: `FRONTEND_DIST` (backend serve o frontend compilado), `Dockerfile` opcional (não testado),
  guia `docs/HOSTING.md`. Documentação final: README e `docs/GUIA_DO_JOGADOR.md`.

## [0.6.0] — Etapa 6 (concluída)
- Modo administrador e debug: interpretador próprio, sessão por senha, confirmação de destrutivos,
  auditoria, desfazer; console separado da história; comandos nunca vão para a IA.
- Snapshots por campanha, restauração sem afetar outras, cópia automática antes de destrutivos e de excluir;
  exportar e importar campanha (API e botões na lista).
- Estrutura de imagens opcionais, desligada por padrão.

## [0.5.0] — Etapa 5 (concluída)
- Configurações da campanha versionadas: experiência (modelo, criatividade, motor, mundo vivo, avisos, nome da
  janela de sistema) e conteúdo por categoria com regras fixas de segurança; tela de configurações.
- Mapa, diário e laços do ponto de vista do protagonista; coluna lateral em abas
  (Status, Missões, Conhecidos, Mapa, Diário, Laços).

## [0.4.0] — Etapa 4 (concluída)
- Avaliação, ocultação e falsificação (`knowledge.assess`, `disguise.*`); painel "Personagens conhecidos".
- Regras de morte por universo aplicadas pelo motor (permanente, desmaio, ressurreição, reencarnação, narrativa).
- Recarga de habilidades no tempo do mundo.
- Simulação de NPCs relevantes fora de cena e eventos mundiais em passagens longas de tempo.
- Teste do critério: duas campanhas com sistemas de regras muito diferentes lado a lado.

## [0.3.0] — Etapa 3 (concluída)
- Registro canônico versionado (fatos confirmados, rumores, crenças falsas); fatos iniciais e regras de morte.
- Relógio do mundo (`time.advance`), acontecimentos agendados com operações, efeitos com duração.
- Relacionamentos direcionais multidimensionais com causa e histórico.
- Conhecimento por observador e memória individual; testemunhas lembram o que viram.
- Missões (principais, secundárias, ocultas, falháveis) e diário na interface.
- Memória em camadas: resumos em segundo plano + busca FTS5 no passado, no contexto da IA.
- Geração aleatória de campanhas com rascunho no servidor, manter campos, ingredientes do motor; tela nova.
- Turmas/grupos com personalidade, objetivo, laço e atributos próprios.
- Testado com Ollama real: geração de campanha em 7–9 s.

## [0.2.0] — Etapa 2 (concluída)
- Turno em duas fases (D-013): preparação da campanha (1º turno), intérprete com JSON validado e reenvio
  do erro, motor aplica operações, narrador recebe os fatos; repetição segura via `turns.mechanics`.
- Operações condicionais (`when`) e `skill.use` (cobra custos tudo-ou-nada).
- Ficha do protagonista (API + painel "STATUS") e avisos [SISTEMA]/[TESTE]/[ALERTA] no chat.
- `AI_MECHANICS` e `AI_JSON_ATTEMPTS`; limites próprios de tokens para intérprete e preparação.
- Correção: valor "anterior" errado nas operações de atributo.
- Testado com Ollama real (`qwen2.5:1.5b`): operações aplicadas e persistidas; dados rolados pelo motor.
- Motor: `engine/dice` (sementes registradas e reproduzíveis), `engine/expressions` (fórmulas seguras, Decimal
  com 100 dígitos), `engine/rules` (definições abertas versionadas), `engine/operations` (18 operações primitivas
  com validação, savepoint por operação e registro no log).
- Tabelas: definitions, entities, entity_attributes, entity_skills, item_instances, effects, dice_rolls.
- Prompt do narrador com regras de formato mais explícitas.

## [0.1.0] — Etapa 1 (concluída)
- Subtarefa 9: Ollama 0.40.14 portátil + `qwen2.5:1.5b`; teste externo e critério da Etapa 1 verificados com IA real.
- Subtarefa 10: README com instalação e uso reais; `instalar.cmd`/`iniciar.cmd`; documentação atualizada.
- Subtarefa 8: teste de fluxo completo com reinício do programa.
- Subtarefa 7: frontend Vue 3 + Vite (lista, criação, jogo com SSE, falhas repetíveis).
- Subtarefa 6: orquestrador de turno idempotente; API de campanhas e turnos.
- Subtarefa 5: provedores (base, fake, ollama).
- Subtarefa 4: repositórios com filtro obrigatório por campaign_id.
- Subtarefa 3: SQLAlchemy + Alembic, primeira migração.
- Subtarefa 2: configuração (`app/config.py`) lendo `.env` com validação; fábrica Flask `create_app`;
  rota `GET /api/health`; erros da API em JSON. 22 testes passando.
- Subtarefa 1: `backend/pyproject.toml`, pacote `app`, ambiente virtual e pytest com teste mínimo (2 testes passando).
- Revisão da arquitetura contra a SPEC: decisões D-011 a D-016 (Python 3.13, transações curtas,
  narrar depois de resolver, backups por campanha, ordem explícita de turnos, pastas criadas sob demanda).
- Ramo Git principal renomeado para `main`.

## [0.0.1] — Etapa 0
- Documentação inicial de arquitetura, banco de dados, decisões, requisitos, provedores e comandos administrativos.
- Sem código ainda.
