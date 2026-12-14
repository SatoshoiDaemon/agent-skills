# Cor, variantes e estados

A cor ajuda a criar hierarquia, pertencimento, emoção e reconhecimento; sua interpretação varia e sua reprodução depende do fundo, tema, iluminação e dispositivo.

## Estados funcionais

Defina cada estado no componente hospedeiro: padrão, hover, foco, selecionado, pressionado, indisponível, carregando, sucesso, atenção ou erro. Decida o que muda no glyph, no fundo, no badge, na posição ou na animação. Não faça o usuário inferir um estado apenas por matiz; use forma, preenchimento, contorno, rótulo, padrão ou mudança de contêiner.

Verifique foreground, fundo adjacente, transparência, gradientes e tema claro/escuro. WCAG 2.2 SC 1.4.11 considera contraste de pelo menos 3:1 para informação visual necessária a identificar controles/estados e objetos gráficos relevantes; o critério tem escopo e exceções, não se aplica indiscriminadamente a decoração. Examine a informação gráfica essencial, não só o retângulo que contém o ícone.

## Variantes outline, fill, duotone e cor intrínseca

Use variantes para expressar hierarquia, foco, seleção ou personalidade quando os mesmos símbolos ainda forem reconhecidos. Verifique a densidade visual comparando contornos e preenchimentos no contexto. Em duotone e multicolor, delimite papel e contraste por camada; cores sem semântica consistente podem virar ruído.

`currentColor` torna o SVG monocromático adaptável ao estilo do componente, mas não garante contraste nem resolve estados. Paletas intrínsecas são adequadas a pictogramas e emojis; documente comportamento de tema e alternativa monocromática quando aplicável.
