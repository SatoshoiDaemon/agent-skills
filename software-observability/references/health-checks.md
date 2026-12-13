# Health checks e disponibilidade

## Tipos de check

- **Startup**: processo terminou inicialização necessária, com janela para boot lento.
- **Liveness**: processo está travado de modo irrecuperável e precisa ser reiniciado? Mantenha check barato, local e sem dependência remota.
- **Readiness**: instância pode receber a classe de tráfego que lhe será enviada? Leve em conta estado local e dependências indispensáveis ao caminho.
- **Dependency health**: um backend é alcançável/útil? Acompanhe como sinal próprio e não confunda com disponibilidade total da aplicação.
- **Synthetic check**: cliente externo tenta um fluxo limitado e realista; mede experiência ponta a ponta, mas adiciona carga e pode falhar por rede/probe.
- **Heartbeat/watchdog/dead-man's switch**: prova que tarefa periódica publicou progresso dentro da janela ou que ausência de sinal foi detectada. “Processo vivo” não significa trabalho concluído.

Checks têm falsos positivos (probe falha por rede, embora serviço útil) e falsos negativos (endpoint responde enquanto fluxo real está quebrado). Frequência, timeout e profundidade precisam caber no orçamento do serviço; use synthetic checks separados para validar o resultado externo.

## Evitar cascata

Não faça liveness depender de cada serviço externo. Se uma dependência degrada, todos os pods/instâncias podem ser reiniciados ou retirados ao mesmo tempo, reduzindo capacidade e agravando o evento. Checks profundos frequentes podem saturar banco ou causar timeout em cascata. Separe “processo vivo”, “instância pronta” e “dependência com problema”; adote timeout, intervalo, cooldown, retries limitados e budgets de probe.

Uma falha de readiness pode remover tráfego útil se a aplicação suporta degradação parcial ou operação offline. Modele caminhos por capacidade, cache e fallback. Exponha endpoint mínimo, não divulgue versões, stack traces, secrets, endereços internos ou configuração sensível. Proteja endpoints profundos.

Durante graceful shutdown, pare de aceitar novos trabalhos, indique não-readiness, drene trabalho limitado e exporte sinais com deadline. Se uma tarefa não avança, monitore idade do último progresso útil e estado pendente, não apenas heartbeat de processo.
