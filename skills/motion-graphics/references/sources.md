# Fontes técnicas e limites de aplicação

Links consultados em 14 de dezembro de 2026. Leia a versão vigente antes de depender de detalhes de uma API ou norma. A lista prioriza padrões, documentação oficial e trabalho acadêmico; os perfis também apontam suas referências diretamente.

| Tema | Fonte | Como usar / limite |
| --- | --- | --- |
| Princípios de animação | John Lasseter, [Principles of Traditional Animation Applied to 3D Computer Animation (SIGGRAPH 1987)](https://cs.wellesley.edu/~cs215/Lectures/L03-AnimationTheory/lasseter-animationPrinciples.pdf) | Base para transportar princípios à computação; não os transforma em regras para todo motion design. |
| Easing e steps | W3C, [CSS Easing Functions Level 1](https://www.w3.org/TR/css-easing-1/) e [Level 2](https://www.w3.org/TR/css-easing-2/) | Modelo timing function, cubic Bézier, steps e interpolação; engines podem expor sintaxes distintas. |
| Modelo temporal web | W3C, [Web Animations](https://www.w3.org/TR/web-animations-1/) | Separação entre timing e modelo de animação; não define renderer audiovisual completo. |
| Composição e transforms | W3C, [SVG 2](https://www.w3.org/TR/SVG2/) | Sistemas de coordenadas, viewport/viewBox e geometria vetorial. |
| Câmera e montagem | [ABCinema: Image Composition](https://abcinema.org/Webboek3.1/content/abcinema/en/html/Beeldcompositie.html) | Distingue rotações, translações e zoom; material pedagógico, não especificação normativa. |
| Percepção temporal | [Attention-driven discrete sampling of motion perception](https://pmc.ncbi.nlm.nih.gov/articles/PMC555984/) e [JOSA temporal sampling study](https://opg.optica.org/josaa/abstract.cfm?uri=josaa-3-3-300) | Evidência experimental depende de estímulo/atenção; não deriva FPS universalmente suave. |
| Acessibilidade web | W3C, [WCAG 2.2](https://www.w3.org/TR/WCAG22/) e [Understanding 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) | Escopo web; flashes dependem de área/luminância/cores e outros critérios, não só contagem. |
| Animação de interação | W3C, [Understanding 2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions) | Critério AAA; essencialidade e escopo precisam de leitura própria. |
| Preferência de movimento | MDN, [`prefers-reduced-motion`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) | Integração web; não controla automaticamente vídeo pré-renderizado ou player externo. |
| Filtros de mídia | FFmpeg, [Filter Documentation](https://ffmpeg.org/ffmpeg-filters.html) | `scdet`, `blackdetect`, `freezedetect`, `signalstats`, `ebur128`; verifique filtros no build local e trate scores como candidatos. |
| Inspeção de mídia | FFmpeg, [ffprobe documentation](https://ffmpeg.org/ffprobe.html) | Streams, frames e intervalos; container metadata não prova playback correto. |
| Loudness | ITU-R, [BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en) e EBU, [R 128 v5](https://tech.ebu.ch/publications/r128/) | Medição e orientação de broadcast; targets de áudio dependem do destino. |
| Render por frame | Remotion, [Rendering frames](https://www.remotion.dev/docs/renderer/render-frames), [CSS animation troubleshooting](https://www.remotion.dev/docs/troubleshooting/css-animations), [flickering](https://www.remotion.dev/docs/flickering) | Exemplo documentado de render paralelo/fora de ordem e estado derivado de frame; implementação específica Remotion. |
| Render 3D | Blender, [Render Introduction](https://docs.blender.org/manual/en/5.3/render/introduction.html) | Frames, output e pipeline Blender; versão deve corresponder à instalação ativa. |
| SVG viewport | MDN, [`viewBox`](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/viewBox) e [`preserveAspectRatio`](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/preserveAspectRatio) | Conversão entre coordenadas vetoriais e viewport. |
| Internet Archive API | [Metadata API](https://archive.org/developers/metadata.html), [Advanced Search API](https://archive.org/advancedsearch.php) | Busca/metadata/arquivos; campos de licença podem estar ausentes ou incorretos. Conferir item e arquivo. |

Nenhuma dessas fontes valida afirmações de benchmark ou visual QA do repositório de terceiros. Os dados upstream e as lacunas de reprodução estão documentados em `../NOTICE.md`.
