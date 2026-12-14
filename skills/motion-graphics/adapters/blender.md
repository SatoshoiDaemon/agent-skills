# Blender

**Status: referência técnica; nenhum arquivo `.blend`, addon ou adapter script é fornecido.** Manual oficial: [Rendering introduction](https://docs.blender.org/manual/en/5.3/render/introduction.html).

Blender é DCC para modelagem, rigging, câmera, luz, compositor e render. Use timeline scene FPS/frame range e output format explícitos; renderização por imagem sequence facilita reinício parcial, inspeção e checksum. Python API e Cycles/Eevee evoluem; confirme versão e engine disponíveis antes de script.

Mapeie câmera/props/occlusion para objetos/collections, timing para keyframes/F-curves/actions/NLA, seeds para parâmetros estáveis e assets para pack/manifest. Uma simulação com cache ou bake necessita estado/cache versionado; não assume cold seek puro. Volumes, particles, geometry nodes, render device, denoise, color management e alpha podem mudar render ou custo.

Reprodução: fixe versão, scene FPS, color view/look, engine, seed, samples, device, fonts/textures e paths. Teste frames aleatórios, saída de alpha e stitching do image sequence. Não imponha Blender como requisito para 2D/graphic work.
