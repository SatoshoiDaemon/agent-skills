# Renderização e exportação

## Escolha de pipeline

Para interação em browser, valide no navegador real e confira layout/paint/composite, fallback, compatibilidade e movimento reduzido. Para vídeo, renderize frame a frame em tempo determinístico ou use pipeline de edição/composição. Para jogos, valide no build e no hardware alvo. A inspeção de um frame exportado não atesta timing, áudio, reprodução ou compressão do artefato completo.

## Formato e handoff

Escolha raster/vídeo para movimento visual complexo e vetor/scene file para geometria editável onde suportado. Lottie e outras formas de JSON animado não são interchange universal: limite efeitos ao subset do renderer, teste runtime nas plataformas alvo e preserve fallback estático. Inclua resolução, fps, espaço de cor, alpha, duração, loop, codec, bitrate/qualidade e gestão de fontes quando aplicável.

## Provas

Renderize frames representativos e contact sheet; inspecione sequência, bordas, alpha, crop, tipografia, motion blur, banding e seam de loop. Veja o arquivo final com decoder/alvo semelhante ao destino. Compare masters com export para identificar artefatos. Som e vídeo devem ser verificados após mux.

`motionkit video-info`, `extract-frames`, `contact-sheet`, `compare-frames` e `video-audit` aceitam mídia local. Os comandos que usam FFmpeg/ffprobe verificam disponibilidade, mas não abrangem todos os codecs/builds nem substituem revisão no software de destino.
