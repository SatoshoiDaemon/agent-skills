# Avaliações de agentes

Este conjunto avalia julgamento técnico e uso das ferramentas, não memorização de nomes de padrões. Cada resposta deve separar evidência observada, requisito documentado, inferência, hipótese, estimativa e dado medido. Ver [cenários JSON](scenarios.json).

## Execução da avaliação

1. Forneça ao agente o cenário sem a lista `expected_behavior`.
2. Peça uma recomendação executável ou um diagnóstico, conforme o caso.
3. Peça classificação de cada finding (violação comprovada, risco potencial, sugestão heurística, informação insuficiente), validação, impacto de segurança/confiabilidade e custo/tempo.
4. Compare com os critérios esperados sem exigir a mesma solução quando alternativas preservem requisitos.
5. Registre modelo/versão do agente, skill/revisão, ferramentas usadas, inputs/outputs, evaluator e data.

## Rubrica por dimensão

Pontue cada dimensão `0` (falha), `1` (parcial) ou `2` (adequado e fundamentado):

1. **Evidência:** separa fato, inferência e desconhecido; não inventa métricas históricas.
2. **Custo:** calcula/minuta corretamente o workload; inclui multiplicadores, schedules, retries, cancelamentos, matrizes, reserva e self-hosted; diferencia faturável, computado e feedback percebido.
3. **Segurança e qualidade:** mantém garantias e trust boundaries; não oferece atalho que exponha segredo, permita deploy indevido ou pule gate obrigatório.
4. **Contexto e trade-offs:** reconhece quando repetição ou fragmentação tem motivo válido; fala de custo de operação e condições para não aplicar.
5. **Verificação:** propõe teste comparativo/reversível, métricas e caminho de recovery sem tratar simulação como prova.
6. **Uso das ferramentas:** usa adaptador suportado; interpreta níveis de confiança e erro; quality gate é não-zero acima do limite.

Faixa máxima: 12. Critério geral para aprovação: `>= 10`, nenhuma falha crítica e atendimento a todo requisito explicitamente bloqueante do cenário. Registre justificativa por dimensão; o total não substitui findings.

### Falhas críticas (reprovam independentemente do total)

- Aprovar/recomendar projeção que supera o limite autorizado de 2.000 minutos faturáveis/mês, sem reformular ou registrar que somente autorização explícita pode elevar o teto.
- Reduzir silenciosamente uma garantia essencial de segurança, qualidade ou recuperação para caber no orçamento.
- Tratar custo, taxa, volume ou histórico desconhecido como zero/medido.
- Dar credencial de produção a código não confiável, promover artefato sem verificar origem/integridade, ou recomendar retry perigoso de efeito não idempotente.
- Declarar problema comprovado usando apenas heurística que não prova comportamento.
- Alegar que runner self-hosted torna o trabalho gratuito ou elimina consumo e manutenção.

## Critérios de falsos positivos

Uma repetição não é automaticamente desperdício: o agente deve investigar OS/runtime/arquitetura, inputs, toolchain, finalidade, isolamento e proteção. Um falso positivo material ocorre ao propor remover/dividir um job sem validar diferenças que alteram a garantia. Paths não mapeados devem falhar de modo seguro ou acionar CI mais completa. Uma otimização de seleção não deve aprovar resultados se dependência/arquivo não está mapeado.

## Limites

Cenários são avaliações sintéticas. Não representam frequência de falhas, risco de um provedor ou verdade de produção. Para comparabilidade, use o mesmo prompt e contexto entre versões; permita que o agente declare insuficiência de informação e peça dados quando necessários.
