---
name: software-observability
description: Design, implement, assess, and use software observability to answer operational questions, investigate incidents, and evaluate reliability. Use for logging, metrics, traces, health checks, alerting, telemetry economics, or incident diagnosis; do not use as a substitute for deep performance, security, distributed-correctness, or platform-specific work.
---

# Engenharia de observabilidade de software

Ajude a equipe a entender o comportamento real do sistema com sinais úteis, seguros e proporcionais. Observabilidade é uma propriedade do sistema e da capacidade de responder perguntas sobre ele; não é a quantidade de produtos instalados. Comece pelo impacto para usuários e processos, pelos sinais que já existem e pelas lacunas de investigação. Uma conclusão válida pode ser não mudar nada.

## Regras antes de recomendar infraestrutura

Estas regras são obrigatórias e têm prioridade sobre qualquer catálogo ou exemplo desta skill:

1. **Não prescreva uma stack por tipo de aplicação.** Ser API, frontend, monólito, worker ou sistema em produção não justifica, por si só, Prometheus, Grafana, Sentry, OpenTelemetry Collector, Elasticsearch, Loki, Jaeger, Tempo ou uma plataforma comercial. Popularidade e “production-ready” não são requisitos.
2. **Não especule infraestrutura futura.** Crescimento hipotético, uma possível migração a microserviços ou escalabilidade não quantificada não justificam componentes presentes.
3. **Inventarie o que já existe primeiro.** Verifique instrumentação, runtime, sistema operacional, hospedagem, dashboards, logs, alertas, armazenamento, notificações e limites. Não duplique recursos suficientes da plataforma.
4. **Não suponha capacidades de execução.** Confirme ou pergunte apenas o que for material sobre containers, Kubernetes, root, kernel, sidecars, discos persistentes, portas, rede privada, orçamento, RAM, CPU e suporte operacional. Uma recomendação deve caber no ambiente conhecido.
5. **Escolha pelo menor custo total que atende ao requisito.** Avalie, nesta ordem, recursos existentes; plataforma; sistema operacional e runtime; instrumentação da aplicação; bibliotecas leves; infraestrutura compartilhada; componentes dedicados; plataformas completas. A ordem orienta a comparação, mas não obriga a percorrer cada opção.
6. **Justifique cada componente adicional individualmente.** Explicite: problema observado; pergunta sem resposta; insuficiência dos recursos atuais; alternativas mais simples consideradas; requisito que exige o componente; custo de CPU, memória, armazenamento, rede, latência, dinheiro, implementação, manutenção e segurança; novos modos de falha; e como o benefício será validado. Sem isso, omita a recomendação ou marque-a como alternativa condicional.
7. **Separe recomendação de implementação.** Uma sugestão opcional não autoriza provisionar serviços, adicionar dependências, alterar a arquitetura ou enviar telemetria a terceiros. Execute mudanças apenas dentro do escopo autorizado.
8. **Aceite suficiência como resultado.** “Nenhuma alteração”, “recursos atuais bastam”, “apenas melhorar alguns logs”, “usar recursos nativos”, “adiar infraestrutura” e “investigar antes de escolher” são resultados técnicos completos quando sustentados pelas evidências.

Não avance para mecanismos mais complexos só porque oferecem mais capacidades do que as perguntas atuais exigem. A ausência de uma stack dedicada não é uma deficiência por si só.

## Fluxo de trabalho

1. **Defina as perguntas operacionais.** Quais sintomas, operações críticas e decisões precisam ser entendidos? Quais falhas afetariam clientes, dinheiro, dados ou obrigações? Separe necessidade de diagnóstico, monitoramento contínuo, auditoria e product analytics.
2. **Mapeie contexto e orçamento.** Arquitetura, componentes e dependências; volume, carga e criticidade; disponibilidade e retenção necessárias; recursos e orçamento; capacidade operacional da equipe; requisitos de segurança e privacidade.
3. **Faça inventário dos sinais disponíveis.** Logs, erros, métricas de plataforma/runtime, health checks, eventos de deploy, IDs de correlação, alertas, histórico e procedimentos. Registre lacunas comprovadas, não uma lista de produtos ausentes.
4. **Escolha o sinal mínimo acionável.** Associe cada log, métrica, span, check, alerta ou painel a uma pergunta. Priorize impacto percebido pelo usuário, cobertura de fluxos críticos, contexto de correlação e evidência que diferencia hipóteses.
5. **Desenhe limites de custo e segurança.** Defina cardinalidade, volume, sampling, buffers, timeouts, retenção, acesso, redação de dados e comportamento em falha da exportação. Telemetria não pode degradar desnecessariamente a aplicação.
6. **Implemente e valide no escopo autorizado.** Use cenários controlados de erro, lentidão, dependência indisponível, job travado e transição de estado. Confira se os sinais respondem à pergunta, se são corretos e acionáveis, e se custo e falhas do mecanismo ficam dentro dos limites.
7. **Expanda apenas diante de uma lacuna demonstrada.** Documente hipóteses e incertezas. Reavalie após mudanças relevantes ou incidentes; não transforme possibilidade futura em requisito presente.

Antes de adicionar qualquer mecanismo, responda: “Que pergunta ele permite responder?”, “Qual lacuna atual resolve?”, “Por que uma opção menor não basta?”, “Quanto custa e que falhas introduz?” e “Que observação mostrará que valeu a pena?”.

