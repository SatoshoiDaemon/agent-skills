# Fundamentos

## Termos úteis

- **Observabilidade**: capacidade prática de inferir estados e comportamentos relevantes a partir das saídas do sistema. Ela depende da qualidade semântica, contexto, cobertura e acesso aos sinais, não de um produto específico.
- **Monitoramento**: coleta e apresentação contínuas de sinais conhecidos, especialmente para detectar condições definidas. É parte da observabilidade operacional.
- **Diagnóstico**: investigação de um sintoma ou resultado inesperado, escolhendo evidência para distinguir hipóteses.
- **Auditoria**: registro íntegro e controlado de ações e decisões que precisam ser atribuídas, preservadas ou reconciliadas. Não é sinônimo de log operacional nem de trace.
- **Telemetria**: dados emitidos por aplicação, runtime, sistema ou usuário para observação posterior: logs/eventos, métricas, traces e, em alguns contextos, profiles.

Uma métrica agregada pode detectar uma mudança sem revelar quem foi afetado; um trace pode revelar o percurso de uma requisição amostrada sem estimar a taxa populacional; um log pode explicar uma transição sem oferecer denominador confiável. Combine sinais somente quando cada um reduzir incerteza de uma pergunta real.

## Sinais internos e externos

Instrumentação **white-box** expõe estado interno (pools, filas, locks, GC). Verificações **black-box** observam o serviço por sua interface e refletem o resultado que um consumidor vê. Nenhum tipo cobre tudo: sinais internos podem parecer normais enquanto o produto falha; probes externas podem localizar impacto, mas não explicar a causa. Checks ativos geram tráfego e podem consumir recursos.

Há estados conhecidos que a equipe pode nomear e medir (**known unknowns**), além de comportamentos não antecipados (**unknown unknowns**). Esquemas exploráveis, eventos sem cardinalidade explosiva e contexto suficiente ajudam a investigar o segundo grupo, mas não eliminam incerteza.

## Sinais e limitações

- **Logs/eventos** preservam acontecimentos discretos e contexto. São flexíveis, mas formato inconsistente e volume alto dificultam análise e aumentam custo/risco.
- **Métricas** agregam medições de uma população em janelas. São eficientes para tendências e alertas, mas dimensões de alta cardinalidade explodem séries e médias ocultam caudas.
- **Traces** relacionam spans de uma operação distribuída. Facilitam análise de caminho e dependências quando contexto é propagado; amostragem, relógios e spans ausentes limitam conclusões.
- **Profiles** atribuem custo de CPU/memória a código amostrado. São úteis para localização de consumo, mas raramente bastam para explicar correção ou impacto de negócio.
- **Auditoria/eventos de negócio** representam decisões e transições de domínio. Devem preservar semântica e integridade; evite tratá-los como telemetria descartável.

## Modelos operacionais

As **golden signals** (latência, tráfego, erros, saturação) são uma visão de serviço útil, não cobertura de todos os processos. **RED** (rate, errors, duration) organiza operações orientadas a requisições. **USE** (utilization, saturation, errors) investiga recursos. Seus limites: podem ignorar correção de negócio, freshness, completude de jobs, integridade financeira e experiência por segmento. Não converta cada dimensão em métrica sem avaliar custo.

Pergunta operacional antes do painel:

| Pergunta | Sinal inicial possível | Limitação a verificar |
| --- | --- | --- |
| Clientes conseguem concluir a operação? | Resultado de ponta a ponta / eventos válidos e inválidos | Defina população, unidade e resultado correto |
| As requisições estão lentas? | Histograma por operação e taxa de erro | Janela, população e distribuição precisam ser comparáveis |
| Onde a requisição espera? | Trace, logs correlacionados, spans de dependência | Sampling e relógios podem fragmentar o caminho |
| Há job travado? | Idade do trabalho mais antigo, progresso/heartbeat | Um processo vivo não garante avanço útil |
| O recurso está limitando? | Saturação, fila, throttling e erro | Utilização alta isolada não prova saturação |

Correlação indica coocorrência ou pertencimento a uma operação, não causa. Construa uma sequência temporal, valide a qualidade de relógios, use um denominador coerente e procure evidência que descarte hipóteses concorrentes.
