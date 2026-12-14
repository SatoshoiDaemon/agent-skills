# Workflow: render

## Carregue

`references/rendering/deterministic-rendering.md`, `references/quality-assurance/three-gates.md` e specs/códecs de destino. Use a documentação oficial da engine escolhida quando a API atual for relevante.

## Processo

1. Verifique capacidade, engine, recursos, entrada, codecs, fontes, plugins, fontes de cor, assets e seeds.
2. Confirme duração em frames, FPS/timebase, escala, output pixel format, alpha, áudio/canais/loudness/caption, aspect ratio e target delivery.
3. Faça teste cold seek em frames críticos e de ordem aleatória; compare preview/final e verifique seeking de mídia embutida.
4. Dimensione workers/cache pela memória/VRAM, I/O e decode. Renderize imagem sequence/proxy se falha ou custo exigirem.
5. Renderize master a partir de inputs imutáveis, registre comando/config/versions e preserve logs. Não mude cadence durante grade sem medição.
6. Rode `media validate --expect spec.json`, `media analyze`, áudio analysis e compare frames/previews; decodifique master e inspecione seams.
7. Corrija, valide novamente, confira export/player e gere checksum + manifesto de entrega.

## Saída

Master, proxies/variantes, source/editável, metadata/conformity JSON, relatório de limitações e hash. Decoders e export metadata não confirmam qualidade de imagem/som isoladamente.
