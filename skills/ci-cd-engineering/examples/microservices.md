# Microsserviços

**Contexto.** Serviços têm owners e ritmos independentes, contratos e dependências runtime.

**Fluxo.** Cada serviço constrói e publica seu artefato imutável; mudanças de contrato acionam contract tests para consumidores; integração end-to-end é seletiva e/ou periódica com sistema efêmero representativo. Release versionada separa build de implantação.

**Trade-off.** CI por serviço limita blast radius e custo, mas testes de contrato não provam comportamento distribuído completo. Não fan-out para todos os serviços a cada alteração sem demonstrar dependência.

**Release e recovery.** Compatibilidade de API, expand/contract de banco, canary para serviços de alto impacto, rollback/roll-forward por serviço com controle de schema.

**Validação.** Simule timeout, contrato incompatível e release fora de ordem; acompanhe custo total incluindo chamadas downstream e testes agendados.
