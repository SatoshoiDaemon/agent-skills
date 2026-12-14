# motion-graphics

Skill independente para planejar, produzir, adaptar, renderizar, analisar e auditar motion graphics e peças audiovisuais em diferentes estilos e meios. O conhecimento central não exige um engine; referências de integração e scripts opcionais não são dependências universais.

## Arquitetura

- `SKILL.md`: ponto de entrada e roteador progressivo.
- `profiles/`: 15 gramáticas estéticas e funcionais completas.
- `references/`: fundamentos, física, narrativa, composição, tipografia, câmera, áudio, pós, render, QA e fontes.
- `workflows/`: oito caminhos operacionais explícitos.
- `catalog/`: 107 entradas declarativas, divididas por categoria e pesquisáveis offline.
- `scripts/`: CLI local, matemática temporal, catálogo, mídia, assets, áudio e adapters opcionais.
- `schemas/`, `examples/`, `tests/`, `evals/`: contratos, casos reais de uso, fixtures e avaliação de comportamento.
- `adapters/`: matriz de integração com status exato, versão e limites.
- `NOTICE.md`, `SOURCES.md`, `LICENSE`: proveniência e termos.

## Começar

Requisito base: Python 3.10+ e biblioteca padrão. FFmpeg/FFprobe habilitam leitura/análise e render; Pillow habilita contact sheets/imagens; OpenCV+NumPy habilitam optical flow e inpainting; rembg+ONNX e pesos selecionados habilitam segmentação/rotoscopia. Não há download de modelos no setup padrão.

```sh
python3 scripts/mg.py capabilities
python3 scripts/mg.py catalog search --category easing --query "overshoot"
python3 scripts/mg.py catalog validate
python3 scripts/mg.py timing easing sample WHIP_BELL_INOUT --format csv
python3 scripts/mg.py timing timeline validate examples/timeline.motion.json
python3 scripts/mg.py media analyze input.mp4 --out /tmp/report.json
python3 scripts/mg.py media contact-sheet input.mp4 /tmp/frames.png --interval 0.5
python3 scripts/mg.py imaging texture newsprint /tmp/newsprint.png --seed 42
python3 scripts/mg.py audio synthesize examples/foley-cues.json /tmp/foley.wav
python3 -m unittest discover -s tests -v
```

Usos por CLI são detalhados em [`scripts/README.md`](scripts/README.md). Para workflow, perfil e ferramenta, leia somente os documentos necessários.

## Catálogos e assets

O catálogo tem seis curvas upstream, 18 transições, 7 entradas, 4 saídas, 9 movimentos de câmera, 9 efeitos, 9 sons, 9 metáforas, 15 presets de perfil, 8 coreografias, 12 receitas e 1 padrão de composição. A forma de entrada está validada contra `schemas/catalog-entry-v1.schema.json` e a ferramenta aplica validações locais de ID/relações.

Inclui texturas procedurais determinísticas e exemplos declarativos; não há fototeca, vídeos, música, fontes ou pesos de modelos redistribuídos. `archive_fetcher.py` consulta direitos por item e verifica tamanho/hash; ele não trata hospedagem como domínio público. Acervos externos entram somente após revisão de licença individual.

## Verificação e resultados

A suíte local inclui testes de curva, timebase/timeline, catálogo/schema, áudio WAV, texturas/PNG e — se FFmpeg estiver instalado — fixtures sintéticas para black/freeze/cuts, cadência, metadata e export. Fixtures de agentes em `evals/fixtures.json` são cenários de avaliação, não um estudo humano/modelo executado. Resultados atuais devem ser registrados no changelog/relatório de implementação, não inferidos da existência de testes.

Os resultados executados neste ambiente, dependências detectadas e limites de avaliação estão em [`IMPLEMENTATION-REPORT.md`](IMPLEMENTATION-REPORT.md).

Automação detecta candidatos; inspeção humana avalia composição, leitura, intenção, ritmo e acabamento. Cada gate pode anexar frame/timestamp, severidade e causa provável. Ver [`references/quality-assurance/three-gates.md`](references/quality-assurance/three-gates.md).

## Proveniência

Conhecimento técnico relevante do projeto documental upstream está preservado e ampliado, mas suas regras estéticas são limitadas ao perfil Documentary Collage. Veja [`NOTICE.md`](NOTICE.md), [`SOURCES.md`](SOURCES.md) e [status de adaptadores](adapters/README.md).
