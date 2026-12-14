# Investigação de incidentes

## Sequência de triagem

1. **Impacto**: defina início/fim aproximado, regiões/tenants/operações e severidade percebida. Confirme com sinal de serviço ou negócio independente.
2. **Escopo e timeline**: reúna logs, métricas, traces, deploys, configuração e eventos fornecidos manualmente. Preserve origem, timestamp bruto, timezone, ingestão e incerteza. Normalizar horário não torna timestamps precisos.
3. **Mudanças e dependências**: compare janela compatível antes/depois; verifique deploy, feature flag, tráfego, filas, database/cache, integração e limites do host. Correlação temporal abre hipótese, não prova causalidade.
4. **Hipóteses**: escreva “se X, então veremos Y”; selecione a observação mais barata que diferencia X de alternativas. Não gere coleta nova de alto volume durante incidente sem controlar impacto.
5. **Mitigue**: rollback, feature disable, rate limit, fallback ou drenagem se autorizado e seguro. Confirme recuperação do usuário e do backlog, não apenas health check verde.
6. **Resolva e preserve**: verifique transações pendentes, duplicatas, perdas, retries e reconciliação. Registre sintomas, fatos, hipótese confirmada/pendente, fatores contribuintes e próximos passos em runbook/playbook ou postmortem proporcional. Preserve evidência necessária sob controles de acesso/retention.

## Perguntas por sintoma

| Sintoma | Primeiras evidências | Hipóteses a distinguir | Recuperação observável |
| --- | --- | --- | --- |
| Aplicação indisponível | probe externa, readiness/liveness, logs de startup, deploy e plataforma | inicialização, recurso, rede, dependência, erro de rota | fluxo sintético e tráfego normal retomados |
| Latência elevada | p50/p95/p99 e taxa por operação, fila/idade, spans disponíveis | serviço próprio, pool, dependência, serialização, espera/fila | distribuição volta ao objetivo com volume comparável |
| Erros crescentes | taxa e classe de erro, códigos de dependência, versão | bug/regressão, overload, auth/config, retry storm | erros de usuário/dependência descem e backlog estabiliza |
| Memória alta | RSS, heap, GC, limite/OOM, série por processo | leak, cache, fila, tráfego/carga, coleta de heap | estabiliza sob carga representativa, sem OOM; evite limite arbitrário |
| CPU alta | utilização, throttling, event loop, throughput, latency e fila | saturação ou trabalho produtivo, loop, retry, profile | latência/fila/erros melhores; CPU isolada não define sucesso |
| Worker interrompido | último progresso, jobs em voo, restart/exit, heartbeat útil | crash, bloqueio, poison message, limite/lease | job conclui ou é reprocessado sem duplicar efeito |
| Fila acumulando | ingress/egress, tamanho, idade mais antiga, retries | capacidade, downstream, concorrência, poison job | idade e profundidade diminuem sem sobrecarregar destino |
| Integração instável | timeout, status/latência, retries, circuit breaker | indisponibilidade externa, quota, rede, credencial | taxa de falha e backlog recuperados com retry bounded |
| Job periódico falhou | horário esperado, última execução/conclusão, estado e saída | scheduler, falha silenciosa, lock, dado de entrada | próxima execução confirma saída correta e reconciliação |
| Após deploy | anotação/versão, rollout, comparação canary e erros | código, config, migração, dependência, tráfego | rollback/correção e SLI restaurados por versão |
| Só alguns usuários | segmento permitido, operação, versão/plataforma, IDs pseudônimos | dado/estado, região, permissão, caminho alternativo | grupo afetado consegue concluir sem expor PII |
| Falha intermitente | amostra preservada, correlation ID, timestamps, rate e sampling | race, timeout, carga, retries, clock | repetição reproduzível ou taxa cai com explicação e guardrail |
| Sucesso aparente sem resultado | evento de negócio, outbox/ledger, estado final e reconciliação | resposta prematura, commit, job perdido, idempotência | estado final correto e saldo/contagem reconciliados |

Critério de encerramento inclui recuperação para usuários, processamento de trabalho pendente, integridade de dados, ausência de recorrência imediata e observação pós-mitigação adequada. Postmortem deve focar sistema/fatores e evidência, não culpa.

## Ferramenta local

`obs-kit timeline` mescla fontes JSON sem descartar fonte, timezone original ou notas de incerteza. A ordenação cronológica é aproximação se relógios não sincronizados; mantenha intervalo e sequência causal quando disponíveis.
