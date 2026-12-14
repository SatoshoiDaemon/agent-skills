# Matemática e movimento

## Interpolação e curvas

Para valores escalares, interpolação linear é `p(t) = a + (b-a)t`, com `t` normalizado entre 0 e 1. Vetores podem interpolar cada componente; cores devem usar espaço de cor deliberado e não uma mistura numérica sem contexto. Interpolação entre poses deve preservar invariantes como volume, limites, unidades e âncoras.

Curvas Bézier cúbicas são especificadas por quatro pontos de controle (com extremos implícitos em 0 e 1). CSS representa os dois pontos de controle: `(x1,y1,x2,y2)`. Para funcionar como easing temporal, `x1` e `x2` devem estar em `[0,1]`; para calcular `y` dado o tempo, é preciso resolver a curva `x(u)=t` e então avaliar `y(u)`. `motionkit easing` usa busca binária para essa inversão. O intervalo de y pode ultrapassar `[0,1]`, permitindo overshoot.

Splines e curvas Hermite dão controle sobre tangentes e continuidade, mas podem produzir overshoot ou inflexões não intencionais. Discontinuidade de posição, velocidade e aceleração correspondem a diferentes ordens de continuidade; não suavize tudo indiscriminadamente, pois impactos e cortes pedem descontinuidade.

## Keyframes, velocidade e aceleração

Keyframes definem amostras ou poses em tempos conhecidos. A velocidade aproximada entre dois valores é `Δx/Δt`; a aceleração é a variação de velocidade por unidade de tempo. O mesmo deslocamento pode parecer diferente se o perfil de velocidade mudar. Registre unidades explícitas e evite extrapolar uma curva entre propriedades com unidades diferentes.

Um overshoot pode sinalizar elasticidade, massa, energia ou comicidade. Inércia e settle precisam de espaço temporal e contraste. Springs são úteis em interações que respondem a continuidade do input; uma mola não é sempre melhor do que easing fixo. O damping controla perda de energia, massa e stiffness alteram resposta natural. Simulações numéricas dependem de integração e passo temporal; documente método e limites.

## Movimento independente de frame rate

Integre usando `dt` medido em segundos, não uma quantidade fixa por frame. Para integração explícita, semi-implícita ou Verlet, teste convergência com passos diferentes e trate `dt` grande após suspensão/troca de aba. Substeps podem melhorar estabilidade, mas têm custo. Amostragem em 24, 30, 60, 120 fps pode mudar discretização e legibilidade sem alterar tempo lógico. Em timeline offline, calcule a posição em `t = frame / fps` para que o resultado não dependa do tempo real do renderer.

## Transformações

Translação, rotação, escala e perspectiva dependem da ordem e do ponto de origem. Matrizes homogêneas compõem transformações; trocar a ordem geralmente muda o resultado. Coordenadas locais, de câmera, de viewport e de mundo devem ser distinguidas. Use quaternions para interpolar orientações 3D sem a descontinuidade e gimbal lock que podem ocorrer com ângulos de Euler; eles são desnecessários para transformações 2D e introduzem complexidade de interpretação.

## Ruído, oscilação e partículas

Ruído branco independente gera tremor; ruído interpolado ou baseado em gradientes pode produzir variação contínua. Senoides são periódicas e fáceis de sincronizar, mas podem parecer mecânicas. Em sistemas de partículas registre seed, distribuição, quantidade, lifespan, emissor, gravidade, forças e política de pooling. Escolha atualização determinística quando reproducibilidade importar. Os custos incluem CPU, memória, draw calls, overdraw, preenchimento de tela e mistura alfa.

## JSON intermediário

`assets/schemas/motion-scene-v1.schema.json` representa keyframes, propriedades, easing, transformações, eventos, markers, loops, dependências temporais e uma variante reduzida. `assets/schemas/README.md` explica o contrato. A schema valida formato; regras de tempo, referências e continuidade ficam em `motionkit.py`. Não existe conversor de renderizador universal nesta versão.
