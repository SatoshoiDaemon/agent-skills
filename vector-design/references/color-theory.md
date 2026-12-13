# Cor e percepção

Cor funciona em relação às cores próximas, à luz da tela, ao material e ao contexto cultural. Defina sua função antes de selecionar valores: identificar, separar planos, indicar estado, dar profundidade, criar atmosfera ou apoiar uma hierarquia.

## Espaços de cor

- **sRGB** é uma referência prática de saída comum para telas e para valores hexadecimais. Ele não descreve toda cor visível nem toda saída impressa.
- **OKLab e OKLCH** organizam relações perceptuais em clareza, croma e matiz; podem ajudar a construir escalas e comparar cores. Ao exportar, confira o gamut do destino e converta deliberadamente para sRGB quando compatibilidade ampla for importante.
- **HSL/HSV** são convenientes para controles, mas diferenças iguais de valor ou saturação não correspondem a diferenças perceptuais iguais. Não use a numeração como promessa de uniformidade visual.

O W3C CSS Color 4 define sintaxes e conversões, mas suporte de CSS/SVG depende do renderer. Escreva a intenção de cor em tokens legíveis e confira no renderer alvo; veja `SOURCES.md`.

## Construção de paleta

1. Defina cor de base, superfícies, acentos e estados pelo papel de cada um.
2. Compare matiz, luminosidade/claridade, croma/saturação e temperatura em conjunto.
3. Veja cada par sobre fundos claros, escuros ou coloridos que ocorrerão de verdade.
4. Verifique em escala de cinza se níveis ou categorias precisam continuar distinguíveis sem matiz.
5. Registre valores de origem e variantes exportadas, inclusive uma versão monocromática se a produção exigir.

Paleta pequena é fácil de manter, mas não é universalmente superior. Uma textura, ilustração narrativa ou família de recompensas pode exigir muitas cores deliberadas. Gradientes podem sustentar volume ou atmosfera quando a superfície e o renderer são conhecidos; mantenha uma variante simples quando outra mídia, impressão ou escala exigir.

## Contraste contextual

Contraste de luminância sustenta texto, controles e partes de uma imagem necessárias à compreensão. Saturação e matiz podem criar distinção visual, mas não garantem contraste de luminância. Se uma cor codificar um estado, acrescente forma, texto, padrão ou posição quando a cor sozinha não for suficiente.

Para web, diferencie o contraste de texto, controles e objetos gráficos informativos do contraste de ornamentos. Logos de marca recebem a exceção de contraste definida em WCAG 1.4.3; isso não se transfere automaticamente para texto comum ou controles próximos. Leia `accessibility.md` antes de avaliar uma interface.

## Gradientes e profundidade

Gradientes interpolam cores ao longo de um espaço e podem mudar entre implementações. Declare unidade e coordenadas de gradiente conscientemente; escolha `objectBoundingBox` quando a transição deve acompanhar a forma e `userSpaceOnUse` quando deve permanecer alinhada à composição. Confira pontos de parada, contraste interno e artefatos de banding. Se a forma precisa funcionar sem efeito, preserve uma alternativa plana.
