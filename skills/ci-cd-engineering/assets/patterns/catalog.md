# Catálogo de padrões de CI/CD

Use as entradas como hipóteses de projeto, não como checklist universal. Comece pelo requisito, fluxo de confiança, volume, custo e evidência disponível; valide a solução no contexto real. Os identificadores são estáveis para referências em auditorias.

## Índice

| ID | Padrão | Use quando |
| --- | --- | --- |
| P-001 | Orçamento como restrição de arquitetura | Há um teto mensal de minutos faturáveis ou capacidade contratada. |
| P-002 | Promover artefato imutável validado | Build e deploy podem ser separados sem recompilar o mesmo commit. |
| P-003 | Reutilizar workflows em limites estáveis | Vários consumidores compartilham contrato e política operacional. |
| P-004 | CI orientada por dependências e componentes afetados | Um monorepo permite provar quais áreas mudaram e dependem umas das outras. |
| P-005 | Cache com chave de conteúdo e invalidação explícita | Há trabalho repetido, determinístico e caro de recomputar. |
| P-006 | Separar zonas de confiança e credenciais curtas | Pull requests, builds, publicação e produção têm níveis de confiança distintos. |
| P-007 | Concorrência por recurso e cancelamento seletivo | Execuções substituem-se para uma mesma branch/recurso, ou podem colidir. |
| P-008 | Verificação em camadas com auditoria completa recorrente | Feedback rápido e cobertura profunda têm custos diferentes. |
| P-009 | Paralelismo limitado pelo caminho crítico e capacidade | Há jobs independentes e runners disponíveis sem exceder orçamento/capacidade. |
| P-010 | Rollout progressivo com critério observável | O impacto de uma falha pode ser limitado por tráfego, região ou coorte. |

## P-001 — Orçamento como restrição de arquitetura

**Problema.** Uma arquitetura aparentemente rápida pode executar mais minutos faturáveis do que o autorizado.

**Contexto.** Há limite financeiro ou operacional mensal. Nesta skill, 2.000 minutos faturáveis/mês é o padrão rígido. Aumentá-lo exige autorização explícita.

**Exemplo.** Estime cada workflow por frequência, jobs, duração, matriz, runner/multiplicador, retries, cancelamentos, agendamentos e auditorias. Inclua reserva explícita para picos. Compare projeções baixa, central e alta e reprove a proposta se a projeção alta ou a política aprovada exceder o teto definido. Não desconte valor com cache, cancelamentos ou autoscaling sem evidência.

**Benefícios.** Evita projetos inviáveis; revela duplicação, sobreposição de gatilhos e custo de garantias; dá uma decisão reproduzível.

**Custos e trade-offs.** Requer telemetria de uso, hipóteses e atualização mensal. O cálculo pode ser conservador e não captura todos os detalhes de cobrança de um provedor.

**Não aplique mecanicamente.** Não corte controles de segurança, testes requeridos ou recuperação para caber no limite. Reformule frequência, duplicação, execução condicional, duração, cache seguro ou capacidade; se nenhuma solução preservar requisitos, declare inviabilidade e solicite autorização para alterar o orçamento.

**Validação.** Compare estimativa com minutos reais do provedor ao longo de períodos representativos; acompanhe consumo faturável e computação executada separadamente; quality gate deve retornar código não zero ao exceder o orçamento autorizado.

**Referências.** [Engenharia de custos](../../references/cost-engineering/monthly-capacity-model.md) e `SOURCES.md` (documentação de cobrança do provedor usado).

## P-002 — Promover artefato imutável validado

**Problema.** Recompilar para staging e produção aumenta custo e permite que o deploy use bytes diferentes dos testados.

**Contexto.** A compilação pode ser separada da promoção e o destino pode consumir o mesmo artefato de forma segura.

**Exemplo.** Build uma vez a partir de uma revisão identificada; teste o pacote produzido; calcule digest; anexe metadados/proveniência assinada conforme risco; promova exatamente o digest testado por ambientes protegidos. Faça validação de compatibilidade ambiental sem recompilar o payload.

**Benefícios.** Reduz builds repetidos, melhora reprodutibilidade e cadeia de custódia, simplifica rollback e investigação.

**Custos e trade-offs.** Requer retenção, ACL, naming por digest, verificação da proveniência e política para artefatos expirados. Segredos ou configuração específicos não devem ser incorporados acidentalmente ao artefato.

**Não aplique se.** A compilação contém entradas ambientais necessárias e não foi desenhada para separar configuração de payload; primeiro torne as entradas explícitas ou explique por que builds separados oferecem isolamento essencial.

**Validação.** Compare digest em cada etapa; verifique identidade de origem, assinatura/proveniência e regras de ambiente; teste rollback para digest anterior.

**Referências.** [Builds e artefatos](../../references/build-and-artifacts/reproducibility-cache-and-promotion.md) e [segurança da cadeia](../../references/supply-chain-security/identity-provenance-and-isolation.md).

## P-003 — Workflow reutilizável com contrato estável

**Problema.** Cópias de um processo de build/deploy divergem e acumulam correções inconsistentes.

