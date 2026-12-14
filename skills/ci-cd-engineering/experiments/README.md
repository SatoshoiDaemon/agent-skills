# Experimentos reproduzíveis

Os experimentos abaixo são **simulados**. Entradas e saídas ilustrativas não são histórico Olympus, cobrança real, benchmarks de runner nem promessa de economia. Use execuções reais, provider billing exports e durações por job para substituir as entradas hipotéticas antes de tomar decisão.

## Executar

Requisitos: Python 3.10+, apenas biblioteca padrão.

```bash
python experiments/run_matrix.py --input experiments/monthly-budget.json
python experiments/run_matrix.py --input experiments/architecture-tradeoffs.json
```

Cada comando imprime um JSON determinístico para stdout. Erros de entrada retornam JSON de erro e exit code `2`. `budget_exceeded` indica se minutos faturáveis estimados excedem o valor informado. A matriz contém intencionalmente cenários aprováveis e reprováveis; portanto, o simulador de experimentos termina com sucesso para permitir comparar a matriz. Use o avaliador de orçamento quality-gate da pasta `scripts/` para decidir um plano autorizado específico.

## Modelo de entrada

- `workloads[].events`: execuções/mês por classe de evento, inteiros informados/estimados. Eventos são valores agregados, sem inferência de overlap.
- `failure_rate` e `retry_attempts`: modelo linear de tentativas esperadas `1 + rate × retries`; não modela cadeia real de falha nem retry por tipo de erro.
- `cancelled_fraction` e `cancelled_work_fraction`: fração de execuções canceladas e trabalho médio já consumido nelas.
- `pipelines[].triggers`: soma as frequências nomeadas; `overlap_runs_suppressed` é uma contagem explícita de sobreposição esperada, não inferida pelo script.
- `jobs[].minutes` e `instances`: duração por instância; instâncias modelam shards/matrizes como trabalho agregado.
- `needs`: DAG usado para caminho crítico ideal sem fila. Paralelismo máximo é ilimitado; o simulador não agende por pool.
- `billing_multiplier` e `billing_quantum_minutes`: política de cobrança que a pessoa fornecedora deve pesquisar para o provedor/OS/runtime real. Zero quantum significa sem arredondamento.
- Runner self-hosted exige `cost_per_compute_minute`. O valor é custo operacional sintético por minuto de computação, não currency quotation; taxa ausente é erro, não zero.

O resultado separa:

- **Minutos computados estimados:** duração de todos os jobs/instâncias, multiplicada pelo volume esperado de tentativas e pela fração de trabalho executada antes do cancelamento.
- **Minutos faturáveis estimados:** minutos por job após quantum de cobrança declarado e multiplicador declarado. Inclui efeito de tentativa/cancelamento da aproximação.
- **Feedback percebido estimado:** caminho crítico ponderado pelo volume dos workflows `pull_request`, sem fila, provisionamento, revisão, approval ou p95. É apenas uma aproximação do tempo de espera do desenvolvedor.
- **Custo operacional self-hosted estimado:** minutos de computação multiplicados por taxa sintética informada. Não é somado a minutos faturáveis.

Não preencha unknown com zero. Para uma projeção, rode casos baixo/central/alto, explicite intervalo, reserve capacidade e confronte com períodos reais. Uma proposta que excede o limite autorizado de 2.000 minutos faturáveis/mês deve ser reformulada; não remova um controle essencial para fazer o número passar.

## Experimentos da matriz

`architecture-tradeoffs.json` mantém carga igual e troca uma ou mais características por arquitetura. Os dados são sintéticos, por isso qualquer diferença é uma hipótese sobre o que medir:

