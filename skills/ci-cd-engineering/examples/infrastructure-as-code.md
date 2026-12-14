# Infraestrutura como código

**Contexto.** Pull request altera módulos reutilizados e estado de cloud é privilegiado.

**Fluxo.** PR roda fmt/validate/lint e plan em sandbox ou identidade read-only de escopo limitado; plan é armazenado como artefato com digest e expiração; apply requer ambiente protegido, revisão e plan válido para estado atual. Destruição/integração usa conta efêmera isolada.

**Trade-off.** Plan pode conter dados sensíveis e ficar obsoleto após drift; mascarar logs não é suficiente. Apply não deve confiar cegamente em um artefato antigo.

**Validação.** Teste plano malicioso, drift entre plan/apply, mudança de backend, token OIDC com claims não autorizados e cleanup de recursos efêmeros.
