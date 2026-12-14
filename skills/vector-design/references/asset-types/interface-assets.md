# Elementos gráficos de interface

## Objetivo

Dar suporte visual a uma tarefa, estado, navegação ou conteúdo de interface. Esta referência não é uma especificação de design system nem substitui uma skill especializada de iconografia.

## Princípios e método

Defina se o asset é informativo, funcional, decorativo ou parte do branding. Identifique tamanho CSS, densidade de pixels, stroke desejado, tema, contrastes, estados e se o rótulo textual já comunica a mesma coisa. Verifique componentes vizinhos para alinhamento, peso e espaçamento.

## Convenções e critérios próprios

Função e estado devem ser identificáveis sem depender só da cor. Um estado hover, disabled ou selecionado pode precisar de variações de forma e de semântica oferecidas pelo host. O bounding box do SVG e a área de toque/seleção são conceitos diferentes; a aplicação deve fornecer hit-area adequada.

## Exemplo comentado

Para uma fila de transferência, “aguardando”, “concluída” e “falhou” podem compartilhar o mesmo envelope e variar uma sobreposição simples (relógio, check, alerta). O envelope mantém a categoria; a sobreposição e o rótulo distinguem o estado. Não dependa apenas de verde, cinza e vermelho.

## Erros recorrentes

- Exportar desenho menor e diferente do alinhamento de baseline usado pela interface.
- Inserir rótulos rasterizados ou texto dentro do SVG que a interface precisa localizar.
- Assumir que `title` interno substitui nome acessível do controle.
- Usar detalhes finos que tremem em densidades de pixel ou não encaixam no grid do componente.

## SVG e entrega

Para asset de UI, SVG externo, inline SVG, símbolo reutilizável ou componente podem ter comportamentos diferentes. Defina `viewBox`, cor herdada (`currentColor`) e custom properties apenas se o integrador suportar. Passe acessibilidade e foco ao host; mantenha estado de interação fora do arquivo estático quando isso pertencer ao componente. Teste renderer e CSP do produto.

## Avaliação contextual

Veja no layout com texto, estado, densidade e tema real. Confira percepção, contraste aplicável, consistência com os componentes e comportamento em zoom. A conformidade envolve o componente completo e não pode ser declarada somente pelo arquivo SVG.

## Referências

Para finalidade, contraste e semântica, use `wcag-22`, `wcag-contrast-text`, `wcag-contrast-nontext` e `wai-images` no índice da biblioteca. [Kenney Input Prompts](https://kenney.nl/assets/input-prompts) oferece uma coleção CC0 útil para observar famílias de controles por plataforma; não é uma especificação de acessibilidade.
