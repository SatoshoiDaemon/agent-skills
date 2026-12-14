# Estudo de caso: Olympus

## Escopo e método

Este estudo examina as 12 definições presentes no arquivo `workflows.zip` fornecido: YAML, eventos, filtros, dependências entre jobs, runners, permissões, referências de actions, operações declaradas e fluxo de artefatos. É uma **análise estática do ZIP**, não uma auditoria do repositório Olympus completo. O ZIP não contém `package.json`, scripts de build, configuração dos runners, políticas de branch/ambiente, dados de faturamento, resultados de execuções, histórico de falhas ou métricas de duração. Por isso, não há métricas históricas neste relatório.

Não foi possível provar se os comandos chamados por `npm run` executam suites sobrepostas, qual componente depende de cada pacote, se os runners são efêmeros, se os ambientes de produção exigem revisão, ou se as duas instâncias de API produzem bytes idênticos. Estes pontos aparecem como riscos ou informações insuficientes, não como defeitos confirmados.

O material público deste diretório usa nomes e caminhos genéricos. Não contém URLs de produção, nomes de segredos, IDs de aplicações, valores de credenciais ou cópias integrais dos workflows originais. O fixture em [`fixtures/representative-pipeline.ir.json`](fixtures/representative-pipeline.ir.json) preserva relações úteis para análise e deixa tempos e multiplicadores desconhecidos como `null`.

## Arquitetura observada

O conjunto combina CI por caminho, deploys por componente, um workflow reutilizável para deploy de aplicações e auditorias de segurança mensais. A automação de CI roda em `push` para `main` e em `pull_request` para `main`; deploys são acionados por caminhos em `main` e podem ser iniciados manualmente. Há um caminho separado de manutenção mensal de segurança.

```text
pull request ou push em main
 ├─ cancelamento de publicações antigas (apenas push)
 ├─ Semgrep + Gitleaks em runner hospedado
 ├─ validação completa em runner próprio para PR da mesma origem e push
 │   ├─ qualidade, testes e build; envia saídas de build
 │   └─ limpeza do workspace do runner
 ├─ validação do componente Runner em runner hospedado
 └─ contratos, integrações e smoke em runner hospedado
     ├─ baixa saídas já construídas se a validação própria concluiu
     └─ recompila se a validação própria foi ignorada

push de componente em main ou execução manual
 ├─ confirma que o commit ainda é o HEAD de main
 ├─ para mudanças de contrato compartilhado, aguarda deploy compatível do Runner
 ├─ constrói, prepara e testa pacote de deploy
 └─ configura credenciais, publica, verifica readiness e coleta diagnóstico

auditoria mensal
 ├─ dependências, histórico de segredos e sistema de arquivos
 ├─ OSV-Scanner reutilizável
 ├─ CodeQL
 └─ testes de segurança de API e baseline passivo de DAST
```

O grafo total contém 31 definições de job nas 12 workflows. Os jobs hospedados e próprios rodam em paralelo quando não há dependência explícita. Esse número não representa minutos consumidos: faltam duração média, cardinalidade efetiva de matrizes, taxa de cancelamento, tentativas, multiplicadores e frequência de eventos.

## Inventário dos workflows

