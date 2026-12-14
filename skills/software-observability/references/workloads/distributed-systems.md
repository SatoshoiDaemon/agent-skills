# Sistemas distribuídos

Mapeie fronteiras de confiança/protocolo, relações assíncronas, retries, batch, fan-out/fan-in e fontes de relógio. Use contexto W3C em HTTP e envelope explícito para filas quando tracing ou correlação distribuída resolver uma pergunta concreta. Primeiro verifique se correlation IDs e logs existentes bastam. Conte span volume, buffer tail-sampling e suporte a contexto em bibliotecas. Sinais em regiões/serviços distintos podem ter política de retenção e dados diferentes; preserve partial traces como parciais.
