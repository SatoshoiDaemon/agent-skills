# motion-design

Skill independente para direção, engenharia, produção, inspeção e avaliação de movimento. Os fundamentos são agnósticos de ferramentas; os módulos e a matriz tecnológica dão o contexto por meio.

Comece em [SKILL.md](SKILL.md). Use a [CLI local](scripts/README.md), os [laboratórios](labs/README.md), a [biblioteca de referências](assets/library/README.md) e o catálogo de [padrões](assets/patterns/catalog.md)/[antipadrões](assets/antipatterns/catalog.md). A documentação lista limites e fontes; verifique licenças e requisitos de cada ferramenta antes de produção.

```sh
python3 scripts/motionkit.py validate examples/brand-reveal.motion.json
python3 scripts/motionkit.py easing ease-out --samples 21
python3 scripts/motionkit.py spring --stiffness 170 --damping 22 --mass 1 --duration 1.2 --fps 60
python3 -m unittest discover -s tests -v
```

Requisitos base: Python 3.10+ sem dependências externas. Inspeção/extração real de vídeo e transcode requer FFmpeg/ffprobe; comparação de pixels usa Pillow opcional ou FFmpeg PSNR. Contact sheet usa Pillow ou fallback FFmpeg tile. Os laboratórios HTML são locais e não enviam telemetria.
