# FFmpeg e FFprobe

**Status: adapter local implementado em `scripts/media_tool.py`, `scripts/style_grade.py` e `scripts/audio_tool.py`; executar testes de integração com a versão local.** Fontes: [FFmpeg Filters](https://ffmpeg.org/ffmpeg-filters.html), [ffprobe](https://ffmpeg.org/ffprobe.html).

Comandos locais incluem probe de streams, frame sampling, contact sheet, scene candidates, black/freezedetect, hash de frames repetidos, paleta/luma amostradas, áudio envelope/loudness, comparação de frames sincronizados, proxies, export spec, efeitos/grade documental, cue synthesis e loudnorm two-pass. Consulte `python3 scripts/mg.py media --help`, `audio --help` e `style-grade --help`.

FFmpeg é disponível por licença/versionamento do build, filtro e codec; não confunda skill license com FFmpeg. Cada opção varia em build, hardware acceleration e versão. Probe lê metadata; filter detecta candidates; medição sobre downscale é amostrada. O CLI informa limites e gera JSON. Verifique logs, decode e output no destino; codec e colorspace podem alterar master.
