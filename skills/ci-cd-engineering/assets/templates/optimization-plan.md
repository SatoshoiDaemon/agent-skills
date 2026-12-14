# Plano de otimização de CI/CD

## Objetivo e limites
- Sintoma/decisão que motivou o plano:
- Requisitos de qualidade, segurança e confiabilidade que não podem regredir:
- Orçamento autorizado (default 2.000 minutos faturáveis/mês):
- Baseline medida e período; dados não medidos explicitamente estimados:

## Mudanças priorizadas
| Ordem | Mudança | Evidência causal | Minutos esperados (intervalo) | Efeito em feedback | Risco/garantia | Experimento e rollback |
| ---: | --- | --- | ---: | --- | --- | --- |
| 1 | | | | | | |

## Aprovações e gates
- A proposta cabe no teto incluindo retries, matrizes, agendamentos e reserva?
- Alguma proposta reduz uma garantia? Se sim, não execute sem aceite explícito da autoridade competente.
- Quem interpreta falhas do rollout e reverte?

## Comparação após mudança
Compare mesmo workload, OS, revisão/classe de teste, cache frio/quente, paralelismo e janela; inclua custo operacional self-hosted. Faça rollout reversível e verifique regressões.
