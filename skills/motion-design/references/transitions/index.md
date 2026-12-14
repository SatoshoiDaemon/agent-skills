# Transições

## Continuidade espacial

Use uma transição espacial quando a relação de origem/destino ajuda a preservar contexto, hierarquia ou identidade. Shared elements exigem identidade estável e estados geométricos coerentes; escolha um único elemento focal ou um pequeno grupo e evite competir com o conteúdo. Se os estados não têm relação espacial, um dissolve, corte ou troca imediata pode ser mais claro.

## Continuidade temporal

Uma transição pode conectar causas e consequências, esconder uma mudança impossível, modular energia ou marcar um novo capítulo. Match cut, wipe, cut, crossfade, morph, parallax e movimento de câmera possuem linguagens diferentes. Escolha pelo sentido e pela direção de arte, não pela disponibilidade de efeito. Não faça o espectador inferir causalidade que a composição não sustenta.

## Estado, reversão e entrada concorrente

Defina comportamento em estados: entrada, reprodução, pausa, reversão, substituição e cancelamento. Uma interação concorrente pode retargetar a posição atual, reverter, ou finalizar imediatamente; estabeleça uma política por componente. Reversão deve preservar continuidade visual sem atrasar a resposta. Ao cancelar, limpe callbacks e efeitos transitórios para que o estado semântico não diverja do quadro.

Em web, View Transition API pode capturar e interpolar snapshots entre estados DOM ou navegações quando suportada; verifique suporte e fallback. Capturas estáticas durante a transição não recebem interação do usuário. Em outros meios, a relação pode ser produzida em timeline, compositor ou engine sem snapshot de DOM. Leia a matriz tecnológica.

## Critérios de revisão

1. Identifique o estado antigo e o novo em reprodução normal.
2. Observe foco, leitura, scroll, entrada/saída do conteúdo e sobreposição de texto.
3. Teste eventos rápidos repetidos e reversão a meio caminho.
4. Compare com troca imediata e variante reduzida.
5. Confirme fallback e sincronismo com áudio, quando existirem.
