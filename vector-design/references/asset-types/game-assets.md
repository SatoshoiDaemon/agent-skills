# Assets gráficos para jogos

## Objetivo

Dar leitura, identidade e orientação em jogo, interface, material promocional ou coleção: equipamentos, recursos, itens, avatares, medalhas, efeitos e placas podem compartilhar uma gramática visual.

## Princípios e método

Descubra a câmera, escala na tela, plataforma, paleta do mundo, estado de iluminação, fundo médio, distância de leitura e pipeline de engine. Separe silhueta, categoria e raridade/status em sinais planejados. Para uma família, compare assets em escala relativa de uso e defina o que muda entre itens e o que continua fixo.

## Convenções e critérios próprios

Silhueta pode distinguir tipos antes do detalhe. Em inventário pequeno, detalhes internos podem desaparecer; em ilustração de coleção, a ornamentação pode fazer parte do valor. Cor pode sinalizar raridade, mas use formato, contorno, rótulo ou composição se o estado precisar ser distinguido sem cor. Confira contraste contra cenas dinâmicas e variação de fundos.

## Exemplo comentado

Uma liga usa três emblemas com o mesmo escudo, borda dupla e centro alinhado. Cada rank adiciona um motivo de estrela e muda um acento nomeado. A progressão se lê tanto pela cor quanto pela contagem e composição; o exemplo `assets/examples/orbit-rank/` demonstra essa regra sem impor um estilo de fantasia a outros jogos.

## Erros recorrentes

- Diferenciar níveis somente por brilho, cor ou número de partículas.
- Usar detalhes que somem na escala do inventário ou ficam serrilhados na câmera.
- Misturar perspectiva de cima, frontal e isométrica na mesma família.
- Usar glow ou sombras para compensar uma silhueta fraca.
- Tratar exportação SVG como necessariamente aceita pela engine de jogo.

## SVG e entrega

Confirme formato, atlas, dimensões, escala de pixels, pivô, transparência, animação e exportador com o runtime real. Preserve pivôs e grupos estáveis para sprites ou vetores animados. Se houver rasterização, compare a escala e filtro de amostragem. Engines podem limitar CSS, masks, filtros e referências; mantenha variante simplificada se necessário.

## Avaliação contextual

Coloque o asset em uma cena e UI aproximadas, confira leitura em movimento ou gameplay e compare membros da coleção. Separadamente avalie categoria, função, originalidade, coerência, clareza de raridade e custo técnico no runtime.

## Referências

Use [Kenney Input Prompts](https://kenney.nl/assets/input-prompts) para estudar variantes de plataforma e coerência de coleção; a página declara CC0 e a documentação da coleção informa arquivos SVG e PNG. [Game-icons.net](https://game-icons.net/about.html) pode ajudar a pesquisar assuntos de jogo e emblemas; a licença do site é CC BY 3.0, portanto reutilizações requerem atribuição. Os arquivos não estão incluídos nesta skill.
