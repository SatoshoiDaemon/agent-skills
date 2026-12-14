# Estimativa de orçamento mensal de CI/CD

**Unidade do limite:** minutos faturáveis/mês. **Limite padrão:** 2.000. Um valor aprovado diferente exige registro da autorização explícita e não é inferido de uso atual.

## Entradas
- Período/base observada e fonte:
- PRs e commits por mês:
- Pushes/merges/releases/deploys por mês:
- Jobs agendados, auditorias e manutenção:
- Matriz efetivamente executada por evento:
- Duração observada por job (amostra, percentil, dispersão):
- Retries/falhas/cancelamentos e parte média executada antes do cancelamento:
- Multiplicador de cobrança por plataforma/OS/runner:
- Reserva explícita para tráfego inesperado:
- Custos e capacidade de runners próprios:

## Método e hipóteses
Descreva a fórmula e como workflows reutilizáveis são expandidos por chamada. Liste hipóteses por campo; não conte cache como economia sem medição. Para dados insuficientes, use intervalos e cenários; unknown não equivale a zero.

| Workload | ocorrências/mês (baixo/central/alto) | jobs por ocorrência | média de minutos/job | retry/cancelamento | multiplicador | faturáveis baixo/central/alto |
| --- | --- | --- | --- | --- | --- | --- |
| CI de PR | | | | | | |
| CI de push/merge | | | | | | |
| deploy/release | | | | | | |
| scheduled/security | | | | | | |
| manutenção | | | | | | |
| inesperado/reserva | | | | | | |

## Resultado e qualidade gate
- Total projetado (baixo/central/alto): ___ / ___ / ___ minutos faturáveis/mês.
- Reserva separada: ___ minutos / ___%.
- Minutos realmente computados estimados:
- Elapsed time percebido por execução e fila:
- Conclusão: aprovado somente se a projeção exigida pela política for ≤ orçamento autorizado.
- Resultado de quality gate e comando/versão usados:
- Lacunas que podem alterar a conclusão:
