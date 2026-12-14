# Aplicação full-stack

**Contexto.** Frontend, API e banco evoluem juntos, mas testes e artefatos têm dependências parcialmente separadas.

**Fluxo.** PR: análise estática comum; unit tests por componente afetado; testes de contrato entre API/web quando contrato muda; integração com banco efêmero para mudanças de schema. Merge: build de frontend e API a partir da revisão; teste smoke em staging; promoção dos digests compatíveis. Deploy pode ser coordenado quando frontend/API precisam compatibilidade.

**Trade-off.** Filtros por paths aceleram alterações localizadas, mas mudanças de schema, shared packages, workflows e lockfiles acionam checks transversais. Migrações usam expand/contract para compatibilidade durante rollout.

**Segurança e recovery.** Preview deploy para PR não recebe segredo de produção. Proteja ambiente final; observe health e error rate; feature flag ou rollback dirige mitigação.

**Validação.** Teste matriz de paths isolados/compartilhados, migração N/N-1, artifact digest e impacto de builds repetidos.
