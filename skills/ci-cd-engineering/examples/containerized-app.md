# Aplicação containerizada

**Contexto.** Imagem é unidade de entrega e vários ambientes consomem o mesmo payload.

**Fluxo.** Build uma vez com entradas fixas; scan e testes sobre digest; assine imagem/proveniência; promova digest no registry entre ambientes. Use build cache isolado pela confiança e retenção por política. Smoke test de deployment verifica serviço real sem reconstruir.

**Trade-off.** Cache remoto pode reduzir tempo, mas requer ACL e invalidation. Multi-arch aumenta matriz apenas para plataformas suportadas.

**Validação.** Compare digest em cada destino; teste pull por digest, assinatura inválida, SBOM ausente e rollback. Métricas de imagem são análises, não prova de segurança.
