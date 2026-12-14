# UI motion e microinterações

Perfil para transições de estado, feedback e orientação em interfaces. O movimento deve revelar causalidade e preservar a sensação de controle, sem atrasar tarefas ou competir com o conteúdo.

## Gramática visual

Associe transformação visual a uma ação ou mudança de estado verificável. Continuidade espacial pode mostrar origem e destino; mudança de opacidade/escala pode indicar aparição; forma e som podem reforçar feedback. Defina tokens por papel (entrada, feedback, navegação, erro) e respeite o sistema já existente.

## Características temporais

Priorize latência percebida e interrupção. A duração se ajusta à distância, importância e repetição; eventos frequentes precisam de resposta breve. A animação deve tolerar reversão, repetição, navegação rápida e conclusão fora de ordem. Não bloqueie a interação para concluir um ornamento.

## Técnicas recomendadas

CSS Transitions/Animations, Web Animations API ou animação nativa da plataforma; layout/transform com propriedades eficientes quando viável; motion tokens; spring/curvas com settle controlado; estados reduced-motion; animação de entrada/saída com continuidade; feedback sem movimento quando redundância for útil.

## Composição

Preserve foco, ordem de leitura, hit targets e relação entre controle e resultado. O elemento deve partir de uma origem compreensível sem percorrer caminho que desoriente. Não use movimento para reorganizar layout de modo que cause saltos ou desloque o alvo de interação.

## Usos adequados

Feedback de botão, validação, navegação, expansão, carregamento, mudanças de contexto, estado de seleção e onboarding. Uma transição estática pode ser melhor se a atualização precisa ser imediata ou frequente.

## Antipadrões

- Animação decorativa que bloqueia feedback ou reduz capacidade de desfazer.
- Ciclos infinitos de atenção sem necessidade de estado ativo.
- Animação de layout que causa reflow ou muda hit target durante interação.
- Exigir movimento como única maneira de descobrir status ou hierarquia.

## Pontos de referência

- W3C WCAG 2.2 — [2.3.3 Animation from Interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) e [2.2.2 Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html).
- MDN — [`prefers-reduced-motion`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) e [Web Animations API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Animations_API).
- [Apple Human Interface Guidelines — Motion](https://developer.apple.com/design/human-interface-guidelines/motion).

## Critérios de QA do perfil

Teste ação repetida, cancelamento, reversão, interrupção, estado carregando/erro e navegação rápida; valide com mouse, teclado, toque e tecnologia assistiva; verifique que o resultado aparece dentro do orçamento de resposta; teste `prefers-reduced-motion`, zoom e diferentes densidades de tela; meça custo de layout e frames perdidos em dispositivo alvo.

## Considerações de acessibilidade

Forneça alternativa de movimento reduzido e mantenha a mesma informação/estado. Evite flash (incluindo vermelho rápido), parallax e movimento contínuo sem controle. Não mova foco de teclado inesperadamente; anuncie mudanças de estado por semântica acessível, não só visual.
