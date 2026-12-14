# Relatório da implementação

Data da verificação: 14 de dezembro de 2026. A skill foi criada em `skills/motion-graphics/` e o índice do repositório atualizado. Este relatório separa capacidades implementadas, referências sem adapter, testes executados e caminhos ainda limitados por dependências opcionais.

## Arquitetura

- `SKILL.md` funciona como roteador progressivo para oito workflows; carrega somente as referências e o perfil relevantes.
- 15 perfis descrevem gramática, tempo, técnicas, composição, uso, antipadrões, fontes, QA e acessibilidade.
- 18 documentos de referência técnica cobrem animação, percepção temporal, física, direção de arte, composição, tipografia, câmera, áudio, acabamento, renderização, referência, direitos e os três gates de QA.
- Oito papéis especializados (direção de arte, motion, composição, assets, som, render, análise de referência e auditoria visual) definem entradas, saídas e critérios. A execução sequencial é documentada para ambientes sem subagentes.
- `catalog/` separa os dados por categoria; `schemas/` define contratos JSON; `scripts/mg.py` descobre capacidades e agrega as CLIs locais.
- `adapters/status.json` distingue explicitamente implementação executável, implementação opcional não verificada no runtime local e documentação de integração sem adapter.
- `examples/` contém timeline/cue sheets declarativas e uma animação demonstrativa renderizada. Não há banco genérico de imagens: exemplos de textura são procedurais e o acervo de vídeo/fontes/modelos não é redistribuído.

## Conhecimento preservado e expandido

O material de origem foi estudado no commit `c2c32f4f26680fad736008cfea066403c24473c7`. A habilidade preserva os seis IDs de curvas, os 18 tipos do catálogo de transições, sete entradas físicas, 14 módulos visuais/tipográficos, quatro receitas físicas de seam além dos 18 IDs, os seis eixos do Creative Remix Engine, a matriz de metáforas, Speed-Blur Seam Law, Looks A/B e variações de remix, três gates de QA, gotchas de produção e os padrões úteis dos sete scripts de origem.

Esses materiais estão atribuídos e confinados ao perfil Documentary Collage; posterização, scanlines, grain, drift constante, frequência de cortes e restrições de layout não são regras universais. A referência técnica resolve ambiguidades da fonte: a curva CSS `BACK_OVERSHOOT_POP` preservada produz aproximadamente 2,6% de overshoot na avaliação numérica local, embora a documentação upstream cite 8–15%. As variações de duração do Rise Snap são tratadas como estudos alternativos. Claims de 2.951 frames, render “PASS” ou validação visual upstream não são repetidos como evidência porque o commit não contém vídeos, medidas brutas, fixtures ou relatórios correspondentes.

O conhecimento foi ampliado com fundamentos clássicos e modernos, movimento procedural/físico, composição e montagem, perfis de movimento além do estilo documental, animação de interfaces/jogos/dados, áudio e loudness, codecs e alpha, timestamps racionais, render por frame fora de ordem, performance, acessibilidade, reduced motion e análise de referência com distinção entre medida, interpretação e hipótese.

## Inventário de referências e perfis

- **18 documentos de referência locais**, além do índice, com fontes técnicas primárias/oficiais e referências acadêmicas. Incluem Lasseter/SIGGRAPH; especificações W3C de CSS Easing, Web Animations, SVG e WCAG; documentação FFmpeg/FFprobe; ITU-R BS.1770 e EBU R128; documentação de render por frame do Remotion e manual Blender; estudos de percepção temporal; e API oficial do Internet Archive. Veja [`references/sources.md`](references/sources.md) para escopo e limites.
- **15 perfis**: documentary collage, editorial, kinetic typography, cinematic, brand, product, UI, game, HUD diegético, data visualization, explainer, abstract, analog/retro, minimalist e procedural.
- **8 workflows**: create, audit, improve, analyze-reference, generate-assets, design-motion-system, render e adapt.
- **8 papéis especializados** com possibilidade de execução sequencial sem agentes auxiliares.

## Ferramentas, catálogos e assets

| Grupo | Capacidades implementadas |
| --- | --- |
| Timing/animação | 12 funções/curvas no avaliador, amostras de progresso/velocidade/aceleração, SVG/CSV/JSON, conversão segundos↔frames por FPS racional, validação de timeline e keyframes. |
| Catálogo | Busca offline por categoria/tags/texto, paginação limitada, cards HTML e validação sem dependências externas. |
| Mídia | FFprobe, extração de frame/seqüência, contact sheet, candidatos a corte/preto/freeze, hashes exatos/repetição de frames, proxy de cadência, paleta/luma/contraste, envelope de áudio via módulo de áudio, comparação sincronizada e validação de export. Optical Flow Farneback está implementado como opção OpenCV+NumPy. |
| Áudio | Cue sheet→WAV determinístico por seed; envelopes, silêncio e sample peak; filtros FFmpeg para loudness/true peak e normalização two-pass. |
| Imagem/assets | Textura PNG determinística, surfaces editoriais marcadas como não históricas, contact/checker sheets, segmentação e roto framewise opcionais, máscara alpha e inpainting marcado como estimativa. |
| Proveniência/auditoria | Busca, inspeção e download explicitamente solicitados no Internet Archive com hash/tamanho quando disponíveis; relatórios de três gates com achados, evidência, severidade, causa provável e recomendação. |
| Estilo/render | Dois filtros de acabamento documentais opcionais via FFmpeg; render demonstrativo em SVG/FFmpeg; contrato de export e relatório de conformidade. |

