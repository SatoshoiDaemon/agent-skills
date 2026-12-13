# Construção geométrica

Geometria dá previsibilidade e facilita edição; ela não prova qualidade. Escolha unidades, primitivas e restrições pelo problema. Preserve ajustes livres quando a regularidade matemática deixar a forma dura ou mal equilibrada.

## Primitivas e sistemas de coordenadas

Construa com retângulos, círculos, elipses, polígonos e paths. Uma grade ou uma unidade comum ajuda a relacionar módulos, espessuras, margens e intervalos. Registre a grade só quando ela for reutilizada ou necessária para editar. Escalas responsivas devem decorrer de um viewBox e de um comportamento de encaixe conhecidos.

Transformações afins podem ser combinadas numa matriz 2D `[a b c d e f]`: rotação, escala, cisalhamento e translação. Considere a ordem da composição e a origem. Transformar os pontos antes de serializar pode facilitar interoperabilidade; transformar grupos preserva editabilidade e intenção. Evite cadeias profundas difíceis de revisar.

## Paths e curvas

Use comandos de linha para arestas, arcos elípticos para trechos circulares e curvas quadráticas ou cúbicas para formas orgânicas e transições. Posicione âncoras onde a direção muda ou a forma precisa de controle. Em segmentos cúbicos, os handles definem a tangente inicial e final. Handles colineares favorecem continuidade tangencial; handles colineares e de comprimentos compatíveis podem aproximar continuidade de curvatura, mas o resultado ainda precisa ser inspecionado.

Fechar um subpath une o último ponto ao primeiro. Um path pode conter subpaths externos e internos; `fill-rule="evenodd"` alterna preenchimento conforme cruzamentos, enquanto `nonzero` usa orientação e winding. Compare a regra com a estrutura do desenho e com o editor de destino.

## Simetria e booleanos

Reflexão e rotação geram módulos consistentes. Mantenha um eixo compartilhado enquanto constrói e quebre a simetria de forma localizada se isso melhora ritmo, orientação ou personalidade. Operações de união, subtração, interseção e divisão podem simplificar a forma final; confira os contornos no zoom de produção para evitar fendas e sobreposições visíveis.

## Precisão e correção visual

Use precisão suficiente para preservar a curva e a exportação; dígitos excessivos dificultam edição sem necessariamente melhorar a renderização. Ângulos e raios repetidos são úteis quando a família os pede. Valores quase iguais podem parecer acidente, mas ângulos e curvaturas livres também podem ser intencionais. Marque correções ópticas separadamente das medidas-base, para que a exceção seja compreendida.

## Controle de complexidade

Conte âncoras ou comandos como indícios, não como metas. Um desenho orgânico detalhado pode pedir muitos pontos; um símbolo simples pode ser mal resolvido mesmo com poucos. Avalie se cada ponto altera a forma, se a curva continua suave em tamanho final e se simplificar elimina informação necessária.

Para noções de comandos e estrutura, leia `svg-engineering.md`; para diferenças perceptuais entre formas medidas igualmente, leia `optical-corrections.md`.