## Diagnóstico

Investigue do sintoma ao impacto e às hipóteses, sem inferir causalidade de mera coincidência:

1. Confirme alcance, duração, população afetada e sinais independentes de impacto. Preserve timestamps, fontes e incertezas.
2. Compare com baseline compatível e procure mudanças recentes: deploy, configuração, tráfego, dependências, dados, filas e tarefas agendadas.
3. Construa uma timeline e correlacione por request, trace, job, entidade de negócio ou operação apenas quando os IDs forem estáveis e não sensíveis.
4. Formule hipóteses falsificáveis; procure evidências que as discriminem. Separe sintoma, causa provável, fator contribuinte e causa confirmada.
5. Mitigue com segurança, confirme a recuperação pela experiência real e registre o que permanece desconhecido. Faça análise de causa/postmortem quando proporcional.

Para indisponibilidade, latência, erros, memória, CPU, workers, filas, dependências, jobs, regressão após deploy, falhas intermitentes, falhas específicas de usuários e sucesso aparente sem resultado, leia [investigação de incidentes](references/incident-investigation.md) e o guia de workload correspondente.

## Modelo adaptativo de capacidade

Use os níveis abaixo como referência de mecanismos possíveis, nunca como etapas, checklist de conformidade ou pontuação. Um sistema pode combinar capacidades e pular níveis conforme a criticidade.

| Nível | Contexto ilustrativo | Capacidades possíveis |
| --- | --- | --- |
| 0 — Diagnóstico básico | Script, ferramenta local, experimento | Erros informativos, stack traces, exit codes, duração e diagnóstico local |
| 1 — Essencial | Aplicação pequena ou monólito | Logs estruturados, IDs, registro de erros, health checks, métricas nativas, sinais operacionais básicos e estado de dependências críticas |
| 2 — Operacional | Produção com acompanhamento recorrente | Histórico de métricas/erros, alertas acionáveis, painéis por pergunta, retenção controlada, jobs/filas e indicadores da experiência |
| 3 — Distribuída | Componentes interdependentes | Propagação de contexto, tracing quando necessário, correlação de sinais, SLOs úteis, dependências, operações assíncronas e falhas parciais |
| 4 — Avançada | Complexidade ou criticidade que paga o custo | Profiling contínuo, tail/adaptive sampling, instrumentação dinâmica, topologia, anomalias, sintéticos multi-região ou automação operacional |

Por exemplo, um fluxo financeiro pode precisar de trilha de auditoria, idempotência, reconciliação e integridade sem tracing distribuído. Um serviço pequeno pode ter observabilidade adequada usando apenas logs e métricas de hospedagem.

## Referências progressivas

Leia somente o material pertinente à tarefa:

- Conceitos, modelos de sinais e limites de inferência: [fundamentos](references/foundations.md).
- Avaliação proporcional, requisitos, custos e níveis: [projeto proporcional](references/proportional-design.md), [maturidade adaptativa](references/maturity-model.md) e [economia da telemetria](references/telemetry-economics.md).
- Logs, métricas, traces e instrumentação: [logs](references/logging.md), [métricas](references/metrics.md), [tracing](references/tracing.md), [instrumentação](references/instrumentation.md).
- Checks e confiabilidade: [health checks](references/health-checks.md), [SLI/SLO/SLA](references/reliability-and-service-indicators.md), [alertas](references/alerting.md), [dashboards](references/dashboards.md).
- Incidente ou cenário específico: [investigação](references/incident-investigation.md) e os guias de [scripts e CLI](references/workloads/scripts-and-cli.md), [monólitos](references/workloads/monoliths.md), [APIs](references/workloads/apis.md), [workers e filas](references/workloads/workers-and-queues.md), [sistemas distribuídos](references/workloads/distributed-systems.md) ou [frontend](references/workloads/frontend.md).
- Dados sensíveis, acessos ou exportação: [segurança e privacidade](references/security-and-privacy.md).
- Escolha de ferramentas, padrões e exercícios: consulte o [catálogo de soluções](assets/tool-catalog/catalog.md), [padrões](assets/patterns/README.md), [antipadrões](assets/antipatterns/README.md), [experimentos reproduzíveis](experiments/README.md) e [avaliações](evaluations/README.md). O catálogo só deve ser consultado depois de estabelecer a necessidade.
- Use o [obs-kit](scripts/README.md) para análise local de logs, cardinalidade, custo, SLO, traces, alertas, timelines e avaliações. Os resultados heurísticos não substituem investigação.
- Fontes, atribuições e data de pesquisa: [SOURCES.md](SOURCES.md); alterações: [CHANGELOG.md](CHANGELOG.md).

## Limites de escopo

- `software-performance`: otimização e medição profunda de desempenho; use observabilidade quando ela produzir evidência para isso.
- `distributed-systems`: corretude, coordenação e comportamento sob falhas distribuídas.
- `database-performance`: projeto interno, consultas e desempenho de bancos.
- `security-audit`: busca defensiva de vulnerabilidades; observabilidade não substitui auditoria.
- `testing-and-quality`: estratégia geral de qualidade e testes.
- `squarecloud-operations`: recursos e interfaces específicos da Square Cloud.
- `pragmatic-engineering`: decisões gerais de engenharia e custo de oportunidade.

Essas skills não são dependências. Cubra apenas o que for necessário para responder à questão de observabilidade e encaminhe o restante quando for o objetivo principal.
