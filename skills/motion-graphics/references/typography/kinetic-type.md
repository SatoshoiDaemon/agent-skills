# Tipografia cinética e módulos visuais

## Texto é conteúdo e forma

Identifique voz, idioma, pronúncia, acento, pontuação, texto exato, fonte/licença, fallback, tamanho final e método de rasterização. A tipografia deve continuar legível em pausa, blur, motion blur e compressão. Evite rasterizar cedo textos que precisam de escala ou correção; evite depender de uma fonte inexistente em render farm.

## Unidades de animação

- **Linha/frase:** útil para ritmo de argumentos e uma leitura contínua.
- **Palavra:** acentua semântica e voice-over; preserve janela de leitura.
- **Sílabas/fonemas:** apropriado para canto, fala sincronizada ou caricatura, com alinhamento manual revisado.
- **Glifos:** útil para desenho formal, contagem ou mecanismo; pode comprometer leitura e acessibilidade.

Declare se o movimento revela, desloca, escala, rastreia, distorce ou substitui texto. A animação da máscara pode comandar a leitura sem mover glifos. Para tracking manual de uma mão, um único parâmetro de progresso deve controlar o `stroke-dashoffset` e a posição calibrada da ponta da caneta; estime offset do nib no asset em resolução de composição.

## Números e dados

Contador/odômetro exige valor inicial/final, arredondamento, unidade, separador decimal, locale, eixo temporal e precisão. Não animate zeros ou dígitos fora de ordem se isso puder sugerir uma medição falsa. Dados devem seguir transformação justificável; easing pode implicar aceleração de fenômeno onde só existe interpolação gráfica.

## Módulos úteis

Flash card; máquina de escrever; rótulo/annotation em SVG; tipo oculto pelo sujeito; número-odômetro; página ou coluna; faixa cilíndrica; radar; carimbo; marca-texto; texto dentro de moldura; manchete em superfície procedural; callout em trilho; texto revelado por clipping; shape-to-type. Escolha por intenção e perfil, sem tornar módulos recorrentes um template universal.

## Qualidade

Teste kerning/tracking ao longo da animação, clipping em overscan, contraste em cada estado, wrap em formatos alternativos, font loading, hinting em tamanhos pequenos, pictogramas/diacríticos e tela reduzida. Não use blur como substituto de motion blur temporal se a exposição é relevante. Inclua legendas/transcrição quando a informação verbal não estiver disponível em áudio claro; testo animado por si só não garante acesso a leitor de tela.
