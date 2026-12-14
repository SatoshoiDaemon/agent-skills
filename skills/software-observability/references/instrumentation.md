# Instrumentação

Instrumente pontos de decisão, fronteiras e operações com significado. Preserve contrato funcional: falha do exporter, fila cheia, timeout ou serialização inválida devem degradar a telemetria de forma limitada, sem alterar desnecessariamente o resultado da aplicação.

## Escolher abordagem

- **Manual**: semântica de negócio e transições específicas; exige disciplina de schema e testes.
- **Automática / biblioteca**: captura chamadas HTTP, DB e runtime conhecidas com menor trabalho; pode registrar dados excessivos, nomes instáveis ou métricas não úteis. Revise defaults, versão, overhead e comportamento em erro.
- **Middleware/interceptor**: contexto e resultados em fronteiras; evite duplicar spans e medir trabalho do framework como operação de negócio.
- **Plataforma/runtime**: útil para processo, limite, rede, restart e métricas que a aplicação não pode observar; confirme resolução e retenção antes de duplicar.

Instrumente, conforme necessário, entrada/saída de APIs, clientes HTTP e banco, connection pools/cache, sessões/transações, filas/workers, WebSockets, schedulers, integrações, frontend e estados de negócio. Observe timeout, retry individual, circuit breaker e fallback sem contar tentativa como sucesso final. Para cada campo, defina owner, nome, unidade, cardinalidade, dado sensível e motivo de retenção. Use `service.name`, versão e ambiente estáveis; não use IDs de instância transitórios como dimensão sem utilidade.

OpenTelemetry oferece APIs/SDKs, convenções semânticas, OTLP e componentes interoperáveis para sinais. Um Collector pode receber, processar, filtrar, amostrar e exportar; também é processo, consumo, configuração e modo de falha. Use apenas se requisito de portabilidade, processamento, múltiplos destinos ou desacoplamento justificar esse custo. Instrumentação nativa e integração direta continuam alternativas válidas.

## Propagação e limites

Propague request/correlation/trace context através de callbacks e filas explicitamente; limpe contexto ao reutilizar threads/workers. Defina fronteiras de confiança: normalize IDs recebidos, limite baggage e remova atributos sensíveis antes do armazenamento/exportação. Contexto não autentica usuários.

## Revisão operacional

Antes de habilitar em produção, revise taxa de emissão, payload, tamanho máximo, alocação, sincronização, retries, timeouts, filas limitadas, shutdown, falha parcial e sampling. Faça canário ou experimento seguro e compare impacto. Se adicionar dependência, confirme licença, release, compatibilidade, suporte e manutenção; esses detalhes mudam e devem ser verificados no momento.
