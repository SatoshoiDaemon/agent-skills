# Fontes e proveniência

Pesquisa inicial: 2026-12-13. O texto, os exemplos, os scripts, os experimentos e as avaliações desta skill são sínteses originais. Os links servem para verificar padrões e recomendações; não foram copiadas especificações ou documentação extensa. Verifique versões e comportamento da ferramenta exata antes de usar recursos específicos.

## Formato da skill

- [Especificação oficial de Agent Skills](https://agentskills.io/specification): pasta independente com `SKILL.md` e frontmatter YAML; recursos opcionais são carregados conforme necessário. A estrutura desta skill foi validada pelo `quick_validate.py` do skill-creator local.

## Conceitos e confiabilidade

- Google, [Site Reliability Engineering: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/): sinais, sintomas versus causas, black-box/white-box e limites de métricas de utilização.
- Google, [The Site Reliability Workbook: Monitoring](https://sre.google/workbook/monitoring/) e [Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/): perguntas operacionais, alertas acionáveis e burn rate.
- Google, [The Site Reliability Workbook: Implementing SLOs](https://sre.google/workbook/implementing-slos/): seleção e uso de SLI/SLO.
- Charity Majors, Liz Fong-Jones e George Miranda, *Observability Engineering*, O'Reilly, 2022. Síntese bibliográfica sobre instrumentação e investigação em sistemas complexos.
- Brendan Gregg, *Systems Performance*, 2ª ed., Addison-Wesley, 2020; [material complementar](https://www.brendangregg.com/systems-performance-2nd-edition-book.html).
- Jeffrey Dean e Luiz André Barroso, [“The Tail at Scale”](https://doi.org/10.1145/2408776.2408794), *Communications of the ACM*, 2013.
- Benjamin Sigelman et al., [“Dapper, a Large-Scale Distributed Systems Tracing Infrastructure”](https://research.google/pubs/dapper-a-large-scale-distributed-systems-tracing-infrastructure/), Google Research, 2010.

## Padrões e documentação técnica

- OpenTelemetry, [sinais](https://opentelemetry.io/docs/concepts/signals/), [logs](https://opentelemetry.io/docs/concepts/signals/logs/), [métricas](https://opentelemetry.io/docs/concepts/signals/metrics/), [traces](https://opentelemetry.io/docs/concepts/signals/traces/), [sampling](https://opentelemetry.io/docs/concepts/sampling/) e [especificação](https://opentelemetry.io/docs/specs/otel/).
- W3C, [Trace Context Recommendation](https://www.w3.org/TR/trace-context/): propagação HTTP de contexto de trace e considerações de privacidade.
- Prometheus, [instrumentação](https://prometheus.io/docs/practices/instrumentation/), [convenções de nomes e labels](https://prometheus.io/docs/practices/naming/) e [modelo de dados](https://prometheus.io/docs/concepts/data_model/): semântica de métricas e riscos de cardinalidade. As recomendações de label são específicas ao ecossistema Prometheus e não limites universais.
- OpenMetrics, [especificação](https://github.com/prometheus/OpenMetrics/blob/main/specification/OpenMetrics.md): modelo de exposição interoperável de métricas.
- OWASP, [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet): minimização, tratamento de logs, segurança, retenção e log injection.
- AWS Builders' Library, [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) e [Avoiding insurmountable queue backlogs](https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/): falhas de dependência, retries e filas.

## Ferramentas catalogadas

Cada item do [catálogo](assets/tool-catalog/catalog.md) aponta para a documentação oficial do projeto ou provedor quando disponível. Essas referências demonstram capacidades publicadas, não indicam adequação automática, preço atual ou garantia de manutenção. Confirme planos, consumo, compatibilidade, limites e termos no momento da decisão.

## Limitações

Esta bibliografia é um recorte com data, não uma auditoria de todas as versões ou produtos. As calculadoras fornecem estimativas determinísticas sob hipóteses declaradas; não preveem o tráfego, o custo real de um backend, nem o resultado de um incidente. A auditoria de logs e cobertura é heurística. O analisador de traces suporta os formatos descritos e não prova causalidade.
