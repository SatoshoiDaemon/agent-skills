# Confiabilidade, SLI, SLO e SLA

- **SLI**: medida de uma dimensão de serviço experimentada por usuário ou processo, como proporção de operações válidas dentro do prazo, freshness ou completude.
- **SLO**: objetivo da população/janela para uma SLI, com limites e exclusões explícitos. Deve orientar decisão e não ser número decorativo.
- **SLA**: compromisso externo com definições, janela e consequências contratuais; não é sinônimo de SLO interno.
- **Error budget**: fração/quantidade de eventos ruins permitida pelo SLO no período. Indique tamanho, consumo e janela.

Escolha unidade de evento e resultado: requisição, transação, job ou lote. Defina quais falhas contam, cliente elegível, denominador, latency objective e comportamento quando a medição falta. “CPU abaixo de 80%” é condição de recurso, não necessariamente SLI de usuário.

Para objetivo de disponibilidade `target = 1 - bad_budget`, com `N` eventos elegíveis, orçamento inicial = `N × (1-target)`. Com `B` eventos inválidos, burn rate relativo = `(B / N) / (1-target)`, se denominadores e janelas forem comparáveis e válidos. Burn rate 1 consome budget na taxa esperada ao longo do período; não extrapole taxa curta sem declarar hipótese.

Use janelas temporais ou event-based conforme semântica e padrão de tráfego. SLOs com volume pequeno podem oscilar muito. Alertas multi-window podem equilibrar velocidade e ruído, mas não são obrigatórios. Dependências em série multiplicam chances de falha sob hipóteses independentes; sistemas reais têm falhas correlacionadas, fallback e dependências condicionais.

Use SLO formal quando a decisão de equipe, risco ou compromisso justifica custo de definição, coleta e revisão. Para scripts, ferramenta interna ou sistema pequeno, health check e logs podem bastar.
