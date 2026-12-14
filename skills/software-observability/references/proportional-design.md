# Projeto proporcional

## Descoberta mínima

Antes de sugerir mudanças, documente o suficiente para decidir: componentes e fronteiras; tráfego, concorrência e volume; operações críticas; impacto e tolerância a falha; disponibilidade requerida; runtime e limites de hospedagem; telemetria já existente; retenção/consulta; equipe, orçamento e obrigações de dados. Não transforme perguntas genéricas em bloqueio: prossiga com hipóteses explícitas e pergunte apenas quando a resposta alterar materialmente a recomendação.

## Matriz pergunta-sinal

Mantenha uma tabela curta:

| Pergunta operacional | Processo/usuário afetado | Sinal atual e fonte | Lacuna demonstrada | Mudança mínima | Custo/risco | Como validar |
| --- | --- | --- | --- | --- | --- | --- |

Se não há impacto conhecido ou pergunta sem resposta, registre a incerteza e investigue antes de instalar uma ferramenta. Não crie dashboards ou alertas sem uma linha correspondente.

## Comparar alternativas

Para cada requisito, teste primeiro recursos atuais, hospedagem, runtime e sistema operacional; em seguida instrumentação e bibliotecas no processo, integrações compartilhadas e por fim serviços dedicados. Compare custo total: CPU, memória, I/O, tráfego, latência, armazenamento, retenção, ingestão, consultas, implementação, manutenção, upgrades, segurança, indisponibilidade e risco de fornecedor. “Open source” reduz algumas licenças, não manutenção e capacidade.

Uma dependência de exportação deve ter timeout, fila/buffer limitado, política de descarte ou fallback, proteção contra bloqueio e visibilidade de perda. Telemetria nunca deve ocupar memória ilimitada ou travar caminhos críticos se o destino cair. Se a garantia de auditoria exigir persistência, projete-a explicitamente fora da telemetria best-effort.

## Registro de decisão

Para recomendação nova, entregue problema, evidência, opções simples consideradas, requisito, hipótese de custo, novos modos de falha, limites do ambiente, dados transmitidos, plano de rollback e validação. Marque cada estimativa e incógnita. Uma alternativa condicional não deve aparecer como requisito de implementação.

## Concluir sem stack

É aceitável concluir que métricas e logs nativos são suficientes; adicionar poucos campos de contexto; instrumentar uma transição de negócio; corrigir um health check; definir retenção; ou não fazer alteração. Uma resposta que lista lacunas sem pedir componentes pode ser melhor que uma arquitetura completa.
