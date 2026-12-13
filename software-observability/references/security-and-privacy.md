# Segurança e privacidade

Colete somente o necessário para uma pergunta definida. Faça classificação de dados antes de emitir logs, spans ou atributos. Segredos, passwords, API keys, tokens, cookies, payment data e corpos contendo PII devem ser omitidos/redigidos em origem; filtros no destino são segunda barreira e podem ocorrer tarde demais.

- Use IDs aleatórios/pseudônimos com rotação e finalidade restrita; não use e-mail, IP ou user ID como label de métrica.
- Proteja trânsito e armazenamento; limite leitura, exportação, dashboards e acesso de suporte; isole tenants e ambientes.
- Defina retenção e descarte para logs e backups; requisitos de auditoria precisam de controles próprios de imutabilidade, acesso e retenção legal.
- Normalize e limite entrada não confiável para prevenir log injection, payload excessivo e parsing ambíguo.
- Não exponha traces, métricas, profile, stack traces e endpoints de diagnóstico publicamente sem controle. Remova baggage e atributos além da fronteira confiável.
- Revise risco e contrato antes de enviar dados a SaaS/terceiros. Verifique região, subprocessadores, retenção, exportação, exclusão, autorização e custo.
- Trate telemetria como dado de produção: ela pode revelar comportamento, arquitetura, nomes de recursos, frequência e relações entre usuários.

Observe separadamente a própria pipeline: filas, rejeição, drops e falhas de exporter. Não torne a pipeline crítica para a segurança da aplicação sem projetar operação e falha segura; por outro lado, uma trilha de auditoria requerida não pode ser silenciosamente descartada.
