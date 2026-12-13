# Engenharia SVG

Esta referência cobre SVG como formato vetorial e documento XML. Confirme suporte no ambiente de entrega: navegadores, editores, engines de jogo, plotters e pipelines de impressão podem implementar subconjuntos diferentes. Use a especificação W3C e MDN como base; veja `SOURCES.md`.

## Estrutura, coordenadas e escala

Um documento SVG tem namespace SVG, elementos, atributos e uma área de coordenadas. `viewBox="min-x min-y width height"` liga essa área lógica ao viewport externo. A dimensão CSS ou de exportação não precisa usar as mesmas unidades da viewBox. `preserveAspectRatio` decide como acomodar proporções diferentes; `meet`, `slice` e `none` levam a resultados distintos de espaço vazio, crop ou distorção.

Use um viewBox explícito, positivo e coerente com as variantes da família. Considere stroke, filtros, clip paths e transforms ao prever o conteúdo visível perto das bordas. Valores numéricos devem ter precisão suficiente e unidade explícita onde o padrão permite unidades. Não remova `viewBox` apenas para reduzir o arquivo.

## Paths, preenchimento e traços

Os comandos mais comuns são `M` (mover), `L/H/V` (linhas), `C/S` (Bézier cúbica), `Q/T` (quadrática), `A` (arco elíptico) e `Z` (fechar). Coordenadas absolutas facilitam inspeção durante construção; relativas podem reduzir dados em saída automatizada. Subpaths, direções e `fill-rule` definem furos e sobreposições.

Em strokes, verifique `stroke-width`, `stroke-linecap`, `stroke-linejoin`, `stroke-miterlimit` e `vector-effect`. Um miter muito agudo pode formar pontas longas. `vector-effect="non-scaling-stroke"` mantém o traço em unidades de viewport e muda a relação com a escala; use quando isso é intenção, não por padrão. Expandir stroke para contorno pode ser útil para corte e interoperabilidade, mas elimina editabilidade de linha.

## Reutilização, CSS e efeitos

- `defs`, `symbol` e `use` permitem reutilização; garanta IDs únicos, referências internas resolvíveis e ferramentas alvo compatíveis. Duplicar um path às vezes é mais interoperável que indireção.
- Herança de propriedades torna grupos concisos, mas pode dificultar a leitura isolada de um elemento. Nomeie grupos pela função visual, não por comentários de editor.
- Atributos de apresentação, CSS interno e custom properties podem definir estilo. Escolha a menor camada necessária ao consumidor e verifique o caso externo/in-line. Não assuma que CSS da página atravessa todo limite de embedding.
- `clipPath` recorta geometrias; máscaras podem usar luminância e alfa. Ambos podem ampliar custo ou variar em ferramentas antigas. Use-os quando o efeito justificar e confira conversões/exports.
- Gradientes precisam de coordenadas e unidades intencionais; padrões podem depender de origem e escala. Confira reuso e costuras.
- Filtros podem criar regiões de processamento grandes, sobreposições e custo de rasterização. Blurs, sombras e `feImage` devem ser testados em tamanho e renderer finais. Uma aparência “vetorial” não implica desempenho vetorial simples.

## Semântica e interoperabilidade

Para SVG independente com significado, escreva nome e descrição apropriados e uma relação acessível consistente. Em SVG inline, o host pode controlar nome, foco e estados; como arquivo `<img>`, o host fornece o texto alternativo. Um SVG decorativo pode ser ocultado da árvore acessível no host. Leia `accessibility.md`.

Converta tipografia em paths quando a aparência exata for essencial e as permissões da fonte forem verificadas. Para rótulos vivos e localizáveis em uma interface, texto semântico no host pode ser melhor. Não incorpore raster sem dizer que a entrega é híbrida.

## Otimização e exportação

Guarde uma fonte editável e otimize uma cópia. Um otimizador pode remover metadata útil, IDs de animação, atributos herdados, precisão, `title` ou estruturas que o consumidor usa. Compare renderizações antes/depois no tamanho real, valide XML novamente e não trate bytes menores como qualidade superior. SVGO é uma opção externa, não dependência desta skill.

Documente renderer e opções de exportação quando interoperabilidade for crítica. Para produção física, confirme perfil/cor, strokes, máscaras, fontes, dimensões e requisitos específicos do fornecedor. Não prometa fidelidade universal.
