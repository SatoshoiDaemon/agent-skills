# Projeto pequeno

**Contexto.** Um serviço único com suíte curta, deploy em um ambiente e volume baixo.

**Fluxo.** PR sem segredo: format/lint/typecheck + testes necessários em um job preparado. Merge em branch protegida: produzir artefato, testar o artefato, promover para staging e produção com proteção proporcional ao impacto. Segurança e dependências em cada mudança quando rápidas; auditoria profunda agendada e em alterações de risco.

**Trade-off.** Consolidar verificações curtas elimina cold start/setup repetido; separar deploy de CI preserva ambiente e credencial. Não use matrix ou runner próprio até evidência concreta justificar.

**Orçamento.** Conte PRs, merges, deploys, retries e auditorias; inclua cenário de pico, reserva e multiplicador do runner. Se projeção passar de 2.000 minutos faturáveis/mês, reduza trabalho redundante ou reformule o pipeline preservando gates.

**Validação.** Compare minutos/job, tempo até primeiro feedback, cobertura e rollback. A falta de histórico deve aparecer como intervalo estimado.
