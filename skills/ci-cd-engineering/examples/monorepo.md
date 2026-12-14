# Monorepo

**Contexto.** Pacotes e serviços compartilham toolchain, libs, CI scripts e infra.

**Fluxo.** Descubra componentes afetados a partir do DAG de dependências; teste dependentes transitivos e checks globais para arquivos-raiz/lockfiles/workflows/policies. Persistindo incerteza, rode CI completa. Sharding é calculado a partir de histórico representativo e mantém report único.

**Trade-off.** Dependency-aware CI reduz trabalho quando o grafo é correto; o próprio detector vira parte da superfície crítica. Rastreie cada regra de skip a arquivos, dependências e fallback seguro.

**Não faça.** Inferir independência apenas por diretório, pular controles de supply chain por path, ou usar matriz componente × linguagem sem combinações válidas.

**Validação.** Fixtures de add/delete/rename, workspaces compartilhados, generator, root config, lockfile e mudanças em dependência transitiva. Rode full CI em amostras para estimar falsos negativos.
