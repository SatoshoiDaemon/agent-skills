# Catálogo de antipadrões de CI/CD

Uma ocorrência abaixo é indício para investigação. Só classifique como violação quando as regras aplicáveis e os dados confirmarem o comportamento; caso contrário registre risco potencial ou hipótese. Repetição pode ser intencional para separar trust zones, sistemas operacionais, toolchains, artefatos, ambientes ou garantias independentes.

## Índice

| ID | Antipadrão | Sinal para investigar |
| --- | --- | --- |
| A-001 | Rebuild entre estágios sem justificativa | Staging e produção recompilam o mesmo commit. |
| A-002 | Matriz multiplicada sem requisito | Cada dimensão combina com todas as outras sem cobertura rastreável. |
| A-003 | Fragmentação excessiva | Jobs curtos repetem checkout/setup e adicionam fila. |
| A-004 | Gatilhos sobrepostos sem deduplicação | Mesmo conjunto de commits cria execuções redundantes. |
| A-005 | Retry indiscriminado | Falha determinística ou efeito não idempotente é repetido sem limite. |
| A-006 | Cache mutável, amplo ou entre zonas de confiança | Chave ignora inputs ou código não confiável pode envenenar conteúdo confiável. |
| A-007 | Permissões globais excessivas | Workflow inteiro recebe escrita ou credenciais sem necessidade por job. |
| A-008 | Runner persistente compartilhado para código não confiável | Estado residual cruza execuções/organizações. |
| A-009 | Filtro que pula controles obrigatórios | Path filtering suprime verificações de segurança, políticas ou integridade. |
| A-010 | Orquestração customizada que replica o provedor | Scripts/jobs criam filas, polling ou fan-out com controles opacos. |
| A-011 | Minutos gratuitos ou self-hosted tratados como custo zero | Custos de capacidade, operação e manutenção ficam fora do modelo. |
| A-012 | Auditoria apenas por agenda sem resposta | Falha da agenda, findings críticos ou janela de exposição não têm dono. |

## A-001 — Rebuild entre estágios sem justificativa

**Problema.** O payload validado pode diferir do payload implantado; computação se repete.

**Contexto.** Deploy reproduz build do mesmo revision para cada ambiente.

**Exemplo concreto.** Um CI compila e testa commit `abc`; etapa de deploy executa checkout do branch móvel, instala dependências de novo e recompila.

**Benefícios alegados.** Pode parecer mais simples e contornar incompatibilidade ambiental.

**Custos e trade-offs.** Mais minutos e menor rastreabilidade. Builds separados podem ser justificáveis quando toolchain, alvo, configuração de segurança ou isolamento realmente muda.

**Não classifique como desperdício se.** Cada build precisa produzir artefato específico por plataforma/arquitetura ou ambiente por requisito comprovado. Compare os digest e explique o isolamento.

**Validação.** Siga commit, inputs, digest e proveniência; verifique se promoção do artefato testado é possível.

**Referências.** P-002; [build/artifacts](../../references/build-and-artifacts/reproducibility-cache-and-promotion.md).

## A-002 — Matriz multiplicada sem requisito

**Problema.** Produto cartesiano de versões, sistemas, componentes e modos gera grande número de jobs.

**Contexto.** Matriz fornece cobertura, mas dimensões podem ser redundantes ou ter combinações impossíveis.

**Exemplo concreto.** 4 runtimes × 3 OS × 5 serviços × 2 modos = 120 combinações embora só 12 sejam suportadas.

**Benefícios alegados.** Cobertura ampla e paralela.

**Custos e trade-offs.** Minutos, filas, setup repetido, rate limits e manutenção da matriz.

**Não aplique a correção sem.** Rastrear cada combinação para plataforma suportada, compatibilidade ou requisito regulatório.

**Validação.** Faça tabela de cobertura; use combinação parcial/focada quando válida; preserve casos obrigatórios e compare falhas escapáveis.

**Referências.** P-009; [test selection](../../references/testing-strategies/selection-sharding-and-confidence.md).

## A-003 — Fragmentação excessiva de jobs

**Problema.** Muitos jobs diminutos repetem checkout, setup, cache transfer e agendamento.

**Contexto.** Cada passo vira job independente sem isolamento ou reuso de saída.

**Exemplo concreto.** Lint, typecheck e formatter de um minuto cada fazem checkout, instalar a mesma árvore e iniciar runners separados.

