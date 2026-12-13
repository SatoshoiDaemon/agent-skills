# Distributed tracing

## Modelo

Um trace representa uma operação relacionada ao longo do tempo; span representa uma unidade de trabalho com trace/span ID, parent quando há relação causal hierárquica, início/fim, status, atributos/eventos limitados e links opcionais para trabalho associado. Modelos parent-child não expressam toda causalidade: fan-out/fan-in, batches, eventos independentes e retry podem precisar de links ou atributos de tentativa.

Propague contexto W3C `traceparent` (e `tracestate` interoperável onde usado) através de limites HTTP; use formato apropriado para protocolo de fila. Ao publicar job, propague contexto como metadados, não inclua PII em baggage. Valide entrada externa e trate contexto como não confiável; não autorize operações com base em trace ID.

## Quando usar

Tracing vale quando é necessário localizar espera e dependências através de componentes que não podem ser correlacionados adequadamente com IDs e logs existentes. Um request ID estável, logs estruturados com duração e eventos de operação podem bastar num monólito ou em poucos processos. Trace não substitui logs de contexto nem métricas agregadas.

Instrumente fronteiras e chamadas que respondem a perguntas: servidor, cliente HTTP/DB, fila, worker, cache ou integração externa. Não crie span em cada função. Defina convenção para nomes e atributos sem payload/secret; não grave parâmetros SQL com dados pessoais.

## Assíncrono e tempo

Para filas, registre publish, receive, schedule, retry, tentativa e conclusão com relação causal explícita. Jobs longos podem precisar de spans por etapa ou links ao invés de um span aberto indefinidamente. Em fan-out, diferencie duração de parede e duração somada; filhos paralelos podem sobrepor-se. Relógios distribuídos têm skew e resolução diferentes: pequenas inversões temporais não provam execução impossível nem causalidade. Prefira timestamp local e relações de contexto.

## Sampling e traces parciais

Head-based sampling decide cedo e economiza sobrecarga, mas erro raro pode ser descartado antes de conhecido. Tail-based sampling escolhe após ver resultado/latência, requer buffer e coordenação adicionais. Probability/adaptive sampling depende de representatividade e regra explícita; mantenha contadores agregados para a população. Política pode preservar erros/latência alta se dados e orçamento permitirem, sem prometer cobertura integral.

Sampling por serviços divergentes, contexto faltante, retries e expiração do buffer podem produzir trace parcial. Sinalize span ausente, operação sem parent e timestamps inconsistentes; não reconstrua uma causalidade inexistente. Explique custo, taxa esperada, erro de amostragem e quais populações ficam sem visibilidade.

## Ferramenta local

`obs-kit traces` aceita o formato compacto documentado em [scripts/README.md](../scripts/README.md) e uma estrutura comum de `resourceSpans/scopeSpans/spans` OTLP JSON. Calcula duração, relações, erros, fan-out e uma estimativa de cadeia mais longa sob timestamps recebidos. Isso não prova o caminho crítico em relógios distribuídos nem valida todo o protocolo OTLP.
