# Engenharia de renderização determinística

## Contrato temporal

Modele frame como função de estado: `imagem(f) = render(f, inputs_imutáveis, seed)`. Nenhum frame deve depender de frame anterior, timer de parede, ordem de avaliação, animation CSS em renderer offscreen, estado global mutável ou rede não congelada. Cache deve ser indexado por chave/versionamento; assets/fontes devem estar disponíveis antes de avaliação.

Preview e render final devem invocar a mesma matemática temporal. Use render ainda em timestamps arbitrários e fora de ordem para testar cold seek. Um subcompositor recebe tempo local explicitamente; converta para timebase corretamente em cortes, retimes e nested comps. Escreva em frames e frações racionais quando o destino não é inteiro.

## Frames, seeking e paralelismo

Renderers distribuídos podem pedir quadros fora de ordem, em paralelo ou repetir tentativas. Portanto, composição pura por frame permite paralelizar. Simulações com dependência histórica precisam de estado inicial determinístico e checkpoints/indexação por frame, ou execução sequencial explícita. Carregamento de fontes, vídeo, imagens, shaders e plugins deve ser aguardado antes de capturar um frame.

Cold seeking avalia uma composição diretamente em `f` sem reproduzir `0..f-1`. Teste frames no começo, meio, fim, cortes e depois de eventos. Comparar o frame encontrado por playback com o cold-seek permite encontrar animação com relógio oculto.

## FPS, timestamps e stitching

Defina frame count e duração uma vez: `N frames` a `F fps` tem duração ideal `N/F`; cuidado para não contar o último timestamp como duração. Preserve PTS/timebase entre mídia e filtros; conversões para decimal podem introduzir deriva. Após encodar, compare stream duration, format duration, `avg_frame_rate`, `r_frame_rate`, `nb_frames` e timestamps de áudio. Para concatenação, alinhe keyframes/GOP e AAC priming conforme o encoder.

## Preview, proxies e recursos

Proxy mantém timecode e aspecto com custo de decodificação baixo. Renders de preview e final diferem em scale, antialias, blur, bit-depth, perfil de cor, qualidade de codec ou cache: reporte diferenças e compare timestamps sincronizados. Faça warm-up e prepare fontes/plugins para evitar primeiro-frame diferente. Registre versões e parâmetros.

Dimensione concorrência conforme CPU, GPU e memória; mais workers podem piorar I/O, saturar VRAM, causar OOM e reduzir estabilidade. Estime frames × buffer × camadas × bit depth, mais cache do renderer. Libere handles e temporários; limite frames/out-of-core cache. Mede tempo por frame e throughput real, não só total agregado.

## Contêiner, GOP e validação

GOP aberto/fechado, B-frames, time base, seek interval, codec/profile, pixel format e color metadata mudam seeking, concat e playback. Alpha requer codec e player compatíveis. Use `ffprobe` para caracterizar, `ffmpeg` para decode e validação automatizada, depois inspecione visualmente. A ferramenta `media validate` é metadata check; não certifica perfeição perceptual.

## Reprodutibilidade

Registre commit, inputs e hashes, assets, licenças, font files/versões, engines/plugins, sistema, seeds, FPS/timebase, resolução, codecs, color management, parâmetros e logs. Evite timestamps de parede no render, fontes remotas, caminhos absolutos embutidos e dependência implícita de GPU. Compare frames hash/exato quando esperado; considere tolerâncias para rasterizadores, GPU e codec.