**Benefícios alegados.** Visualização granular e falha rápida por step.

**Custos e trade-offs.** Mais custo e fila; consolidar pode reduzir isolamento ou impedir diagnóstico independente.

**Não consolide se.** Permissões, sistemas operacionais, limites de timeout, paralelismo útil ou fronteiras de confiança exigem jobs separados.

**Validação.** Compare minutos agregados, tempo de feedback, número de setups e falha isolada antes/depois.

**Referências.** P-003 e P-009.

## A-004 — Gatilhos sobrepostos sem deduplicação

**Problema.** Um mesmo evento dispara validações equivalentes em vários workflows.

**Contexto.** Push, pull request, merge group, tags e workflow dispatch usam condições amplas.

**Exemplo concreto.** PR atualiza branch e evento push roda suíte completa enquanto o evento pull_request já executa a mesma suíte sobre o head/base.

**Benefícios alegados.** Maior visibilidade ou verificação em mais contextos.

**Custos e trade-offs.** Contagem de minutos duplicada e sinais conflitantes; eventos podem cobrir semânticas realmente distintas.

**Não conclua duplicidade apenas pela coincidência temporal.** Prove revision, diff, ambiente, finalidade e checks fornecidos.

**Validação.** Gere tabela event→revision→workflow→jobs; reproduza eventos representativos; mantenha checks exigidos para cada contexto.

**Referências.** P-001 e P-007; relatório Olympus.

## A-005 — Retry indiscriminado

**Problema.** Repetições podem amplificar falhas, esconder flakiness ou duplicar efeitos.

**Contexto.** Falhas são repetidas automaticamente sem classificação de transiente/determinística e sem backoff.

**Exemplo concreto.** Deploy de migração não idempotente tem retry ilimitado após timeout ambíguo.

**Benefícios alegados.** Recupera flake e interrupções transitórias.

**Custos e trade-offs.** Mais minutos e pressão no serviço; retry pode mascarar regressão.

**Não aplique se.** Efeito não é idempotente ou não há como reconciliar o estado após resultado incerto.

**Validação.** Injete falha transitória, falha permanente e timeout após side effect; limite tentativas, use backoff/jitter, registre cada tentativa e forneça caminho de reconciliação.

**Referências.** [Recovery/deployment](../../references/deployment-strategies/progressive-delivery-and-recovery.md) e `SOURCES.md`.

## A-006 — Cache mutável ou compartilhado entre confiança

**Problema.** Conteúdo restaurado pode estar obsoleto, contaminado ou ter sido escrito por código de menor confiança.

**Contexto.** Chave só usa branch curta ou cache write é compartilhado por PR externo e release.

**Exemplo concreto.** PR aberto de fork grava cache `linux-main` que um workflow privilegiado restaura.

**Benefícios alegados.** Aumenta hits e reduz misses.

**Custos e trade-offs.** Pode quebrar correção, cadeia de fornecimento ou confidencialidade.

**Não compartilhe.** Cache entre fronteiras de confiança não é justificável pelo ganho de hit rate sem garantias de conteúdo e escrita.

**Validação.** Revise key, paths e permissões; teste lockfile/toolchain diferentes; confira cache frio; proteja dados sensíveis e controle de escrita.

**Referências.** P-005 e [supply chain](../../references/supply-chain-security/identity-provenance-and-isolation.md).

## A-007 — Permissões globais excessivas

**Problema.** Comprometimento de qualquer step pode herdar token com capacidade de modificar código, releases ou cloud.

**Contexto.** Permissões no topo cobrem workflows inteiros; ações terceiras recebem token amplo.

**Exemplo concreto.** Job de lint de PR recebe `contents: write` e credencial cloud.

**Benefícios alegados.** Menos configuração e menos erros de autorização.

**Custos e trade-offs.** Aumenta impacto de supply chain compromise e vazamento.

**Não aplique.** Nunca amplie além das operações necessárias para facilitar debugging de uma integração.

**Validação.** Use permissões mínimas por job; valide efeitos negativos e audit trail; prefira OIDC com claims restritos.

**Referências.** P-006; [security](../../references/supply-chain-security/identity-provenance-and-isolation.md).

## A-008 — Runner persistente compartilhado para código não confiável

**Problema.** Estado de disco, processos, credenciais, socket e rede pode sobreviver a um job atacante.

**Contexto.** Runner self-hosted usado por PRs externos e builds de release.

