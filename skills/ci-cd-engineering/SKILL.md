---
name: ci-cd-engineering
description: Design, implement, audit, diagnose, optimize, and maintain CI/CD pipelines using evidence-based architecture, executable analysis, progressive references, security controls, and a strict monthly compute budget. Use across providers and languages; the included parser currently supports GitHub Actions only.
metadata:
  short-description: Engineer reliable CI/CD within a strict budget
---

# Engenharia de CI/CD

Minimize redundant computation, and optimize the verification. Execute the checks needed for quality, security, and reliability without repeating work simply because capacity is available. Keep evidence, promotion, recovery, and developer feedback explicit.

## Regras de decisão

1. **Trate 2.000 minutos faturáveis por mês como teto rígido.** Inclua commits, pull requests, deploys, matrizes, workflows reutilizáveis, schedules, retries, cancelamentos parciais, multiplicadores, auditorias e manutenção. Inclua uma reserva explícita para carga inesperada. Rejeite e reformule qualquer arquitetura cuja projeção ultrapasse o orçamento autorizado. Só o usuário pode autorizar aumento.
2. **Não aprove um orçamento desconhecido.** Identifique fatos medidos, estimativas e simulações. Quando frequência, duração, matriz, multiplicador, retry ou cancelamento forem desconhecidos, use faixas baixo/base/alto e marque a gate como incompleta até haver dados suficientes. Custo desconhecido não é zero.
3. **Separe três tempos.** Minutos faturáveis seguem a unidade e o arredondamento do provedor; minutos consumidos somam computação de todos os jobs; tempo percebido inclui fila, setup, caminho crítico e, quando aplicável, aprovação humana. Um total menor de minutos não garante resposta mais rápida.
4. **Não esconda consumo em runners próprios.** Informe minutos de compute e custos de infraestrutura, capacidade ociosa, storage, rede, manutenção, atualização, isolamento e operação além da cobrança do serviço de CI. O limite rígido mede minutos faturáveis pelo provedor; minutos self-hosted continuam no consumo total e exigem TCO explícito para que a avaliação fique completa.
5. **Preserve os requisitos.** Não remova silenciosamente garantias de segurança, qualidade, proveniência, isolamento, aprovação, confiabilidade ou recuperação para caber no teto. Se o teto e os requisitos não couberem juntos, reformule workload, arquitetura ou processo; apenas o usuário pode elevar o orçamento.
6. **Trate sugestões como hipóteses.** Repetição pode preservar ambientes, trust boundaries, finalidade ou isolamento. Fragmentar pode melhorar segurança ou paralelismo. Cache, execução afetada, cancelamento, paralelismo, schedules e runners próprios só são recomendações após verificar semântica, custos e falsos negativos.
7. **Não confunda interface com capacidade implementada.** Princípios gerais valem entre provedores; os comandos atuais analisam apenas GitHub Actions. Use documentação de GitLab CI/CD, Jenkins, Azure Pipelines, CircleCI e Buildkite como referência, sem afirmar que o adaptador os interpreta.

## Escolha um módulo e carregue apenas o necessário

| Módulo | Tarefa | Conhecimento inicial |
| --- | --- | --- |
| `design` | Projetar arquitetura, DAG, paralelismo e limites de confiança | [fundamentos](references/fundamentals/ci-cd-objectives-and-measurement.md), [grafos e monorepos](references/pipeline-architecture/dependency-graphs-and-monorepos.md) |
| `audit` | Auditar workflow existente e classificar achados | [catálogo de ferramentas](assets/tool-catalog/catalog.md), [segurança](references/supply-chain-security/identity-provenance-and-isolation.md) |
| `optimize` | Reduzir custo e tempo sem perder garantias | [modelo mensal de capacidade](references/cost-engineering/monthly-capacity-model.md), [experimentos](experiments/README.md) |
| `testing` | Selecionar suítes, sharding, testes afetados e gates | [estratégias de teste](references/testing-strategies/selection-sharding-and-confidence.md) |
| `build` | Builds reproduzíveis, cache e artefatos | [cache, reprodutibilidade e promoção](references/build-and-artifacts/reproducibility-cache-and-promotion.md) |
| `deployment` | Publicar e promover com rollout observável | [deployment progressivo e recovery](references/deployment-strategies/progressive-delivery-and-recovery.md) |
| `release` | Versionar, assinar e distribuir release | [segurança e proveniência](references/supply-chain-security/identity-provenance-and-isolation.md), [build e artefatos](references/build-and-artifacts/reproducibility-cache-and-promotion.md) |
| `security` | Proteger pipeline, identidades e cadeia de suprimento | [identidade, proveniência e isolamento](references/supply-chain-security/identity-provenance-and-isolation.md) |
| `runners` | Escolher, isolar e escalar runners | [hospedagem e capacidade](references/runners/hosting-isolation-and-capacity.md) |
| `recovery` | Planejar rollback, roll-forward e falhas parciais | [rollout e recovery](references/deployment-strategies/progressive-delivery-and-recovery.md) |
| `diagnostics` | Investigar ciclo, gargalo, fila, cache e falha | [DAG e monorepos](references/pipeline-architecture/dependency-graphs-and-monorepos.md), [ferramentas](assets/tool-catalog/catalog.md) |
| `migration` | Modernizar ou migrar um pipeline | [capacidades e limites dos provedores](references/providers/provider-capabilities-and-limits.md), [arquitetura](references/pipeline-architecture/dependency-graphs-and-monorepos.md) |

