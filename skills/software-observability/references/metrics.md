# Engenharia de métricas

## Tipo e semântica

- **Counter**: acumula eventos/quantidade monotonicamente até reset/restart; consulte taxa sobre uma janela e detecte reset/gap.
- **Gauge**: estado observado que pode subir ou cair (fila atual, conexões ativas, bytes residentes). Não aplique taxa como se fosse contador.
- **Histogram**: acumula contagens por buckets e soma/contagem; permite agregação distribuída e estimativa de quantis conforme buckets/resolução.
- **Summary/distribution**: resumo ou distribuição calculada pelo SDK/backend; quantis pré-calculados em um nó frequentemente não podem ser agregados corretamente entre nós.

Defina unidade base, nome, evento contado, dimensões e janela. Use rate para taxa; ratio para proporção com numerador/denominador e tratamento de zero; exponha reset e falta de amostra. Diferencie temporality cumulative e delta. Exemplars podem ligar uma observação de histograma a um trace amostrado sem tornar o trace um label de todas as séries; confirme suporte/custo e não exponha identificador sensível. Não compare unidades, janelas ou populações diferentes.

## Distribuição e agregação

Média não descreve distribuição ou tail. Não calcule média de percentis: p95 de duas populações não se combina por média. Agregue buckets/observações compatíveis e depois estime o quantil. Documente erro de quantile approximation e buckets para as faixas de latência que importam. Heatmap/histograma preserva mais forma do que alguns quantis, com custo adicional.

## Cardinalidade e dimensões

Uma série temporal normalmente corresponde a uma combinação única de nome e atributos/labels. Enumerações limitadas (método, resultado, classe de erro) são dimensões candidatas; IDs de usuário, request, sessão, URL arbitrária, SQL ou exceção livre tendem a ser não limitados. Não os transforme em labels sem cálculo e evidência. Use logs/traces/dados de negócio para alta cardinalidade se necessário, com controles de privacidade.

Calcule valores observados, combinações efetivas, teorias de produto cartesiano e crescimento por dimensão separadamente. O produto teórico pode superestimar por combinações impossíveis; amostra curta pode subestimar crescimento. Histograms multiplicam séries conforme buckets, ainda que alguns formatos agreguem de outro modo. Defina orçamento e comportamento de overflow.

## Métricas a considerar

Requisições e negócios: volume, conclusão, erro, duração, operações em voo, abandono, pendências e reconciliação. Runtime/infra: CPU e throttling, RSS/heap/GC, event-loop/thread pool, file descriptors, disco/I/O, rede, conexões, limites de container, reinícios/OOM e saúde do deploy. Dependências (HTTP, banco, cache): latência/erro/timeouts, pool/limite, retries. Filas: profundidade, idade do trabalho mais antigo, ingress/egress, rejeições, duração por classe. Experiência: sucesso e latência do fluxo de ponta a ponta, freshness, correctness, completeness e durability. Selecione somente as que apoiam decisão.

Métrica operacional de processo de negócio (taxa de conclusão, falha de integração, reconciliação) não é automaticamente product analytics nem auditoria. Product analytics estuda adoção/uso; auditoria exige trilha atribuível e controlada. Não transforme observabilidade em coleta indiscriminada de comportamento pessoal.

## RED, USE, percentis

RED organiza taxa, erros e duração de operações; USE organiza utilização, saturação e erros de recurso. Alta utilização sozinha não significa saturação: procure filas, throttling, aumento de espera, erro e objetivo do serviço. Golden signals ajudam a orientar visão inicial, mas não substituem resultado de negócio.

Métrica em memória ajuda diagnóstico no processo, mas não oferece histórico ou disponibilidade após restart. Métrica da hospedagem pode bastar; cheque resolução, retenção, dimensões, atualização e semântica antes de duplicar coleta.