O catálogo contém **107 entradas**: 6 easing, 7 entradas, 4 saídas, 18 transições, 9 movimentos de câmera, 9 efeitos visuais, 1 padrão de composição, 9 efeitos sonoros, 9 metáforas, 15 presets, 8 coreografias e 12 receitas. As quatro seams extras do upstream ficam em `recipe.*` para manter separado o total de 18 transições do catálogo original.

**Assets redistribuídos: zero.** O demo MP4/contact sheet são artefatos procedurais incluídos para demonstrar o workflow. Não foram adicionados imagens de arquivo, logos, fontes, música, modelos de IA, datasets ou footage. A ferramenta gera texturas sob demanda e registra uma nota de procedência; recursos externos devem ser indexados e licenciados por item antes de entrar em um futuro acervo local.

## Testes, avaliações e render demonstrativo

Verificações executadas neste ambiente:

- `python3 -m unittest discover -s tests -v`: **22 testes passaram e 1 teste de integração foi pulado** (23 testes executados/encontrados) por falta de OpenCV. A suíte cobre curvas, timebase racional, timeline, esquema e catálogo, áudio WAV determinístico, textura PNG, direitos/hash do fetcher mockado, falha útil de dependências opcionais, regras dos gates, mídia sintética, style grade e render demonstrativo.
- `python3 -m compileall -q scripts tests examples`: passou.
- `python3 scripts/mg.py catalog validate`: passou; 107 entradas, sem erros.
- `python3 scripts/mg.py timing timeline validate examples/timeline.motion.json`: passou; 24/1 fps e 96 frames.
- `python3 scripts/mg.py media validate examples/renders/motion-graphics-demo.mp4 --expect examples/export-spec.example.json`: passou; H.264/AAC, 640×360, 24 fps, 4 s, 96 frames.
- `bash scripts/setup_env.sh --check`: passou com Python 3.14.8, FFmpeg, FFprobe e Node encontrados; Blender identificado como opcional ausente.
- Os cinco schemas e exemplos JSON foram parseados; o validador local do catálogo testou os campos declarados e casos inválidos. `jsonschema` não está instalado, então não foi executada validação genérica Draft 2020-12 por uma biblioteca externa.
- A suíte contém um fixture audiovisual determinístico e **25 cenários de avaliação de agente** positivos, negativos, borderline e edge. Os cenários foram preparados, mas não executados como comparação entre modelos ou estudo de usuário; não há score comportamental alegado.

O teste positivo de Optical Flow foi pulado porque OpenCV não está instalado; o caminho de erro informa claramente a dependência. A folha de contato do demo foi inspecionada durante a geração, mas isso não substitui uma auditoria humana completa com os três gates para qualquer produção futura.

## Dependências opcionais e limites conhecidos

- **Base:** Python 3.10+ e biblioteca padrão. Bash e PowerShell têm scripts separados de descoberta/instalação; este ambiente só executou o script Bash.
- **FFmpeg/FFprobe:** necessário para análise/render de mídia, export, áudio filtrado e proxies. Detector de cena, black/freeze e cadência são candidatos/heurísticas; hashes exatos não identificam sozinho a intenção.
- **Pillow:** necessário para sheets e operações de imagem adicionais; ausente neste ambiente.
- **OpenCV + NumPy:** Optical Flow amostrado e inpainting; NumPy está disponível, OpenCV ausente. Optical Flow ignora PTS VFR e não prova origem de câmera/sujeito/engine.
- **rembg + ONNX Runtime + pesos:** cutout/rotoscopia opcionais, não instalados nem baixados automaticamente. Roto é framewise sem estabilização, podendo flicker/ghost. Inpainting estima pixels ocultos; não recupera ground truth.
- **Blender, CSS/WAAPI, SVG/Canvas, GSAP/Motion, Remotion, HyperFrames, Lottie/Rive e After Effects:** guias de adaptação; não há adapter executável para esses ambientes no pacote e não foram testados contra aplicativos instalados.
- **Internet Archive:** a implementação usa API/rede apenas quando solicitada; a suíte testa o download por mock com hash/tamanho, não fez busca/download live. A presença no arquivo não concede direitos de reutilização.
- Não houve testes em Windows/macOS, em GPU, com modelos/pesos, com renderizador AE/Blender ou em player de entrega de terceiros. Não há ainda acervo local indexado nem validador visual automático capaz de decidir intenção artística.

## Decisões e licenciamento

A fundação é engine-neutral e frame-indexed; ferramentas externas são capacidades detectáveis e opcionais. Valores de aparência e timing são declarativos, com duração, parâmetros, contexto adequado/inadequado, compatibilidade, validação e proveniência. Foram mantidos dois filtros e nomes compatíveis com scripts de origem, mas funcionalidades comuns foram reimplementadas em módulos menores em vez de copiar o ambiente Antigravity/HyperFrames/GSAP.

O upstream consultado é [`99phx/documentary-collage-motion`](https://github.com/99phx/documentary-collage-motion), de Paul Dantas, MIT, copyright © 2026, commit `c2c32f4f26680fad736008cfea066403c24473c7`. `LICENSE` mantém o texto MIT, `NOTICE.md` detalha adaptações e `SOURCES.md` lista fontes. Conteúdo próprio desta pasta também usa MIT; termos de fontes, modelos, bibliotecas, footage e assets de terceiros permanecem independentes.
