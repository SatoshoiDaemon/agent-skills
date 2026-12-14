# Cinematografia, enquadramento e montagem

## Nomeie o movimento corretamente

- **Pan / tilt / roll:** rotação da câmera sobre seus eixos; campo de visão e perspectiva da posição não mudam.
- **Dolly / truck / tracking:** translação da câmera; parallax e relações de perspectiva mudam.
- **Zoom:** alteração da distância focal ou do campo de visão sem translação da câmera. Pode alterar compressão/perspectiva de forma diferente de dolly.
- **Crane / pedestal:** movimento vertical da câmera.
- **Orbit:** câmera muda posição ao redor de um alvo; declare alvo e arco.
- **Rack focus:** muda plano de foco; não é zoom.

Em 2D, esses movimentos podem ser simulados com escala e pan do canvas; registre-os como transformações gráficas, não como prova de câmera física.

## Enquadramento e lente

Defina tamanho de plano, altura/ângulo, distância focal aproximada ou sensação de lente, perspectiva, profundidade de campo, foco inicial/final, espaço para movimento e relação sujeito/fundo. Lente curta e longa mudam perspectiva e compressão; evitar black corners em rotação requer overscan. Para 2.5D, o plano de fundo não possui pixels reais nas regiões recém-reveladas: planeje preenchimento e parallax antes de animar.

## Continuidade entre planos

Confira eixo de ação, direção de olhar, screen direction, escala, posição de âncoras, luz e estado dos objetos. Match cuts podem casar shape, movimento, posição, cor, gesto, som, palavra ou conceito. Registre qual variável casa; não diga “pixel-exact” sem comparar frames reais após renderização.

Montagem articula plano, corte, duração, ritmo e relação audiovisual. Use tempo de leitura e estrutura causal para escolher densidade. Um cut seco pode ter mais intenção que uma transição com efeitos. Dissolve sugere coexistência/transformação, mas pode criar dupla imagem e reduzir legibilidade.

## Luz, cor e composição espacial

Key/fill/rim, fonte aparente, dureza, temperatura, direção, queda, bounce, reflexão e sombra compõem volume. Para props renderizados em 3D sobre footage, casar direção e qualidade de luz costuma ser mais importante que um material complexo. Brilho e reflexo dependem de ambiente, roughness e tone mapping; alpha premultiplicado deve ser interpretado corretamente no compositor.

## Sequência e câmera gráfica

Planeje caminho em espaço e tempo, aceleração, overshoot, foco, distância de overscan e ponto de repouso. Um zoom pode manter ponto de interesse fixo com transform-origin/anchor, ou deslocá-lo deliberadamente. Compare com sequência de frames e waveform de posição/velocidade para evitar mudança acidental de foco. Renderize extremos e instantes antes/depois de cada cut.
