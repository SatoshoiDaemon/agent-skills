# Exemplos executáveis

- `timeline.motion.json`: timeline agnóstica de engine, com frame rate racional, tracks, eventos e 96 frames.
- `foley-cues.json`: cues declarativos para sintetizador determinístico. Resultado é material procedural, não gravação.
- `export-spec.example.json`: contrato de conformidade para `media validate`.
- `render-demo.py`: gera uma animação curta a partir de SVG frame-indexed, uma easing do catálogo, path draw-on e efeito sonoro com seed fixa.
- `renders/motion-graphics-demo.mp4`: render demonstrativo local de 4 segundos, sem imagens/fontes externas.
- `renders/motion-graphics-demo-contact.png` e JSON sidecar: folha de contato e metadata do resultado.

Recrie o render com `python3 examples/render-demo.py`. Requer `rsvg-convert`, FFmpeg, FFprobe e encoder H.264 no build local; não requer GPU, Node, serviço externo ou imagem gerada. O resultado deve ser comparado/inspecionado no player de destino.
