# Geometria iconográfica

Geometria cria relações reproduzíveis; julgamento perceptual decide se elas servem. Escolha unidade, canvas, margens, preenchimento ou traço de acordo com a família e o uso. `24 × 24`, traço de `2` e cantos arredondados são convenções úteis em algumas coleções, não regras universais.

## Grid, keylines e ocupação

- Defina um viewBox ou sistema de coordenadas com margem suficiente para strokes, bordas e recortes. Registre a área útil separada do limite do canvas.
- Use unidades compartilhadas para espaçamentos, pesos e alinhamentos. Keylines descrevem círculos, quadrados, diagonais e formas especiais que devem parecer do mesmo porte, não caixas de mesma área.
- Compare ocupação e peso aparente. Um círculo, uma forma angular, uma silhueta irregular e um glifo estreito precisam de caixas diferentes para equilibrar opticamente.
- Use grids rígidos para repetição, alinhamento e exportação em baixa densidade. Flexibilize coordenadas quando a adesão ao pixel grid quebrar curva, equilíbrio ou reconhecimento.

## Traço e junções

Declare espessura nominal, terminações, junções, alinhamento de stroke e eventuais variantes de peso. Traço centrado facilita várias construções SVG, mas não serve para todo estilo. Espaços vazios devem continuar abertos após o stroke e o antialiasing no menor tamanho relevante.

Evite que tangências criem pontas involuntárias; conecte com continuidade clara ou separe por um espaço deliberado. Raio e ângulo repetidos ajudam uma gramática, mas pequenas diferenças podem ser necessárias nas interseções, letras, diagonais ou contornos expressivos. Registre exceções repetíveis.

## Preenchimento, curva e simetria

Considere contornos preenchidos quando linhas internas colapsarem, ao produzir variantes filled ou ao estruturar regiões animáveis. Arcos, curvas quadráticas e cúbicas podem expressar a mesma intenção de formas distintas. Posicione âncoras onde a direção muda; reduza pontos que criam ondulações ou tornam a edição difícil.

Simetria é um ponto de partida. Corrija centralização, peso e overshoot de modo óptico quando o render mostrar desequilíbrio. Preserve simetria quando ela comunicar estabilidade, estado ou identidade. Ajustes devem ser comparados ao lado da versão anterior e em contexto.

## Pixel fitting e equivalência

Coordenadas inteiras podem favorecer nitidez em certos pixels e tamanhos; meia unidade pode ser necessária para strokes pares ou composição simétrica. Densidade do dispositivo, renderer, antialiasing e escala CSS alteram a rasterização. Confirme renderizações nos contextos previstos. Escalabilidade matemática não garante qualidade visual, e pixel fitting não deve deformar o símbolo para uma única tela.