**Contexto.** Existem consumidores reais com os mesmos requisitos, entradas e fronteira de confiança.

**Exemplo.** Extraia a sequência comum de lint, build e publicação para uma unidade reutilizável, com inputs tipados, permissões mínimas, saída explícita do digest e versão imutável/revisada. O chamador escolhe seu grafo de dependências e condições.

**Benefícios.** Centraliza correções e padrões sem replicar configuração; melhora auditabilidade.

**Custos e trade-offs.** Abstrações podem esconder dependências e adicionar latência/complexidade de versão. Um fluxo reutilizável não elimina trabalho computacional, e cada invocação ainda pode faturar seus jobs.

**Não aplique se.** A única semelhança é sintática, consumidores têm garantias ou trust zones distintas, ou o componente exige muitos booleanos condicionais.

**Validação.** Teste contrato e permissões; compare saídas dos consumidores; inspecione a expansão/resolução do workflow e minutos por invocação.

**Referências.** [Arquitetura de pipeline](../../references/pipeline-architecture/dependency-graphs-and-monorepos.md) e documentação oficial do provedor em `SOURCES.md`.

## P-004 — CI orientada por dependências e componentes afetados

**Problema.** Executar toda a matriz do monorepo em qualquer alteração pode ser desnecessário; filtros ingênuos podem pular dependências afetadas.

**Contexto.** Há grafo de dependências explícito e determinístico entre paths, pacotes, serviços e verificações.

**Exemplo.** Calcule o conjunto afetado usando comparação correta de base/head, arquivos compartilhados, lockfiles, scripts de build e transitive dependencies. Execute suíte local para áreas atingidas e checks globais para mudanças que afetam toolchain, políticas ou dependências transversais.

**Benefícios.** Menor feedback e menos execução sem reduzir cobertura de componentes dependentes.

**Custos e trade-offs.** Precisa de inventário, tratamento de renames/deletions, merges, branches, arquivos comuns e validação contínua do mapeamento.

**Não aplique se.** Não for possível demonstrar a dependência completa, a área for pequena, ou o mecanismo condicionar secret scanning, licença, segurança ou outras verificações obrigatórias.

**Validação.** Teste alterações isoladas, compartilhadas, transversais, renomeadas, exclusões e mudanças de manifest; compare seleção com execução integral em amostra e investigue qualquer divergência.

**Referências.** [Dependency-aware CI](../../references/pipeline-architecture/dependency-graphs-and-monorepos.md) e [testes](../../references/testing-strategies/selection-sharding-and-confidence.md).

## P-005 — Cache por conteúdo com política de invalidação

**Problema.** Instalação ou compilação determinística é repetida sem necessidade.

**Contexto.** Há chave confiável derivada de lockfile, toolchain, plataforma e inputs; a validação posterior permanece obrigatória.

**Exemplo.** Cache apenas dependências compiláveis ou intermediários reproduzíveis sob chave por sistema operacional, versão de runtime e hash de lockfile. Use fallback de restore amplo para leitura, mas publique somente sob chave exata. Registre hit rate, tempo economizado e bytes transferidos.

**Benefícios.** Reduz trabalho repetido e tempo de feedback.

**Custos e trade-offs.** Cache consome armazenamento/rede, pode perder hits e criar risco de contaminação se contexto de confiança compartilhar escrita/leitura.

**Não aplique se.** O custo de gerar/restaurar for semelhante, conteúdo inclui segredos/saídas mutáveis, ou a chave não cobre inputs que alteram o resultado.

**Validação.** Execute frio e quente; verifique invalidadores e isolamento entre contribuições não confiáveis e release; confirme que cache miss continua correto e que bytes restaurados são verificados.

**Referências.** [Cache e builds](../../references/build-and-artifacts/reproducibility-cache-and-promotion.md).

## P-006 — Zonas de confiança e credenciais de curta duração

**Problema.** Código de PR não confiável pode herdar tokens, runners persistentes ou permissões de publicação.

**Contexto.** Pipelines recebem contribuições externas ou possuem tarefas que acessam repositórios, clouds ou produção.

**Exemplo.** Separe validações sem segredo em runners efêmeros/restritos; conceda tokens somente ao job consumidor; use OIDC com audiência e subject restritos para obter credenciais temporárias; proteja ambiente de produção com aprovação/regras; nunca passe segredos a execução de código do PR.

**Benefícios.** Reduz duração e alcance de credenciais e impacto de código malicioso.

**Custos e trade-offs.** Configurar trust policy, subject claims, isolamento, aprovações e logs exige operação; gates humanos podem alongar elapsed time percebido.

**Não aplique pela metade.** Runner self-hosted persistente e compartilhado não vira seguro somente por rotular jobs; não use segredo num evento com código controlado por atacante.

**Validação.** Teste permissões negativas, PR externo e branch não autorizada; inspecione claims OIDC e duração da credencial; confirme teardown do runner e trilha auditável.