Leia outros módulos só quando a tarefa exigir. Os módulos são independentes e combináveis. As regras de orçamento e segurança acima sempre se aplicam.

## Fluxo de trabalho

1. Identifique o resultado, serviços, eventos, ambientes, regras de promoção, confiabilidade, isolamento, throughput e feedback necessários. Diferencie requisito de hipótese.
2. Leia os workflows/configurações, regras do provedor, scripts chamados, manifests/lockfiles, testes, fluxos de artefato, configuração de runners, permissões, proteção de ambientes e histórico disponível. Não infira comportamento dos comandos apenas pelo nome.
3. Desenhe o DAG por evento e alvo. Inclua condicionais, matriz, chamadas reutilizáveis, retentativas e dependências de serviço. Calcule caminho crítico e custo agregado separadamente.
4. Conte volumes por classe: push/commit, PR, merge queue, deploy por target, release, schedule, rerun e manutenção. Identifique gatilhos sobrepostos sem assumir que eles executam o mesmo trabalho.
5. Faça uma estimativa mensal com duração por job, arredondamento e multiplicadores corretos, cardinalidade, falhas, cancelamentos, fila e reserva. Use dados históricos; sem eles, mostre cenários estimados com faixa e incerteza.
6. Execute o gate de orçamento. Se exceder 2.000, rejeite a arquitetura e compare alternativas. Se incompleta, obtenha dados ou use um limite conservador que ainda não seja apresentado como medição.
7. Avalie otimizações na ordem do risco: deduplicar gatilhos comprovados, cache correto, construir uma vez e promover digest, dependências afetadas com fallback integral, paralelismo controlado, concorrência seletiva e capacidade de runner. Meça cada mudança.
8. Verifique controles de segurança e recuperação depois da otimização: permissões mínimas, segredo isolado de código não confiável, identidade temporária, ação/dependência fixada, artefato imutável, provenance/SBOM quando exigidos, ambiente protegido, smoke/health check, rollback/roll-forward e migração de banco compatível.
9. Registre evidência, classificação, benefício, custo/trade-off, condições de não uso, experimento de validação, dono e plano de reversão. Não declare simulador ou auditoria estática como medição ou prova de produção.

## Ferramentas executáveis

Comece por [`scripts/README.md`](scripts/README.md) e pelo [catálogo de ferramentas](assets/tool-catalog/catalog.md). Exemplo para GitHub Actions:

```bash
python -m pip install -r scripts/requirements.txt
PYTHONPATH=scripts python -m cicd_tools parse .github/workflows
PYTHONPATH=scripts python -m cicd_tools audit --github-actions --input .github/workflows
PYTHONPATH=scripts python -m cicd_tools estimate --input examples/budget-model-within-cap.json
```

O gate aplica o teto rígido de 2.000 minutos faturáveis do provedor à projeção `provider_billable_minutes`; runners próprios aparecem separadamente em consumo e custo operacional. Exija inventário completo (`workflow_inventory_complete: true`), frequência para cada evento disparável, todos os jobs do DAG e hipóteses explícitas para retries/cancelamentos. O parser não inventa durações a partir do YAML. `estimate` sai com código `1` quando minutos faturáveis excedem o limite autorizado e `2` quando há informações insuficientes ou entrada inválida.

## Padrões, estudo de caso, experimentos e avaliação

- Consulte os catálogos navegáveis em [`assets/patterns/catalog.md`](assets/patterns/catalog.md) e [`assets/antipatterns/catalog.md`](assets/antipatterns/catalog.md); aplique por contexto, não por pontuação universal.
- Leia [`case-studies/olympus/README.md`](case-studies/olympus/README.md) para a análise estática do ZIP fornecido. Números de cenário são estimativas identificadas, não métricas históricas.
- Use [`experiments/README.md`](experiments/README.md) para comparar cenários simulados e [`evaluations/README.md`](evaluations/README.md) para avaliar julgamento, falsos positivos, segurança e gate.
- Templates de auditoria, orçamento, segurança, otimização e recuperação estão em [`assets/templates/README.md`](assets/templates/README.md). Exemplos contextuais estão em [`examples/README.md`](examples/README.md).
- Fontes oficiais, padrões e caveats estão em [`SOURCES.md`](SOURCES.md). Revalide documentação de versões, limites e preços antes de mudanças operacionais.

## Limites e atribuições

Ferramentas locais não conectam à conta do provedor, não executam workflows e não enxergam configurações de branch/ambiente, chaves, disponibilidade real de runner ou duração histórica. A inferência de path e duplicação é heurística. A ferramenta de orçamento é tão precisa quanto seus inputs. O conteúdo é agnóstico quanto ao agente e à infraestrutura; PyYAML é a única dependência de runtime para o adaptador inicial GitHub Actions. Verifique [fontes e licenças](SOURCES.md) antes de reutilizar materiais externos.
