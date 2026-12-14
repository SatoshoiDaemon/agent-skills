# CLI e scripts

Execute a partir da pasta `motion-graphics`. Requisito essencial: Python 3.10+ sem pacotes externos.

```sh
python3 scripts/mg.py capabilities
python3 scripts/mg.py catalog search --query paper --category transition --limit 20
python3 scripts/mg.py catalog search --category style-preset --html /tmp/presets.html
python3 scripts/mg.py catalog validate
python3 scripts/mg.py timing easing sample WHIP_BELL_INOUT --samples 201 --format svg --out /tmp/whip.svg
python3 scripts/mg.py timing timeline validate examples/timeline.motion.json
python3 scripts/mg.py timing convert --fps 24000/1001 --frame 240
python3 scripts/mg.py media probe input.mp4 --count-frames
python3 scripts/mg.py media analyze input.mp4 --scene-threshold .35 --out /tmp/media.json
python3 scripts/mg.py media analyze input.mp4 --optical-flow --flow-sample-fps 6 --flow-max-frames 180
python3 scripts/mg.py media frame input.mp4 2.4 /tmp/frame.png
python3 scripts/mg.py media contact-sheet input.mp4 /tmp/sheet.png --interval .5
python3 scripts/mg.py media compare original.mp4 render.mp4 --time 1.2 --time 4.5
python3 scripts/mg.py media validate render.mp4 --expect examples/export-spec.example.json
python3 scripts/mg.py media proxy input.mov /tmp/proxy.mp4 --width 960
python3 scripts/mg.py audio synthesize examples/foley-cues.json /tmp/foley.wav
python3 scripts/mg.py audio analyze render.mp4 --out /tmp/audio.json
python3 scripts/mg.py audio normalize voice.wav /tmp/voice-master.wav --target-lufs -16 --true-peak-dbtp -1
python3 scripts/mg.py imaging texture paper /tmp/paper.png --width 1024 --height 1024 --seed 42
python3 scripts/mg.py imaging gate1-sheet /tmp/assets.png assets/*.png
python3 scripts/mg.py imaging cutout portrait.jpg /tmp/cutout.png --model u2net --mask /tmp/mask.png
python3 scripts/mg.py archive search 'public domain film' --rows 10
python3 scripts/mg.py archive inspect identifier
python3 scripts/mg.py style-grade input.mp4 /tmp/look.mp4 --look parchment-scrapbook
python3 scripts/mg.py audit create /tmp/audit.json --brief 'Title animation, 16:9, 24 fps' --render /tmp/look.mp4
python3 scripts/mg.py audit gate /tmp/audit.json final in-progress --evidence /tmp/contact.png
python3 scripts/mg.py audit finding /tmp/audit.json --gate final --severity minor --kind visual-judgment --evidence 'Text touches crop at frame 20' --cause 'safe area too narrow' --recommendation 'Move title inward and compare both ratios' --frame 20 --asset /tmp/look.mp4
python3 scripts/mg.py audit validate /tmp/audit.json
```

`mg.py` oferece os mesmos grupos sob uma única CLI. Códigos de saída: `0` sucesso, `1` validação/conformidade reprovada ou achados, `2` uso inválido, dependência ou entrada indisponível. JSON estruturado vai para stdout ou `--out`; imagens, WAV e vídeo vão para os paths de saída.

## Ferramentas

| Arquivo | Função | Dependências |
| --- | --- | --- |
| `mg.py` | dispatcher e descoberta de capacidade | Python stdlib |
| `timing.py` | curves, sample de posição/velocidade/aceleração, timeline frame-indexed | stdlib |
| `catalog.py` | validar IDs/metadata, buscar, filtrar, exportar cards HTML | stdlib |
| `media_tool.py` | probe, sample frames, contact sheet, cenas/black/freeze/hash/proxy de cadência/paleta, optical flow opcional, comparação, proxy e validação de spec | FFmpeg/FFprobe; optical flow também requer OpenCV+NumPy opcionais |
| `audio_tool.py` | cue sheet → WAV determinístico, envelope, sample peak, silêncio, ebur128, normalização two-pass | stdlib para síntese; FFmpeg para análise/normalização |
| `imaging_tool.py` | PNG procedural determinístico, Polaroid/surface/contato, segmentação, inpainting, roto sequence | stdlib para textures; Pillow opcional; NumPy/OpenCV/rembg/ONNX/model opcional |
| `archive_fetcher.py` | busca, item metadata, download explícito, hash/tamanho | stdlib + rede explícita |
| `style_grade.py` | look/documentary-crt e parchment-scrapbook, cadence e grade | FFmpeg |
| `audit_report.py` | relatório de três gates, finding, evidências e status | stdlib; análise Gate 3 chama FFmpeg |
| wrappers `audit_motion.py`, `roto_studio.py`, `tactile_studio.py`, `synth_foley.py` | nomes familiares para funções reimplementadas | dependências de cada comando |
| `setup_env.sh`, `setup_env.ps1` | descoberta local e instalação explicitamente opcional | Bash ou PowerShell |

## Limites de interface

- `media analyze` percorre o vídeo várias vezes para análise; use apenas em mídia local autorizada, e `--skip-cadence` para evitar hash de todos os frames. `--optical-flow` é amostrado em CFR nominal; seus vetores não identificam câmera, sujeito ou técnica de produção. Scene threshold, freezedetect e blackdetect geram candidatos, não defeitos conclusivos.
- Paleta/luma usa frames downscaled amostrados. Comparação sincronizada reporta MAE e estimativa normalizada, não SSIM nem equivalência perceptual.
- `audio synthesize` limita 300 s, 10.000 eventos e sample peak. True peak/LUFS usam filtros FFmpeg; target precisa vir da spec de destino.
- `imaging cutout` pode baixar modelo apenas com `--allow-model-download`. Roto é inferência framewise sem estabilização temporal, sem audio, e exporta ProRes 4444 se o build suportar.
- `archive download` só baixa arquivos listados no item, valida hash/tamanho quando metadata oferece; direitos continuam não verificados.
- `style-grade` reencoda H.264 e pode alterar duração/fps; só use no perfil documental quando a cadence for intencional. Valide master após o render.

## Instalação opcional

```sh
bash scripts/setup_env.sh --check
bash scripts/setup_env.sh --create-venv
bash scripts/setup_env.sh --install pillow
bash scripts/setup_env.sh --install segmentation
```

No Windows use `pwsh -File scripts/setup_env.ps1 -Check` e caminhos da virtualenv indicados. A opção `segmentation` instala dependências CPU a pedido; modelos têm download separado e termos próprios. Nenhuma GPU, Blender, Node/Browser, FFmpeg ou modelo é instalado por setup.