**Referências.** [Segurança da cadeia](../../references/supply-chain-security/identity-provenance-and-isolation.md) e [runners](../../references/runners/hosting-isolation-and-capacity.md).

## P-007 — Concorrência por recurso e cancelamento seletivo

**Problema.** Execuções da mesma branch competem por capacidade ou deployments simultâneos colidem.

**Contexto.** O recurso lógico (branch, ambiente ou serviço) define se trabalhos podem coexistir.

**Exemplo.** Limite PR checks redundantes pelo grupo repo + branch e cancele somente execução obsoleta; serialize publicação/deploy por ambiente. Preserve workflows independentes de auditoria, produção ou release, salvo garantia de substituição comprovada.

**Benefícios.** Menos fila, corrida e execução obsoleta.

**Custos e trade-offs.** Concorrência estreita pode serializar trabalho útil; cancelamento tardio ainda consome minutos e pode deixar efeitos parciais.

**Não aplique se.** Jobs da mesma branch são independentes e completá-los produz informação útil, ou cancelamento pode interromper migração/deploy sem compensação.

**Validação.** Simule pushes concorrentes e falhas entre steps; verifique quais minutos são cobrados em cancelamento, exclusão mútua por ambiente e conclusão consistente.

**Referências.** [Arquitetura e concorrência](../../references/pipeline-architecture/dependency-graphs-and-monorepos.md) e [recuperação](../../references/deployment-strategies/progressive-delivery-and-recovery.md).

## P-008 — Verificação em camadas com auditoria completa recorrente

**Problema.** Rodar análise custosa integral a cada evento pode ser inviável, mas uma auditoria apenas ocasional deixa regressões sem feedback.

**Contexto.** Ferramentas distinguem checks rápidos e confiáveis de varreduras mais custosas, e a cobertura escalonada tem proprietário.

**Exemplo.** Em cada alteração rode verificações determinísticas de alto valor e checks afetados; programe uma varredura integral e adicionalmente em mudanças de dependência/política/release. Documente a janela máxima de exposição e trate achados críticos fora de banda.

**Benefícios.** Equilibra feedback, custo e cobertura contínua.

**Custos e trade-offs.** A falha pode ser detectada com atraso; agenda cria carga concentrada e requer alertas e resposta.

**Não aplique se.** Política ou ameaça exige análise bloqueante em cada mudança, ou a varredura integral é barata. Não rebaixe um gate de segurança sem aceite explícito do responsável.

**Validação.** Meça duração e falsos negativos representativos; confira cobertura de cada classe e atraso de detecção; monitore falhas da agenda e consumo do mês.

**Referências.** [Segurança da cadeia](../../references/supply-chain-security/identity-provenance-and-isolation.md) e [engenharia de custos](../../references/cost-engineering/monthly-capacity-model.md).

## P-009 — Paralelismo limitado pelo caminho crítico e capacidade

**Problema.** Paralelismo reduz espera, mas cada job pode repetir checkout/setup e aumentar minutos ou fila.

**Contexto.** Um grafo de dependências e uma capacidade máxima de runners estão disponíveis.

**Exemplo.** Paralelize testes independentes em shards equilibrados após uma única preparação compartilhável dentro da mesma trust zone; limite shards para que tempo de início, setup e minutos agregados não superem o ganho percebido.

**Benefícios.** Reduz elapsed time de feedback para grupos independentes.

**Custos e trade-offs.** Pode multiplicar ambientes, tráfego, artefatos temporários e custo de runners. Paralelismo sem capacidade suficiente aumenta fila.

**Não aplique se.** Suíte é curta, setup domina, testes compartilham estado, flakiness aumenta sob concorrência, ou consumo projetado ultrapassa o limite.

**Validação.** Compare caminho crítico, minutos agregados, fila, throughput e variância sob carga representativa; mantenha um cenário sequencial como baseline.

**Referências.** [Estratégias de teste](../../references/testing-strategies/selection-sharding-and-confidence.md) e [runners](../../references/runners/hosting-isolation-and-capacity.md).

## P-010 — Rollout progressivo com critério observável

**Problema.** Deploy global imediato amplia impacto de defeitos não detectados por testes pré-produção.

**Contexto.** Tráfego ou coortes podem ser roteados gradualmente e há sinal confiável para decidir avanço/interrupção.

**Exemplo.** Promova o mesmo digest imutável para uma coorte pequena, avalie error rate/latência/health e prossiga por etapas; interrompa em limite explícito e direcione tráfego à versão saudável.

**Benefícios.** Limita blast radius e fornece feedback real antes da expansão.

**Custos e trade-offs.** Roteamento, observabilidade, compatibilidade de dados e operação de duas versões aumentam complexidade.

**Não aplique se.** Não há tráfego para comparar, migração incompatível não permite coexistência, ou serviço pequeno pode recuperar mais simples e confiavelmente com rollout direto/blue-green.

**Validação.** Exercite análise com falha, abort, rollback/roll-forward e dados/migrações; prove o critério quantitativo e o controle de tráfego.

**Referências.** [Estratégias de deployment](../../references/deployment-strategies/progressive-delivery-and-recovery.md).
