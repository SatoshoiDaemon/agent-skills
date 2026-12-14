# Física de movimento e proceduralidade

Física gráfica deve sugerir relações legíveis, não simular sempre o mundo. Declare se a intenção é realismo, peso estilizado, humor, jogo, marca, UI ou abstração. A consistência interna importa mais que fidelidade física quando o mundo é estilizado.

## Cinemática e peso

Para deslocamento `x(t)`, velocidade é `dx/dt`, aceleração `d²x/dt²`. Para uma distância `d` em duração `T`, velocidade média é `d/T`; curva de easing altera pico e aceleração. Uma queda com aceleração aproximadamente constante pode usar `y = y0 + v0 t + ½ g t²`; para impacto, ligue instante de contato a squash/compressão, shake, som e objetos reativos. Um movimento que para instantaneamente tende a parecer sem massa, salvo se travado mecanicamente.

Relacionar massa a percepção envolve mais que escala: aceleração, inércia, tempo de resposta, deformação, sombra, colisão, reverberação e consequência no ambiente. Defina pivô em junta física. Elementos que são parte de um rig não devem divergir de seu pai acidentalmente.

## Springs e amortecimento

Uma aproximação de massa-mola-amortecedor para posição `x` ao redor de destino `x*` é `m x'' + c x' + k(x-x*) = 0`. Razão de amortecimento `ζ = c/(2√(mk))`: abaixo de 1 tende a oscilar; 1 é criticamente amortecida; acima de 1 retorna sem oscilação mais lentamente. Para expressar linguagem visual, derive parâmetros de sensação e duração, teste extremos e clamp/restrinja colisões de acordo com o espaço disponível. Não use spring automática sem medir a forma de onda se precisa de timing determinístico entre engines.

## Antecipação, impacto, settle

Especifique fases em tempo/frame: preparação, aceleração, contato, compressão, rebote, amortecimento e repouso. Para UI, resposta pode privilegiar latência e reversibilidade em vez de massa. Para objeto herói, camadas secundárias podem reagir com atrasos proporcionais. Evite micro-camera-shake em sensibilidade a movimento; ofereça uma versão reduzida e teste a cadência de flashes.

## Follow-through e overlapping action

Descreva a hierarquia causal (corpo, partes, acessórios, sombra, câmera, som), não apenas offsets. Atraso aumenta com flexibilidade e distância ao ponto de contato; excesso converte objeto em gelatina. Interrompa e reverta ações testando meio da animação, não somente início/fim.

## Procedural e partículas

Para saída reprodutível, estado em frame `f` deve depender de `f`, parâmetros imutáveis e seed determinística: `state(f)=g(f, params, seed)`. Use funções analíticas, ruído com hash estável ou cache explicitamente indexado. RNG global mutável, integração de passo variável, tempo de parede e atualização dependente de ordem quebram cold seeking e render paralelo.

Controle custo: máximo de instâncias, vida, densidade, resolução, bounds, culling e qualidade progressiva. Acelerar integração aumenta erro numérico; passos fixos preservam comparação. Para referência visual, explique quais dimensões são simulação e quais são escolha estilística.

## Parallax, oclusão e 2.5D

Separe plano de fundo, meio-plano, sujeito e oclusor em profundidade. Velocidade diferencial comunica distância, mas exige overscan para não revelar borda vazia. Buracos atrás de um cutout precisam de reconstrução; inpainting preenche por estimativa, não recupera pixels históricos. Planeje zonas ocultas, bordas de matte, sombras, foco e planos que passam em frente/atrás do texto. Interrompa suavização de matte em cuts, desoclusões e mudanças de pose.
