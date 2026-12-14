# Relatório de auditoria de CI/CD

## Escopo e evidências
- Repositório/projeto e revisão analisada:
- Provedor e versão/configuração relevante:
- Arquivos/workflows incluídos e excluídos:
- Dados de execução observados, período e origem (ou “nenhum”):
- Limitações e confiança da análise:

## Resumo executivo
- Requisitos críticos preservados:
- Achados prioritários:
- Projeção mensal estimada (método e intervalo):
- Decisão de orçamento: PASS / FAIL / INSUFICIENTE; autorizado: ___ min/mês, padrão: 2.000 min/mês.

## Findings
Para cada item, use uma classificação: **violação comprovada**, **risco potencial**, **sugestão heurística** ou **informação insuficiente**.

### [ID] Título — classificação — severidade
- Evidência reproduzível (arquivo/job/condição/log/execuções):
- Regra/requisito aplicável:
- Impacto e cenário de falha:
- Causa/prova versus inferência:
- Correção mínima e trade-offs:
- Validação antes/depois:
- Minutos/risco operacional potencialmente afetados:

## Mapa da pipeline
- Gatilhos e workflows:
- Grafo de jobs e caminho crítico:
- Artefatos, digest, origem e destino:
- Trust boundaries e credenciais:
- Concorrência, cancelamentos e retries:
- Caches, chaves e invalidação:
- Runner pools e isolamento:

## Orçamento e medição
| Cenário | Execuções/mês | Minutos computados | Fator de cobrança | Minutos faturáveis | Incerteza |
| --- | ---: | ---: | ---: | ---: | --- |
| baixo | | | | | |
| central | | | | | |
| alto | | | | | |

Separar minutos faturáveis de wall-clock, CPU efetivamente consumida e espera percebida. Descrever retries, cancelamentos, matrizes, auditorias, manutenção, self-hosted e reserva.

## Recomendações e decisão
- Mudanças seguras imediatas:
- Mudanças que requerem experimento:
- Mudanças que reduzem garantia e foram rejeitadas/adiadas:
- Dono, ordem, rollback e critério de sucesso:
