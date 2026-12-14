# Timing, easing, amostragem e ritmo

## Tempo em frames

Para taxa racional `N/D` quadros por segundo, o timestamp ideal do quadro `f` é `t = f × D/N`. Duração de uma sequência com `F` quadros é `F × D/N`; o último quadro exibido começa em `(F-1) × D/N`. Guarde taxas como razão inteira, por exemplo `24000/1001`, e não arredonde para 23.98 ao converter eventos. O contêiner pode relatar duração de áudio e vídeo diferentes por time base, GOP ou frame final.

Escolha um relógio autoral (frames de entrega, amostras de áudio ou ticks) e converta em limites explícitos. Se cues vierem em milissegundos, use racional ou inteiro em milissegundos e defina política de quantização. Não some floats para construir eventos de longa duração; o erro cumulativo aparece perto de cortes.

## Timing, spacing e pacing

- **Timing**: duração e instante de uma mudança.
- **Spacing**: mudança espacial entre amostras; com taxa constante, espaçamento constante implica velocidade constante.
- **Pacing**: padrão de durações, densidade, pausas e contraste ao longo de uma cena ou peça.

Um beat sheet deve declarar os pontos de atenção, a ideia ou ação, a janela de leitura, o estado inicial/final, a relação com voz/música e a transição prevista. A duração depende de conteúdo, familiaridade, idioma, densidade e dispositivo; não existe cadência universal de cortes.

## Easing e curvas

Uma easing mapeia progresso normalizado `u ∈ [0,1]` para progresso `E(u)`. Para cubic Bézier, `x1` e `x2` pertencem a `[0,1]`; os controles `y1/y2` podem exceder esse intervalo para overshoot. O valor de y é obtido resolvendo a coordenada x paramétrica para o parâmetro `t` e avaliando y. `E'(u)` dá velocidade normalizada por unidade de progresso; multiplique por distância e duração para obter unidades/segundo. Uma derivada finita em CLI é uma estimativa, não física exata.

`steps(n, start/end)` modela mudança discreta. Use para poses seguradas, contadores ou pixel art; escolha posição dos degraus conscientemente para evitar um frame vazio/duplicado no início. Springs e back easing podem ultrapassar o destino: reserve espaço de quadro, não faça clamp silencioso se o overshoot é a intenção.

O catálogo preserva seis curvas do projeto documental: `EXPO_OUT_SNAP`, `WHIP_BELL_INOUT`, `ANTICIPATE_EXIT_IN`, `BACK_OVERSHOOT_POP`, `SMOOTH_PAN_SINE` e `NEVER_DEAD_DRIFT`. Foram registradas como presets dessa referência, não como curvas obrigatórias.

## Frame rate e exposição

Separe três variáveis: taxa de entrega, taxa de amostragem de poses e tempo de exposição/shutter. Motion blur pode integrar movimento rápido dentro de uma exposição; não recupera detalhes ausentes nem torna toda taxa baixa fluida. Posterização segura estados por vários quadros de entrega; quantize fase e duração, depois inspecione a sequência. A 30 fps, 10 fps pode se mapear em três quadros por pose; 12 fps resulta em holds alternados de 2 e 3 quadros. Isso descreve cadence, não uma garantia de suavidade perceptual.

Cadência efetiva pode ser aproximada contando runs de hashes idênticos ou mudanças em pixels, mas ruído/grão, dithering, compressão, movimento pequeno e exposição alteram a medida. Repetições podem ser pausas autorais ou uma falha. Relatórios devem incluir método, limiar e timestamps; não declarar “FPS visual real” como medida inequívoca.

## Ritmo visual e acústico

Monte contraste entre aceleração e pausa, detalhe e respiro, escala íntima e contexto. Sincronize um som a contato percebido no quadro renderizado. Música pode usar subdivisão diferente da edição; relação sincopada também é intenção. Avalie inteligibilidade de fala, mascaramento, clipping e loudness contra a especificação de destino.

### Ferramentas locais

`python3 scripts/mg.py timing easing sample EXPO_OUT_SNAP --format svg --out /tmp/easing.svg` gera curva de progresso; JSON/CSV incluem velocidade e aceleração estimadas. `timing timeline validate` verifica frames inteiros, duplicatas, IDs e limites. O resultado é um contrato de tempo independente de engine, não um renderer.
