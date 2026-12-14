# Modelo adaptativo de maturidade

Os níveis são descrições de capacidades possíveis, não certificações, roteiro obrigatório nem nota. Criticidade pode exigir uma capacidade seletiva de nível alto mesmo em sistema pequeno. Volume alto pode exigir controles econômicos sem exigir tracing. Mantenha e remova mecanismos conforme perguntas operacionais.

| Nível | Capacidades indicativas | Sinal para considerar avanço | Antiobjetivo |
| --- | --- | --- | --- |
| 0 — Diagnóstico básico | Erros úteis, stack traces, exit codes, duração, execução local | Falhas não podem ser reproduzidas ou atribuídas | Não instalar backend para depuração de um script local |
| 1 — Essencial | Logs estruturados, IDs de requisição/job, captura de exceção, checks de startup/readiness, métricas de hospedagem e runtime | Falhas recorrentes ficam sem contexto ou histórico necessário | Não criar painel para cada processo |
| 2 — Operacional | Métricas históricas, alertas acionáveis, painéis focados, retenção controlada, sinais de jobs/filas, runbooks | Plantão precisa detectar e diagnosticar impacto recorrente | Não formalizar SLO sem decisão que ele orientará |
| 3 — Distribuído | Propagação de contexto entre processos, spans e links seletivos, correlação logs/métricas/traces, SLOs, análise de dependências/falhas parciais | Topologia e chamadas não podem ser reconstruídas com IDs/logs existentes | Não inferir que múltiplos processos exigem Collector |
| 4 — Avançado | Profiling contínuo, tail/adaptive sampling, instrumentação dinâmica, análise de topologia/anomalia, sintéticos multi-região e automação | Custos de incidentes e requisitos medidos justificam capacidade e operação extra | Não implementar detecção avançada sem baseline, acesso e ação operacional |

Um processo financeiro pode requerer registros de auditoria append-only, assinatura/controle de acesso e reconciliação (requisitos de integridade e compliance) mas usar métricas básicas para runtime. Um monólito pode precisar de correlação melhor e nenhuma infraestrutura dedicada. A escolha é por capacidade e requisito, não pela posição na tabela.
