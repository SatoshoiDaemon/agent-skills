# Engenharia de logs e eventos

## Modelagem

Prefira um evento estruturado, estável e semântico a texto livre por etapa. Campos comuns: timestamp com timezone/UTC, severity, event name, service/process, versão/deploy, operação, duração e resultado; request/correlation/causation/trace IDs quando necessários. Identificadores devem ser opacos, delimitados e não carregar PII. Não registre automaticamente payloads, tokens ou objetos inteiros.

Use níveis com semântica documentada (debug/trace para diagnóstico temporário, info para eventos operacionais significativos, warn para condição recuperável que requer atenção, error para operação falha). Nível não equivale a alerta; erro recuperado por retry não significa indisponibilidade. Registre causa e contexto limitado ao que ajuda a diferenciar hipótese.

Distinga:

- **Log operacional**: estado de runtime/dependência e acontecimentos úteis à operação; pode ser amostrado ou retido por janela conforme objetivo.
- **Evento de negócio**: fato de domínio, como pagamento aceito ou reconciliação divergente; possui nome e semântica estáveis, normalmente sem payload desnecessário.
- **Auditoria**: trilha de ação, autor, alvo, tempo e resultado com controle de integridade, acesso e retenção; precisa de garantias próprias e não deve depender de exporter best-effort.

Não trate logs operacionais como fonte financeira autoritativa nem registros de auditoria como debugging irrestrito.

## Contexto e acontecimentos

Use request ID para uma fronteira de requisição; correlation ID para juntar a mesma operação entre contextos; causation ID para identificar o evento que originou outro; trace/span IDs quando há distributed tracing. Não confunda IDs nem gere ID novo em cada camada. Para filas, inclua identificador de job, tentativa, idade/tempo de processamento e evento original, evitando incluir corpo sensível.

Logue transições, erros finais, retries relevantes, startup/shutdown, degradação e eventos de domínio que respondem a perguntas. Evite log por linha ou por cada caminho feliz sem consumidor definido. Agrupe causas repetidas e preserve contadores/agregados que mantenham a frequência.

## Volume e transporte

Defina rotação/retention, compressão, limite de tamanho, sampling/rate-limit, deduplicação e acesso. Sampling indiscriminado pode remover erro raro; preserve uma amostra completa do evento de erro de alta severidade se a política permitir, além de contadores totais não amostrados. Determine se stdout é coletado/retido pela plataforma antes de escrever arquivos próprios.

Logging síncrono pode bloquear por I/O e serialização; logging assíncrono pode perder dados, acumular fila ou adicionar complexidade. Use buffers limitados e política explícita no overload. Para telemetria diagnóstica, prefira perder dados de forma mensurável a bloquear o trabalho crítico; para auditoria, use caminho persistente com garantias separadas.

## Segurança e qualidade

Redija secrets, tokens, senhas, dados financeiros e PII em origem. Encode dados não confiáveis para não permitir CR/LF ou log injection. Não exponha stack trace em respostas públicas. Limite valores, proteja endpoint de diagnóstico e valide schema. O [auditor heurístico do obs-kit](../scripts/README.md) detecta alguns padrões; não prova ausência de vazamento.