| Pergunta | Comparação e interpretação esperada |
| --- | --- |
| Jobs consolidados vs fragmentados | `consolidated-parallel` e `fragmented-parallel` executam os mesmos checks, inclusive lint; apenas o setup de ambiente se repete no segundo. A fragmentação pode continuar necessária por isolamento/permissões. |
| Paralelo vs sequencial | `consolidated-parallel` / `sequential-checks`; mesmos checks e minutos agregados; caminho crítico muda. |
| Builds repetidos vs promoção | `repeated-build` / `promoted-artifact`; manter mesmo perfil de build e comparar custo/continuidade do digest. |
| Cache frio/quente | `cold-cache-full-suite` / `warm-cache-full-suite`; apenas hipótese de duração do setup. |
| Suite integral vs dependency-aware | `warm-cache-full-suite` / `warm-cache-affected-tests`; somente a seleção de testes muda; deployment promove o mesmo tipo de artefato em ambas. Exige fallback e validação do grafo. |
| Auditoria contínua vs escalonada | `continuous-deep-audit` / `scheduled-deep-audit`; janela de detecção muda, portanto só é aceitável quando política/threat model permitem. |
| Runner hospedado vs híbrido | `consolidated-parallel` / `hybrid-isolated-runners`; mesma carga de checks/build, com 11 minutos de setup+build no runner próprio; cobrança, compute e taxa operacional aparecem separados. |
| Retry/cancelamento | `steady`, `retry-pressure`, `cancel-pressure`; mesma arquitetura em carga, varia falha/cancelamento. |
| Frequência e orçamento | `monthly-budget.json`: low/central/spike × arquitetura; confronta limites e ilustra inviabilidade. |
| Gatilhos sobrepostos | `combined-trigger-deduplicated` contém redução manual estimada em `overlap_runs_suppressed`; forneça volume observado/revisado antes de usar. |

### Saída ilustrativa observada ao executar o simulador

Classificação: **simulada**, não medida. Com o input `architecture-tradeoffs.json` e workload `steady`, as saídas principais esperadas são:

| Arquitetura | Minutos faturáveis estimados | Minutos computados estimados | Feedback PR (caminho crítico) | Decisão no teto 2.000 |
| --- | ---: | ---: | ---: | --- |
| consolidated-parallel | 1.586 | 1.584,5726 | 11 | dentro |
| fragmented-parallel | 1.946 | 1.944,2486 | 11 | dentro, com pouca margem |
| sequential-checks | 1.586 | 1.584,5726 | 20 | dentro |
| repeated-build | 1.736 | 1.734,4376 | 13 | dentro |
| promoted-artifact | 1.646 | 1.644,5186 | 13 | dentro |
| cold-cache-full-suite | 1.796 | 1.794,3836 | 15 | dentro, setup frio mais lento |
| warm-cache-full-suite | 1.571 | 1.569,5861 | 12 | dentro |
| warm-cache-affected-tests | 1.271 | 1.269,8561 | 9 | dentro, ganhos hipotéticos |
| continuous-deep-audit | 2.996 | 2.993,3036 | 27 | reprovada |
| scheduled-deep-audit | 1.196 | 1.194,9236 | 11 | dentro, atraso de detecção diferente |
| hybrid-isolated-runners | 1.256 faturáveis | 1.584,5726 | 11 | dentro, 26,37624 unidades operacionais sintéticas |

A configuração `warm-cache-affected-tests` reduz mais computação neste modelo, mas não autoriza a mudança sem medir hit rate, provar seleção correta e observar falsos negativos. Deep audit agendado não oferece a mesma latência de detecção do scan por alteração. A arquitetura híbrida reduz cobrança hospedada neste exemplo, mantém o mesmo total computado e inclui custo próprio sintético.

Para `monthly-budget.json`, os cenários baixo ficam abaixo do teto; a frequência central e a de pico ultrapassam 2.000 em todas as três opções ilustrativas, inclusive na versão otimizada. A saída é reprovar/reformular essa carga, não remover qualidade. Os valores resultam exclusivamente das premissas visíveis no JSON.

## Limites e extensão

O modelo não imita scheduler, cobrança de produto, wall-clock de runner, consumo de CPU, custo de storage/cache, reunião de eventos por revision, fila de capacidade, falha correlacionada, variação de duração, shard imbalance, fork attack, flaky tests ou proveniência. Use os modelos apenas para experimentar uma hipótese identificável. O schema da matriz é local e não substitui o schema intermediário normalizado das ferramentas da skill.
