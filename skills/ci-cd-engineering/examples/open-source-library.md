# Biblioteca open source

**Contexto.** Pull requests externos são comuns e publicação é privilegiada.

**Fluxo.** PR externo roda testes não privilegiados com permissões de leitura e sem segredos; dependências e toolchain seguem lockfile; merge protegido cria release; workflow separado verifica tag/origem, SBOM/proveniência/assinatura e publica sob identidade de curta duração.

**Trade-off.** PRs sem credenciais reduzem ações possíveis em testes de publicação prévia. Use ambiente de sandbox e artefatos de teste se o requisito exigir; não execute código de fork com token de publish.

**Release.** Tag imutável, changelog e versão revisada; idempotência contra publicação repetida e trilha de digest.

**Validação.** Teste PR de fork, tag forjada/inesperada, permissão mínima, replay da release e recuperação de segredo/token vazado.
