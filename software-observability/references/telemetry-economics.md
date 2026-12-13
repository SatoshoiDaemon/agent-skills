# Economia da telemetria

Antes de implantar ou aumentar coleta, estime magnitude com inputs explícitos e margem de incerteza. Uma estimativa simples pode revelar ordem de grandeza, mas não substitui benchmark nem cotação.

## Estimativas

- **Logs/dia** = eventos/s × bytes/evento × 86.400. Para retenção bruta: volume diário × dias. Armazenamento efetivo multiplica por fator de compressão, réplicas/índices e overhead, se conhecidos.
- **Traces/dia** = operações/s × spans/operação × bytes/span × 86.400 × fração amostrada. Sampling a 1% reduz volume esperado, mas pode eliminar erro raro se o critério não o preservar.
- **Métricas** = séries ativas × amostras/série/s × bytes/amostra × 86.400; séries potenciais podem crescer pelo produto de dimensões. Batching, chunks e índices mudam custo real.
- **Transferência** = bytes ingeridos antes/depois de compressão conforme caminho e billing; não suponha que compressão reduz cobrança de ingestão.
- **Custo financeiro** = preços fornecidos pelo usuário para armazenamento, ingestão, rede e consulta. Não fixe preços comerciais no script.

Ferramenta `obs-kit cost` aceita estimativas de logs, traces e métricas, retenção, compressão, sampling e preços opcionais, e explicita suas hipóteses. Considere CPU/memória/latência de instrumentação separadamente: sem medição do runtime, o estimador não inventa esses valores.

## Controles

Priorize evento conciso, dimensões limitadas, agregação local, nível de detalhe por ambiente, retenção diferenciada por classe/risco, compressão, sampling consciente, rate limit, dedup, batch e remoção de sinais sem uso. Preserve eventos de auditoria sob política própria. Faça budget de ingestão e alertas de custo se custo variável material.

Open source não é custo zero: conte HA, backup, atualização, capacidade, incidentes, segurança e equipe. Serviço comercial não é automaticamente caro: compare custo total e capacidade de operação, privacidade, lock-in, quotas e exportação. Não compare preço por GB sem incluir cardinalidade, consulta, retenção e egress.