| Arquivo no ZIP | Gatilhos e escopo | Estrutura e finalidade observadas |
| --- | --- | --- |
| `ci.yml` | `push` e `pull_request` em `main`, com lista ampla de caminhos e exclusões | Cinco jobs: cancelamento de deploys obsoletos no push; scans rápidos de código e histórico; validação completa em runner próprio; validação do componente Runner em runner hospedado; contratos, integrações e smoke em runner hospedado. A saída construída no runner próprio é transferida ao job hospedado quando disponível. |
| `deploy-api.yml` | Push em caminhos de API/contratos e execução manual com operações/targets | Cinco jobs: verifica SHA de `main`, espera o deploy compatível do Runner quando contratos mudam, publica dois alvos de API em sequência pelo workflow reutilizável, ou executa auditoria somente leitura e diagnóstico manual. O segundo alvo depende do sucesso e smoke do primeiro. |
| `deploy-go-true.yml` | Push em código/configuração do serviço de autenticação e execução manual | Um job extenso: instala dependências, testa e compila Go, prepara pacote, sincroniza ambiente, aplica migrações, publica, reinicia, executa smoke test e diagnóstico. |
| `deploy-management.yml` | Push em paths de Management e dependências compartilhadas; execução manual | Confirma o SHA e chama o workflow reutilizável de deploy com entradas e segredos explícitos. |
| `deploy-olympus-modder.yml` | Push em paths do componente, Prisma e scripts de empacotamento; execução manual | Confirma o SHA e chama o mesmo workflow reutilizável de deploy. |
| `deploy-olympus-runners.yml` | Push em código/contratos do Runner; execução manual com seleção de alvo | Três jobs: compila um binário, seleciona alvos provisionados e distribui o mesmo binário numa matriz de deploy. |
| `_deploy-squarecloud.yml` | `workflow_call` | Um job reutilizável de deploy para vários componentes. Valida alvo e credenciais, instala dependências, executa migração conforme entrada, compila, prepara dependências de produção, gera manifesto, materializa certificados quando solicitado, valida pacote, roda smoke, publica, sincroniza variáveis de ambiente, reinicia e verifica readiness/diagnóstico. |
| `deploy-studio.yml` | Push de Studio/ferramentas e execução manual | Dois jobs: verifica o SHA e constrói/publica em runner próprio. A compilação tem timeout de 60 minutos. |
| `deploy-web.yml` | Push em frontend e scripts compartilhados; execução manual | Confirma o SHA e chama o workflow reutilizável. |
| `deploy-worker.yml` | Push em Worker, contratos e partes do backend; execução manual | Três jobs: verifica origem, constrói/testa/empacota e envia o pacote, depois baixa o pacote num job com ambiente de produção, materializa credenciais/certificados, roda smoke, publica e verifica runtime. |
| `runner-smoke.yml` | Push, PR em `main` sobre uma lista de paths e execução manual | Um job de smoke em runner próprio: checa checkout e versão do Node, instala dependências e compila Worker para confirmar que o runner está operacional. |
| `security-monthly.yml` | Agendamento mensal e execução manual | Quatro jobs: dependências/configuração/histórico de segredos, OSV-Scanner reutilizável, CodeQL e testes dinâmicos de API com artefatos de relatório. |

## Padrões bons que devem ser preservados

1. **Fixação de actions por SHA completo.** As referências `uses:` visíveis no ZIP são predominantemente fixadas a SHA de 40 caracteres, inclusive no scanner reutilizável. Isso reduz mudança silenciosa de código externo. A fixação ainda precisa de atualização e revisão periódica; ela não prova a segurança do commit pinado. Imagens Docker referidas por tag de versão não têm a mesma imutabilidade de um digest.
2. **Permissões explícitas e pequenas em vários workflows.** O padrão global é `contents: read`; permissões de escrita aparecem em jobs que enviam SARIF ou cancelam execuções. O job que cancela workflows recebe `actions: write` localmente, em vez de elevar todos os jobs da CI.
3. **Promoção de saída validada no CI.** CI transfere diretórios já construídos ao job hospedado que roda testes de integração e smoke, em vez de reconstruir quando a validação própria conclui com sucesso. A reconstrução ocorre quando o runner próprio é ignorado, o que preserva um caminho para PRs de forks.
4. **Separação entre build e deploy em alguns serviços.** Worker e Runner produzem artefatos em jobs sem segredos de produção e os baixam em jobs que usam ambiente de produção. Worker ainda injeta configuração/certificados no artefato final e testa o ZIP pronto; essa é uma fronteira de confiança intencional.
5. **Deploy progressivo e smoke test por alvo.** Os dois alvos de API são sequenciais e o segundo depende do resultado do primeiro. O workflow compartilhado verifica a prontidão após publicar. A ordem limita blast radius e não deve ser removida para obter paralelismo.
6. **Workflow reutilizável para o processo comum de deploy.** Um único ponto concentra allowlist de caminhos, validações do pacote, tratamento de segredos/certificados e diagnóstico. Os chamadores passam entradas e segredos de forma explícita.
7. **Auditoria ampla em agenda própria.** O scanner de histórico, auditoria de dependências/configuração, CodeQL e DAST têm escopo diferente dos scans rápidos por mudança. Escalonar a varredura mais custosa mantém defesa em profundidade; não se deve eliminá-la apenas para reduzir minutos.
8. **Smoke e diagnóstico depois da publicação.** O fluxo testa o artefato final antes do envio e verifica readiness/estado depois. Esses controles encontram falhas de pacote e de runtime que um build verde não detecta.
9. **Concorrência tem política diferente para CI e deploy.** CI cancela execução antiga da mesma referência; deploys por componente não se cancelam no meio, evitando interrupção de publicação ou estado parcial.

## Achados e classificação

### Fatos confirmados pelo YAML

| Achado | Evidência estática | Impacto prático |
| --- | --- | --- |
| Deploy de API recompila o mesmo componente para cada alvo sequencial | Os jobs `deploy-api-01` e `deploy-api-02` chamam o mesmo workflow reutilizável. O job reutilizável executa `npm ci`, build do componente, instalação de dependências de produção e preparação/compactação do pacote em cada chamada. | Há trabalho de instalação/build repetido por alvo. Cada pacote final ainda precisa manter identidade, configuração e smoke corretos; reutilizar um pacote só é válido após comprovar mesmo conteúdo e separar segredos/configuração do build. |
| Construção de Runner é promovida entre targets | O fluxo compila uma vez, envia o binário e o job em matriz baixa o artefato para os alvos selecionados. | É um exemplo efetivo de promoção de artefato. A preparação por alvo pode permanecer se empacotamento, configuração ou smoke variar. |
| Worker cruza uma fronteira de credenciais por meio de artefato | O pacote é construído/testado num job e baixado por outro job com ambiente de produção; a segunda etapa materializa certificados e executa smoke no ZIP resultante. | O `npm ci` no deploy ocorre em outro ambiente e pode fornecer dependências aos scripts de publicação. Não é desperdício comprovado sem saber quais dependências são exigidas; pode-se reduzir após separar ferramentas de publicação do monorepo. |
| `npm ci` não é o único mecanismo de resolução do pacote final | Após o build, os deploys instalarem dependências de produção com `npm install --omit=dev --legacy-peer-deps --package-lock=false`. | Essa etapa não fornece a mesma reprodutibilidade que `npm ci` com lockfile. A resolução transitiva final pode variar entre execuções; substituir exige validar o pacote de produção e dependências nativas. |
| Workflows reutilizáveis de deploy não têm timeout de job explícito no arquivo | O job em `_deploy-squarecloud.yml` não define `timeout-minutes`; outros jobs de deploy/checagem também omitem esse limite, enquanto CI e Studio o definem. | Execuções travadas ficam limitadas pelo padrão do provedor, não por um limite de custo deliberado em cada job. Definir limites a partir de medidas e manter limites de etapa para operações externas. |
| CI de PR e `runner-smoke` podem iniciar por mudanças semelhantes | Ambos escutam `pull_request` e `push` em `main`; a lista de paths do smoke inclui Worker, contratos/pacotes, Prisma, lockfiles e workflows. A CI também cobre esses grupos amplos. | Há invocações paralelas sobre a mesma mudança. O smoke confirma disponibilidade do runner, mas o build de Worker pode coincidir com o build completo da CI. Comparar logs de duração/etapas antes de fundir ou alterar o gatilho. |
| CI usa cache de pacotes Node, mas o ZIP não declara cache de build remoto | Há `setup-node` com cache de npm e instalações `npm ci`; não aparece cache explícito de outputs de compilação. | Cache de pacotes reduz download, mas não elimina instalação, testes ou compilação. Medir hit rate, tempo economizado e risco de chave obsoleta antes de criar cache de build. |
| CI exclui `ci.yml` dos próprios paths de push e PR | A lista inclui `.github/workflows/**` e exclui explicitamente `ci.yml`. | Uma alteração isolada nessa workflow não inicia a própria CI. `runner-smoke` pode executar por path, mas não valida a política completa de CI. Confirmar proteção de branch e adicionar validação de configuração independente/sempre ativa. |
| O workflow compartilhado de API+Management+Web executa migração condicional, build, empacotamento e deploy no mesmo job | `_deploy-squarecloud.yml` combina essas fases numa única execução em ambiente de produção. | Reuso de configuração reduz deriva, mas uma falha na fase final pode exigir repetir build e instalação. Separar uma etapa de artefato imutável economiza esse custo apenas se for possível sem incluir credenciais no artefato. |

### Riscos potenciais, não vulnerabilidades confirmadas

- **Runner próprio compartilhado entre código de PR e produção.** CI e `runner-smoke` aceitam PRs da mesma origem no rótulo de runner próprio. O deploy de Studio usa rótulo semelhante com ambiente de produção. O YAML não informa se a pool é a mesma, se os hosts são efêmeros ou isolados, nem as regras de aprovação do ambiente. Se um host persistente aceitar código não confiável e depois executar deploy com segredos, limpeza do workspace não remove processos, serviços, credenciais fora do workspace ou estado do host. Separar pools por confiança ou usar runners efêmeros para PRs; não pôr segredos de produção no runner de PR.
- **Dependências de ferramenta fora do lockfile.** `npm install` sem lockfile, tags Docker mutáveis e pacotes do sistema instalados via `apt-get` podem variar com o tempo. Cada uma pode ter motivos operacionais; validar uma solução de lock/container antes de alterar.
- **Proveniência criptográfica não demonstrada.** Existem manifestos e SHA-256 em etapas de deploy, mas o ZIP não mostra assinatura nem atestação de proveniência para o artefato final. O digest liga publicação a conteúdo; sem assinatura/identidade verificável, não prova quem o construiu nem sob que parâmetros.
- **Manifesto público e pacote privado têm escopos diferentes.** No reusable, o manifesto do conteúdo sem certificados é criado antes da materialização de certificados; depois é compactado e o SHA-256 do ZIP final é calculado separadamente. Essa separação evita publicar certificados no manifesto, mas não mostra no YAML uma atestação assinada ligando os dois estágios.
- **Deploys acionados por path compartilhado.** Vários deploys incluem lockfile, pacote raiz e scripts comuns nos filtros. Uma alteração compartilhada pode publicar serviços distintos no mesmo push. Isso é correto se os artefatos forem afetados; pode ser trabalho desnecessário para alterações que não influenciam runtime.
- **Path filters cobrem a pasta inteira da aplicação.** CI executa o conjunto amplo para mudanças em `apps/**`; não há classificação explícita por dependências do monorepo no YAML fornecido. Reduzir o conjunto sem grafo validado pode omitir contratos, migrações ou testes cruzados.
- **Sem limite explícito de retries nem orçamento de falhas.** Há retries e polling dentro de scripts customizados, mas seus budgets e durações não estão disponíveis no ZIP. A política `cancel-in-progress` contabiliza também a parte já consumida de execuções canceladas.
- **Configuração real de ambientes protegidos é externa.** A declaração `environment: production` é evidência de vínculo ao ambiente, não de reviewers obrigatórios, branch allowlist ou proteção de segredos. Conferir na plataforma antes de concluir a auditoria.

## Sobreposição de gatilhos e contexto

| Mudança | Workflows que podem disparar | Avaliação |
| --- | --- | --- |
| Código de Worker, contratos, Prisma ou lockfile | CI, `runner-smoke`, `deploy-worker` em push para `main` | O deploy precisa compilar/empacotar o runtime; CI precisa proteger qualidade/integração. O smoke específico de runner pode agregar valor quando valida a máquina, mas seu build/instalação por toda mudança parece sobreposto e deve ser medido. |
| Alteração em protocolo compartilhado pelo Runner e API | CI, deploy dos Runners e deploy da API | API espera o deploy do Runner no mesmo SHA quando identifica mudanças de contrato. Essa coordenação é uma garantia de compatibilidade, não redundância a remover. |
| Lockfile ou script compartilhado de empacotamento | Um ou mais deploys, além da CI | O filtro amplo pode ser necessário se a mudança afeta todos os pacotes. Construir o grafo de consumidores e comparar com esses globs antes de estreitar. |
| Arquivo `ci.yml` isolado | `runner-smoke` pode executar, mas `ci.yml` se auto-exclui | Não há evidência de verificação de todo o YAML/expressões/segurança da CI nesse caso. Manter uma checagem de sintaxe/estrutura que sempre avalia mudanças em workflows. |
| Auditoria de segurança agendada | `security-monthly`, separada de CI | Os checks têm cobertura complementar e relatório de longo prazo; não é duplicação demonstrada dos scans rápidos. A frequência deve ser ligada ao SLA de segurança e à janela de exposição, não só a custo. |

Filtros de path são seletores aproximados, não um grafo de dependências. Os filtros podem usar arquivos comuns para iniciar vários deploys. Recomendação: classificar componentes por dependências de código, schema, configuração, geração e testes de contrato; executar validação integral quando mudar build tooling, arquivos compartilhados ou quando o classificador não souber responder. Preservar gatilho manual para diagnóstico e recuperação.

## Arquitetura otimizada proposta

Otimizar a mesma política de qualidade e segurança com menos repetição, mantendo verificações obrigatórias:

1. **Uma unidade de verificação por revisão.** Use merge queue ou outro mecanismo que teste a árvore exata que será integrada. Rode scans rápidos e checks de formato/segurança em todo PR; use grafo de dependências validado para selecionar os testes e builds afetados; execute testes de contrato e integração transversais onde os consumidores sejam afetados. Qualquer alteração em tooling, contratos globais, migração compartilhada ou dependência não classificada aciona fallback integral. Alterações de testes de configuração passam por validator sempre ativo.
2. **Não repetir automaticamente a CI após merge já validado.** Se o SHA/árvore promovida for exatamente o resultado que passou na verificação obrigatória da fila, carregue evidência por commit e não repita os mesmos testes. Para push direto, commit alterado, ausência de evidência ou resultado expirado, execute verificação completa. O build confiável para release continua ocorrendo no contexto protegido.
3. **Construir uma vez por componente e promover por digest.** Depois da verificação, gerar um pacote de runtime imutável por componente/commit, manifesto com SHA-256, SBOM e atestação assinada de origem/configuração. Smoke testa exatamente esse artefato. Cada deploy verifica commit e digest, injeta somente configuração de destino, publica e executa readiness test. Para API-01/API-02, conservar promoção sequencial e smoke entre alvos. Se houver alteração de contrato compartilhado, manter a barreira existente: confirmar que o Runner compatível foi implantado no mesmo SHA antes de publicar a API; a espera/polling de até 60 minutos termina em falha fechada e não pode ser removida nem paralelizada sem garantia equivalente.
4. **Separar código de configuração confidencial.** Evitar rebuild do source quando a variação por target for apenas credencial/variáveis. Se o host exige certificados dentro do ZIP, construir o conteúdo comum uma vez, compor o pacote final por alvo sem reconstruir código e validar cada pacote. Não promover um pacote comum até comparar os arquivos e digests e confirmar que a diferença é apenas segredo/configuração autorizada.
5. **Reusar com limite claro.** Manter workflow reutilizável para operações comuns (verificação do destino, upload, reinício, smoke, logs). Fazer com que receba artifact id/digest e dados mínimos do alvo; não repetir etapas caras de build/instalação em cada invocação. Evitar concentrar toda lógica de build, migração e deploy num job com permissões de produção se as fases puderem ser isoladas sem aumentar risco.
6. **Preservar runner e ambiente por fronteira de confiança.** Código de PR executa em hosted ou runner efêmero restrito, sem segredos e sem acesso à rede/serviços de produção. Jobs privilegiados de deploy rodam só em contexto confiável, com ambiente protegido, credenciais OIDC/temporárias onde o destino suporta e permissões mínimas. Auditar imagens, limpeza e capacidade dos runners próprios; registrar seus minutos consumidos e custo operacional mesmo quando o provedor não cobra minutos. Fazer smoke do toolchain próprio quando imagem/configuração do runner mudar e em uma agenda proporcional, não em toda mudança de código de Worker, desde que o smoke não esteja cobrindo uma garantia diferente.
7. **Ajustar concorrência pelo alvo.** Continuar cancelando CI obsoleta e serializando deploy por serviço. Não cancelar uma publicação parcialmente concluída. Não paralelizar o rollout API-01/API-02 sem substituir a etapa de aprovação/readiness por controle equivalente.
8. **Manter a auditoria mensal de segurança.** Fixar imagens por digest ou manter atualização automatizada e revisada das tags; executar a rotina completa e scans rápidos. Separar relatórios da fonte e retenção de artefatos. Medir quais scans são realmente redundantes antes de mover frequência.
9. **Adicionar timeouts, retries e orçamento como política executável.** Limites por job e etapa derivados de p95 observado; retries limitados e só para falhas transitórias; registrar minutos tentados, cancelados, consumidos e faturados. Antes de aceitar um workflow, simular frequência, matriz, agenda, deployments, concorrência, taxa de falha e reserva com o quality gate de orçamento. A projeção deve permanecer no máximo em 2.000 minutos faturáveis/mês; qualquer cenário adotado acima disso é recusado e reformulado.

```text
PR / merge queue
 ├─ valida configuração e segurança rápida
 ├─ classifica dependências afetadas (fallback integral se desconhecidas)
 ├─ executa testes selecionados + contratos consumidores afetados
 └─ publica evidência vinculada ao SHA verificado
          │
          ▼ SHA/árvore comprovadamente igual e resultado válido
build confiável do componente (sem segredos de deploy)
 ├─ instala por lockfile / cache com chave e invalidação verificadas
 ├─ constrói, valida, gera SBOM, digest e proveniência assinada
 └─ smoke no pacote imutável
          │ mesmo digest
          ▼
se contrato compartilhado mudou: aguarda Runner pronto no mesmo SHA (timeout 60 min; timeout bloqueia API)
          │
          ▼
deploy protegido por componente
 ├─ credenciais temporárias e configuração de destino
 ├─ smoke/readiness
 └─ promoção sequencial dos demais targets após sucesso
```

### Comparação

| Dimensão | Arquitetura do ZIP | Proposta |
| --- | --- | --- |
| Feedback de PR | Suite ampla por paths; runner próprio + jobs hospedados; cancelamento por referência | Suite obrigatória rápida + seleção por grafo validado; fallback integral; fila verifica árvore final. |
| Build | CI constrói saídas para integração; workflows de deploy recompilam; reusable deploy reconstrói por chamada/alvo | Build confiável único por componente/commit; promove artefato por digest; só recompõe configuração final específica do alvo. |
| Deploy progressivo | API-01 e API-02 em série com smoke após publicação | Mantido; elimina rebuild, não a validação/readiness entre instâncias. |
| Segurança | Actions fixadas, permissões geralmente read-only, produção por environment, auditoria mensal | Preservado; runner não confiável isolado, tokens temporários, atestação assinada e regras externas de ambiente verificadas. |
| Seleção monorepo | Globs amplos e listas manuais por serviço | Grafo explícito de componentes/contratos, com regra de fallback e revisão de alterações ao mapa. |
| Cache | Cache npm; sem evidência de cache de build | Cache determinístico com chave por lockfile/toolchain e medição de hit/miss; build remoto apenas se custo total compensar. |
| Falhas e recuperação | Concorrência por componente, verificações de origem, smoke e diagnóstico | Mantém esses controles; retry budget, timeout e rollback/roll-forward documentados e testados. |
| Custo | Frequência/duração desconhecida; artefato não sempre promovido entre etapas | Orçamento calculado no design e em qualidade gate; minutos hosted, próprios, cancelados e percebidos medidos separadamente. |

## Estimativas e limite de 2.000 minutos

As faixas abaixo são **estimativas de planejamento**, não observações do projeto. Foram usadas hipóteses deliberadamente visíveis para mostrar como a conclusão muda com frequência. Elas assumem runner hospedado Linux com multiplicador `1,0`, três jobs hospedados da CI executados por evento, e tempos típicos de 8–18 min para scans rápidos, 5–18 min para Runner hosted e 20–45 min para integração/smoke. Um PR de fork pode exigir build adicional e exceder essa faixa. Uma chamada a deploy de componente custa aproximadamente 20–50 min; cada alvo de API conta como chamada separada porque o reusable rebuilda. A auditoria mensal soma 60–180 minutos faturáveis entre jobs paralelos. Os cenários baixo/médio/alto consideram, respectivamente, 3/25/60 validações de PR, 2/18/45 validações de push ou merge, 2/12/30 publicações por alvo, 1 auditoria mensal e 1/4/12 tentativas parciais canceladas ou repetidas. Em cada cenário há no máximo uma publicação de Studio em runner próprio; minutos próprios foram estimados à parte. As faixas incluem 20% de reserva sobre falhas/cancelamentos modelados; a organização deve substituir multiplicadores e faixas por sua fatura e históricos. As faixas ainda excluem a barreira Runner→API: se o polling ocupar um runner hospedado, reserve até 60 minutos faturáveis por publicação mensal afetada; sem frequência, classe de runner e duração observada, a projeção completa e o gate permanecem incompletos.

O modelo mensal é:

```text
minutos faturáveis = Σ(eventos × minutos dos jobs × multiplicador de cobrança × execuções de matriz)
                 + deploys por alvo + auditoria agendada + retries + tempo já faturado antes de cancelamento
projeção faturável = minutos faturáveis × (1 + reserva explícita)
aceitar somente se limite_superior_da_projeção <= 2.000 minutos faturáveis
registrar separadamente consumo self-hosted e seu custo operacional/TCO
```

`workflow_call` não é gratuito nem um fator de multiplicação automático: some os jobs executados em cada chamada e multiplique pelas chamadas/alvos. Um job de matriz também é multiplicado pela cardinalidade efetiva. Minutos cancelados são cobrados/consumidos conforme o estado e a política do provedor e precisam entrar como execuções parciais, não como zero. A taxa real de cobrança e arredondamento precisa ser verificada na conta.

| Cenário | ZIP: faturável hospedado | ZIP: self-hosted consumido (estimativa) | Proposta: faturável hospedado (gate; exclui espera Runner→API) | Proposta: self-hosted consumido (estimativa) |
| --- | ---: | ---: | ---: | ---: |
| Baixo | **300–800** | **150–450** | **175–405 — projeção incompleta até incluir a espera** | **25–75** |
| Médio | **2.080–5.170 — rejeitar** | **1.080–3.350** | **940–1.800 — projeção incompleta até incluir a espera** | **20–75** |
| Alto | **5.040–12.470 — rejeitar** | **2.600–8.180** | **2.210–4.135 — rejeitar e reformular** | **30–75** |

Para o ZIP, estima-se 20–60 minutos consumidos por execução de validação própria, mais 5–15 para o smoke próprio quando acionado e 20–60 para uma publicação de Studio em runner próprio. Para a proposta, a hipótese por validação é 15–28 minutos em PR e 16–28 em merge queue após selecionar testes por dependências, 4–7 minutos por publicação hospedada de target usando artefato já construído, 60–180 minutos para a auditoria mensal e 4–10 minutos por cancelamento parcial; a publicação especializada de Studio foi estimada em 20–60 minutos próprios. Esses valores **ainda não foram medidos**. Minutos próprios são uso de recurso e TCO separados do limite faturável, e precisam de custo variável e manutenção explícitos para que o gate seja completo. A proposta média só poderá passar depois de incluir a frequência e o polling da barreira Runner→API e demonstrar que o limite superior faturável permanece em 2.000 minutos. Não se reduz uma garantia de segurança, qualidade ou disponibilidade para forçar o aceite.

Minutos faturáveis, consumo e espera são indicadores distintos:

- **Faturáveis:** soma dos minutos cobrados pelo provedor, após multiplicador e regras reais de billing. É o valor protegido pelo limite de 2.000.
- **Consumidos:** tempo de CPU/runner de todo job, inclusive self-hosted e execuções canceladas. Runner próprio pode zerar a linha de cobrança do provedor sem zerar custo de VM, energia, capacidade ociosa, patching, incidentes e manutenção; essas métricas e custos devem ser exibidos separadamente.
- **Percebidos:** tempo de fila mais o caminho crítico dos jobs necessários para concluir o gate. Jobs paralelos somam custo, mas não necessariamente espera. Um job que depende do resultado do anterior alonga o caminho crítico.

## Dados necessários para converter estimativas em orçamento aprovado

Exportar no mínimo 30 dias (preferível 60–90): execuções por evento/branch, attempts e cancelamentos, job duration, runner OS/size/multiplier, número médio e máximo de alvos de cada matriz, fila e wait time, deploys e retries, schedules, cache hit/miss, duração de testes, ocorrência de build fallback, minutos self-hosted e capacidade/custo operacional. Cruzar por `workflow`, `job`, componente, SHA e motivo de falha, removendo dados sensíveis dos relatórios.

Depois, calibrar p50/p90 por classe de mudança, por target e por cenário de falha; usar p90 ou limite superior para a gate. A margem não deve ficar oculta em média: separar reserva para pico e manutenção. Se não houver dados suficientes, manter as faixas com rótulo de estimativa e só aprovar uma arquitetura cujo limite superior couber no teto.

## Referências internas da skill

- [Dependências e monorepos](../../references/pipeline-architecture/dependency-graphs-and-monorepos.md)
- [Reprodutibilidade, cache e promoção](../../references/build-and-artifacts/reproducibility-cache-and-promotion.md)
- [Identidade, proveniência e isolamento](../../references/supply-chain-security/identity-provenance-and-isolation.md)
- [Modelo mensal de capacidade e custo](../../references/cost-engineering/monthly-capacity-model.md)
- [Hospedagem, isolamento e capacidade dos runners](../../references/runners/hosting-isolation-and-capacity.md)
- [Seleção, sharding e confiança nos testes](../../references/testing-strategies/selection-sharding-and-confidence.md)
