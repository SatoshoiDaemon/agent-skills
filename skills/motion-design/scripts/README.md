# Scripts e interface da CLI

`motionkit.py` usa Python 3.10+ e biblioteca padrão. Chame de qualquer diretório com caminho absoluto ou a partir da raiz da skill:

```sh
python3 scripts/motionkit.py validate examples/brand-reveal.motion.json
python3 scripts/motionkit.py keyframes examples/brand-reveal.motion.json
python3 scripts/motionkit.py loop-check examples/brand-reveal.motion.json
python3 scripts/motionkit.py easing cubic-bezier --controls 0.2 0.7 0.2 1 --samples 41
python3 scripts/motionkit.py spring --stiffness 170 --damping 22 --fps 60 --duration 1.2
python3 scripts/motionkit.py tokens --family interface --format css
python3 scripts/motionkit.py storyboard examples/brand-reveal.motion.json /tmp/brand.svg --panels 5
python3 scripts/motionkit.py video-audit media.mp4 --sample-fps 4
python3 scripts/motionkit.py extract-frames media.mp4 /tmp/frames --interval 0.5
python3 scripts/motionkit.py contact-sheet media.mp4 /tmp/sheet.jpg
python3 scripts/motionkit.py transcode input.mp4 output.mp4 --codec libx264 --crf 20 --scale 1280:720 --audio aac
python3 scripts/search_library.py --category transitions --technique shared
```

JSON estruturado é enviado a stdout. `--out report.json` pode vir antes do subcomando para gravar o mesmo relatório em arquivo. Códigos de saída: `0` executado; `1` relatório com erro de validação; `2` uso/entrada/dependência/execução externa inválida. Falhas são retornadas em JSON em stderr.

FFmpeg e FFprobe são opcionais e verificados no PATH. Contact sheet usa Pillow quando disponível e o filtro FFmpeg `tile` como fallback; compare-frames usa diff RGB do Pillow ou PSNR do FFmpeg. `tools` enumera algumas ferramentas instaladas, mas não inspeciona capabilities ou licenças. Os comandos nunca executam um shell. `transcode` não sobrescreve arquivos; `storyboard` requer `--force` para substituir o SVG; `extract-frames` exige uma pasta sem `frame-*.png` existentes. Para codecs H.264/H.265/VP9 comuns, o transcode produz yuv420p e exige dimensões pares. Revise mídia não confiável e não use SVG-audit como sanitizador.
