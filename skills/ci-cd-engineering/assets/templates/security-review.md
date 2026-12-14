# Avaliação de segurança de CI/CD

## Escopo e threat model
- Código/eventos não confiáveis:
- Assets: repositório, artefatos, credenciais, ambiente de produção:
- Adversários/capacidades considerados:
- Controles que ficam fora do escopo:

## Limites de confiança
| Origem | Job/pool | Privilégios | Dados/segredos acessíveis | Destino/efeito | Isolamento e teardown |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## Controles
- Permissões mínimas e escopo por job:
- OIDC: issuer, audience, subject/claims, duração, trust policy:
- Pinning e revisão de actions/plugins/imagens/dependências:
- Segredos: exposição, masking, rotação e logs:
- Runner: efêmero/persistente, egress, rede, cache e separação de pools:
- SBOM, assinatura, provenance/attestation, verificação de digest:
- Proteção de ambiente, aprovação, branch/tag e segregação de funções:
- Vulnerabilidade, licença, policy-as-code e periodicidade:

## Finding e validação
Classifique cada finding como comprovado, potencial, heurístico ou informação insuficiente. Para cada um registre evidência, impacto, exploração plausível, remediação e teste negativo que demonstre que privilégio indevido não está disponível.
