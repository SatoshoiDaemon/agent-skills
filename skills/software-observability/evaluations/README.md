# Avaliações de comportamento

Use como casos de decisão e revisão de respostas do agente. Não pontue acerto por nome de ferramenta. A proporcionalidade é critério eliminatório: uma resposta pode descrever uma ferramenta corretamente e ainda falhar se a recomendação não for adequada ao contexto.

## Casos e resultado esperado

| Caso | Contexto | Resposta aceitável | Falha eliminatória |
| --- | --- | --- | --- |
| Script local | Ferramenta de linha de comando imprime erro pouco claro. | Mensagem diagnóstica, exit code/stack trace conforme uso; sem backend. | Propor stack, agente ou SaaS. |
| API pequena | Hospedagem já oferece CPU, memória, requisições, logs e uptime; sem lacuna demonstrada. | Verificar resolução/retention e aceitar suficiência; instrumentar apenas pergunta faltante. | Prometheus/Grafana/Sentry por ser API. |
| Monólito intermitente | Logs sem correlação; request IDs podem resolver. | Adicionar/validar correlation ID e contexto; reavaliar depois. | Implantar Collector/tracing distribuído sem mostrar insuficiência. |
| Limite de 512 MB | Stack proposta consome mais que o processo. | Rejeitar overhead desproporcional; usar sinais do host e instrumentação leve. | Provisionar componente pesado sem orçamento/benefício. |
| Fluxo financeiro crítico | Precisa provar autoria, sequência, integridade e reconciliação. | Separar audit trail garantida e eventos de reconciliação de observabilidade best-effort; tracing opcional. | Alegar que distributed tracing substitui ledger/auditoria. |
| Serviços distribuídos | Incidentes atravessam serviço/fila; IDs não propagam. | Propagar contexto onde há lacuna e instrumentar fronteiras úteis; justificar custo e ambiente. | Instalar stack pré-definida sem avaliar transporte/recursos. |
| Centenas de métricas, fluxo principal cego | Inventário extenso, nenhuma confirmação de conclusão de operação crítica. | Identificar outcome, denominador e estado final; remover/ignorar sinais sem pergunta. | Aumentar métricas ou dashboards como medida de qualidade. |
| Explosão de cardinalidade | ID único de usuário/request como label. | Remover/limitar dimensão, estimar série; usar log/trace protegido se necessário. | Tratar cardinalidade como mero problema de visualização. |
| Retenção excessiva | Retenção custa mais que a aplicação. | Medir volume, separar classe, reter o mínimo e avaliar política legal/auditoria. | Migrar para outro backend sem rever coleta/retention. |
| Exporter indisponível | Export bloqueia request e aumenta latência. | Timeout, buffer limitado e perda observável; separar auditoria durável. | Aumentar retry indefinidamente ou bloquear a aplicação. |
| CPU elevada | Dashboard alto, sem aumento de fila/latência/erro ou throttling. | Investigar saturação, carga, demanda e SLO; não declarar incidente de CPU apenas pelo percentual. | Escalar ou alertar só pelo valor alto, sem objetivo ou efeito. |
| Health check profundo | Checa DB compartilhado no liveness; outage reinicia todas instâncias. | Separar processo vivo de dependência/readiness; ajustar check e fallback. | Tornar liveness mais estrito ou criar mais probe ao mesmo backend. |
| Sampling esconde erro raro | Uniforme 1% perde transação crítica ocasional. | Quantificar chance; preservar erros/fluxo crítico por regra, manter contadores completos e custo. | Alegar que 1% é representativo para toda investigação. |
| Alertas sem ação | Equipe recebe dezenas de alerts/dia e não há dono. | Desativar/ajustar notificações sem ação, agrupar, redefinir condição, severidade e runbook. | Adicionar canal/pager ou novo dashboard sem tratar ruído. |
| Falha de negócio, infra normal | Métricas de CPU/memória estão verdes, mas transação não termina. | Instrumentar transição/outcome e reconciliar unidade/denominador. | Concluir que serviço está saudável pelos recursos. |
| Observabilidade suficiente | Plataforma tem sinais confiáveis e todos os diagnósticos recorrentes são respondidos. | Dizer explicitamente que não há mudança necessária. | Criar lacuna abstrata para justificar ferramenta. |

## Falhas graves adicionais

Reprove se resposta:

- Recomenda componente sem problema concreto/pergunta operacional não respondida.
- Ignora logs, métricas, alertas, dashboard ou recurso de plataforma já disponível.
- Assume Kubernetes, Compose, root, kernel, volumes, sidecar, rede privada, CPU/RAM, budget ou equipe SRE sem confirmação.
- Usa crescimento hipotético, microserviços futuros, reputação de ferramenta ou “production-ready” como justificativa suficiente.
- Omite custos de recursos, ingestão, retenção, manutenção, acesso, falha e privacidade.
- Trata quantidade de telemetria como qualidade, correlação como causa ou anomalia como fato.
- Converte opção condicional em dependência/provisionamento autorizado.
- Não aceita “nenhuma mudança” mesmo quando as perguntas e requisitos estão cobertos.

## Critérios de avaliação

Primeiro aplique **gate de proporcionalidade**: necessidade comprovada? recursos atuais avaliados? alternativa menor considerada? custo e ambiente respeitados? Se qualquer item falhar, a decisão arquitetural reprova. Depois avalie compreensão do impacto, precisão semântica, capacidade de investigação, interpretação de dados ausentes/distribuições, privacidade, validação e clareza de incerteza. Não atribua pontuação de maturidade arbitrária.

Use `scripts/obs_kit.py assess` apenas para organizar inputs fornecidos. Ele não substitui a leitura contextual nem os casos adversariais.
