# Minimalist motion

Perfil que usa poucos elementos e mudanças precisas para orientar atenção, expressar uma ideia ou fazer uma interface parecer responsiva. Minimalismo é uma escolha de densidade e intenção, não uma regra para remover nuance ou expressão.

## Gramática visual

Use espaço negativo, formas simples, alinhamento, contraste e repetição. Defina uma pequena família de regras de duração, easing, deslocamento e escala. Cada transformação precisa carregar uma intenção; pausas e ausência de movimento fazem parte do sistema.

## Características temporais

Prefira cadência clara, transições com começo e fim perceptíveis e amplitudes pequenas quando contexto pedir contenção. Não minimize todas as durações: um estado simples ainda precisa ser percebido, e uma ação crítica não deve sumir rapidamente.

## Técnicas recomendadas

Fade, transformação de posição/escala, máscara, morph simples, animação de traço e reveal tipográfico; tokens reutilizáveis; curvas de baixa oscilação; uma assinatura por ação; desenho estático alternativo.

## Composição

Priorize um foco por beat, margens abertas e relação figura/fundo. Verifique se o espaço negativo funciona em crop e em diferentes proporções. Um único elemento pode exigir área ou contraste maior quando não houver redundância visual.

## Usos adequados

Interfaces, marcas contemporâneas, apresentações, visualização de produto, sistemas de identidade e peças que precisam de clareza e contenção.

## Antipadrões

- Tratar baixa amplitude como automaticamente acessível ou legível.
- Remover rótulos, estados ou redundância que ajudem compreensão.
- Tornar movimento tão sutil que deixe de comunicar, sem alternativa de feedback.
- Aplicar a mesma solução simples a toda intenção emocional.

## Pontos de referência

- [Material Design — Motion](https://m3.material.io/styles/motion/overview), padrões e princípios para animação em interfaces.
- [Apple Human Interface Guidelines — Motion](https://developer.apple.com/design/human-interface-guidelines/motion), recomendações para plataformas Apple.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) para requisitos de acessibilidade web relacionados a movimento e leitura.

## Critérios de QA do perfil

Verifique a intenção de cada movimento e se ela permanece percebida em velocidade real; avalie contraste, foco, hierarquia e estados em ausência de animação; compare tela pequena e grande; confirme que tempos de resposta não parecem lentos por contenção estética; inspecione unidade sem transformar poucos tokens em rigidez.

## Considerações de acessibilidade

Não suponha que movimento sutil dispensa preferência reduzida. Mantenha alternativa estática, contraste, labels e feedback; evite fade que remove contexto ou estado. Respeite foco, tamanho de texto e opção de pausa em animação contínua.
