# Acessibilidade e integração

A necessidade de descrição depende do papel do ícone. Decida se ele é decorativo, redundante com texto visível, informativo ou o conteúdo de um controle.

## Nomes e comportamento

- Ícone decorativo ao lado do texto equivalente deve ser ignorado pela tecnologia assistiva.
- Botão que mostra só um glyph precisa de nome acessível que descreva a ação, por exemplo “Fechar” em vez de “X”. O nome pertence ao controle; um `title` dentro do SVG não corrige automaticamente o controle.
- Um gráfico informativo precisa de descrição proporcional à informação que transmite. Use texto próximo quando o conteúdo for complexo ou importante.
- Confirme ordem de foco, foco visível e área interativa. A área de toque/clique é responsabilidade do componente e costuma ser maior que o desenho do ícone.

## Contraste, cor e temas

Quando a cor ou o contorno é essencial para reconhecer um estado ou entender o gráfico, examine contraste contra as cores realmente adjacentes. Use padrões, formas, posição ou rótulos junto à cor quando essa for a distinção funcional. Reavalie em tema claro/escuro, estados inativos, alto contraste e fundos coloridos conforme o produto suportar.

## Idioma, cultura e leitura direcional

Rótulos acessíveis devem nomear a função no idioma da interface. Verifique espelhamento para idiomas RTL e gestos ou pictogramas sensíveis a cultura. Não espelhe automaticamente símbolo cuja orientação represente uma ação fixa ou objeto assimétrico.

Para web, consulte o [WAI ARIA Authoring Practices: accessible names](https://www.w3.org/WAI/ARIA/apg/practices/names-and-descriptions/) e o critério [WCAG 2.2 Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html). Verifique requisitos do produto/plataforma e implementação final.