**Exemplo concreto.** Processo em background ou arquivo malicioso do PR é lido no próximo job que publica release.

**Benefícios alegados.** Hardware constante e baixo custo marginal aparente.

**Custos e trade-offs.** Risco de persistência e custos contínuos de patching, isolamento, capacidade e resposta a incidentes.

**Não aplique se.** Não há isolamento descartável, separação de pools e proteção de rede adequada.

**Validação.** Verifique destruction/clean-room entre execuções, credenciais temporárias, egress mínimo, isolamento entre orgs e testes adversariais.

**Referências.** [Runners](../../references/runners/hosting-isolation-and-capacity.md).

## A-009 — Filtro que pula controles obrigatórios

**Problema.** Condição de paths pode deixar um required check pendente ou evitar verificação de mudança transversal.

**Contexto.** Workflows condicionam segurança/testes apenas por pastas de serviço.

**Exemplo concreto.** Alterar workflow, arquivo de dependências compartilhadas ou script de build não aciona auditoria porque não está no allowlist.

**Benefícios alegados.** Poupa execução de jobs não relacionados.

**Custos e trade-offs.** Gaps de cobertura e status de merge ambíguo.

**Não aplique sem.** Inventário completo de inputs globais, default seguro para caminhos desconhecidos e política explícita de check skip.

**Validação.** Teste caminho, manifests, workflow, lockfiles, renames, deletions e arquivos não mapeados; compare com modo full.

**Referências.** P-004.

## A-010 — Orquestração customizada que replica o provedor

**Problema.** Scripts criam polling, fila, fan-out e controle de estado sem necessidade de requisito novo.

**Contexto.** Pipeline dispara workflows em cascata, espera status via API e reconstrói artefatos/chaves.

**Exemplo concreto.** Um workflow inicia 20 outros, faz polling, interpreta nomes de jobs e decide se pode publicar.

**Benefícios alegados.** Controle flexível e reaproveitamento entre projetos.

**Custos e trade-offs.** Mais chamadas, segredos, falhas parciais, concorrência e lógica difícil de auditar.

**Não remova sem.** Entender requisitos de fan-out, eventos externos, limites e recuperação que a solução atual implementa.

**Validação.** Compare a implementação nativa, workflow reutilizável, dependency graph e orchestrator; teste estados parciais, timeout, retries e idempotência.

**Referências.** P-003 e [pipeline architecture](../../references/pipeline-architecture/dependency-graphs-and-monorepos.md).

## A-011 — Custo de self-hosted tratado como zero

**Problema.** Minutos não faturados ao provedor continuam consumindo CPU, armazenamento, energia, manutenção e capacidade do time.

**Contexto.** Arquitetura usa runner próprio e compara somente cobrança hospedada.

**Exemplo concreto.** Auto-scaling mantém instâncias ociosas, upgrades manuais e image builds sem owner.

**Benefícios alegados.** Minutos hospedados poupados ou hardware especializado.

**Custos e trade-offs.** Infra, operação, segurança, patches, filas, capacidade e incidentes.

**Não compare só pelo preço nominal por minuto.** Inclua custo de oportunidade, base ociosa, concorrência e isolamento.

**Validação.** Meça horas de instância, utilização, espera, operação e custo alocado por workload; reporte minutos faturáveis, computados e percebidos em colunas separadas.

**Referências.** P-001 e [cost engineering](../../references/cost-engineering/monthly-capacity-model.md).

## A-012 — Auditoria recorrente sem resposta operacional

**Problema.** Uma auditoria que falha ou encontra risco sem owner não reduz exposição.

**Contexto.** Segurança foi movida de cada mudança para uma agenda.

**Exemplo concreto.** Workflow mensal pode falhar silenciosamente por token expirado ou reportar vulnerabilidade crítica sem prazo de triagem.

**Benefícios alegados.** Menos consumo em cada commit.

**Custos e trade-offs.** Atraso de detecção, concentração de carga e falsa sensação de cobertura.

**Não use apenas agendamento quando.** Alterações têm requisito bloqueante de política ou ameaça exige feedback em mudança.

**Validação.** Alerta em falha de agenda; monitorize freshness, owner, severidade, prazo e backfill; rode em mudanças críticas e com frequência baseada em risco.

**Referências.** P-008 e [security](../../references/supply-chain-security/identity-provenance-and-isolation.md).
