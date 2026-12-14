# Projeto multilíngue

**Contexto.** Aplicação usa, por exemplo, Python, Go e TypeScript, com dependências e runtimes próprios.

**Fluxo.** Etapas independentes compartilham checkout/metadata onde confiável, mas usam toolchains e caches distintos; somente componentes afetados executam suites específicas. Integração final valida protocolo/artefatos compatíveis.

**Trade-off.** Setup repetido em runtimes não equivalentes não é desperdício por definição. Centralize checks comuns; não force uma imagem única se isso piorar isolamento, reproducibilidade ou debug.

**Validação.** Pin de versões, manifests/lockfiles por stack, cache key por runtime e testes de interface entre linguagens. Meça duração por etapa e frio/quente.
