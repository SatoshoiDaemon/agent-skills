# Padrões e texturas vetoriais

## Objetivo

Criar uma superfície repetível para fundo, identidade, embalagem, tela ou textura, em densidades e escalas definidas.

## Princípios e método

Escolha módulo, tile, grid e regra de repetição. Defina se as bordas precisam se encontrar, se a repetição deve ser aparente e qual proporção de área vazia e preenchida é adequada. Construa um tile que possa ser comparado em mosaico 3×3; depois observe um campo maior para encontrar linhas de costura, agrupamentos e moiré.

## Convenções e critérios próprios

Um grid ortogonal facilita encaixe mas pode parecer mecânico; diagonais, hexágonos, rotação, alternância ou perturbação controlada mudam o ritmo. Repetição regular pode ser a intenção, como em cerâmica. Para textura sutil, preserve contraste suficiente para aparecer na escala prevista sem competir com conteúdo. Teste densidade em tamanhos e backgrounds reais.

## Exemplo comentado

Um padrão para uma embalagem de chá usa três folhas derivadas do mesmo desenho: uma forma cheia, uma vazada e uma linha curta. A rotação e o espaço entre as folhas variam, mas a paleta e a espessura mantêm a família. A escala de embalagem decide se a textura será percebida como papel ou como desenho individual.

## Erros recorrentes

- Costura entre o primeiro e último pixel/unidade do tile.
- Repetição ou contraste tão forte que cria uma grade involuntária.
- Motivos tão próximos que viram massa ao reduzir, ou tão espaçados que perdem o padrão.
- Usar escala relativa ao bounding box quando o padrão deveria manter tamanho fixo, ou o inverso.

## SVG e entrega

`patternUnits="objectBoundingBox"` vincula a unidade à caixa do objeto e `userSpaceOnUse` ao sistema de coordenadas; selecione pelo comportamento requerido. Teste `patternTransform`, origem e tile nas proporções alvo. Para material físico, confirme perfil de cor, repetição, bleed e densidade de tinta. Inclua uma amostra de tile e uma superfície de preview.

## Avaliação contextual

Inspecione tile isolado, mosaico, campo grande e layout com conteúdo. Avalie encaixe, ritmo, escala, moiré e hierarquia. Não avalie padrão decorativo pelos critérios de reconhecimento rápido de um símbolo funcional.

## Referências

[Textures.js](https://github.com/riccardoscalco/textures) é uma referência de geração procedural de padrões SVG sob MIT. Use o projeto para estudar construção e repetição; a licença do código não deve ser presumida como licença de toda saída gerada.
