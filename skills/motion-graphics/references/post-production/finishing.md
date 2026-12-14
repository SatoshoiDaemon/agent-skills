# Pós-produção, cor, texturas e transparência

## Pipeline de imagem

Distinga gerenciamento de cor de estilização. Registre primárias, transferência, faixa (full/limited), espaço de trabalho, transformação de visualização, bit depth e intent. Mantenha intermediários em espaço apropriado quando compor; grave tags de saída e confira como players interpretam. Mistura e blur podem precisar de luz linear. Tone mapping modifica roll-off de highlight e não equivale a simples contraste.

Correção equilibra exposição, neutralidade e continuidade; grading organiza paleta, contraste e atmosfera. Faça ambos de forma rastreável e confira tons de pele, clipping, preto, highlight e contraste de texto. Não use aparência de arquivo ou scanline como prova de autenticidade.

## Acabamento visual

- **Grão:** tamanho e intensidade dependem de resolução; fixe seed para reprodutibilidade.
- **Halation/bloom:** preserve highlight, controle threshold/radius e observe bleeding em texto.
- **Aberração cromática:** efeito de lente motivado, em geral local; excesso reduz clareza.
- **Scanline/retícula:** frequência deve sobreviver a escala, downsampling, moiré e codec.
- **Posterização temporal:** registre taxa-alvo, fase, frames segurados e compatibilidade com áudio.
- **Motion blur:** derive de movimento/exposure; blur espacial estático não substitui integração temporal.

Efeitos podem ser empilhados, mas audite em resolução e codec finais. Um scanline fino que funciona num still pode virar padrão moiré após compressão e downscale.

## Alpha e composição

RGBA pode ser premultiplicado ou straight. Declare o modo no intercâmbio; halos aparecem quando RGB transparente contém cor inadequada ou quando alpha é interpretado de forma errada. Confirme retângulo de recorte, bit depth, codec e player. ProRes 4444, PNG sequence, WebM alpha e formatos gráficos não compartilham o mesmo suporte de encoder/player.

Uma borda matte deve ser vista sobre checkerboard claro/escuro, textura e o background real. Analise spill, contaminação, buracos, cabelo/transparência, estabilidade quadro a quadro e comportamento em motion blur. Um contato visual automático não certifica uma boa rotoscopia.

## Codecs e entrega

Container não é codec. H.264 em MP4 é ampla entrega com compressão com perdas; ProRes pode manter qualidade intermediária e/ou alpha conforme profile; image sequences preservam acesso por frame e custo de armazenamento. GOP e keyframes impactam seeking, tamanho e divisão paralela; timestamps/timebase e audio priming afetam junção. Use especificação do destino, profile, level, pixel format, color tags, bitrate/CRF, áudio, canais, loudness e legendas.

Verifique o arquivo final com ffprobe, decodifique amostras, confira duração/FPS/cadence/audio/alpha e reproduza em player real. Metadata corretos não substituem revisão de imagem e som.
