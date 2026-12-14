# Fontes e atribuições

Consulta e revisão desta skill: **2026-12-14**. O texto de orientação, schemas, exemplos procedurais, HTML local, scripts e avaliações nesta pasta foram escritos para este repositório; não foram copiados scripts de outras skills. Nenhum vídeo, logo, fonte, música, foto ou asset visual de terceiros foi empacotado. A biblioteca guarda links/metadados e demos procedurais originais. Isso não substitui verificação da licença de assets adicionados no futuro.

## Fundamentos e literatura

| Fonte | Relação com esta skill | Direitos/uso |
| --- | --- | --- |
| Frank Thomas e Ollie Johnston, *The Illusion of Life: Disney Animation* (1981), [página da Disney Books](https://books.disney.com/book/the-illusion-of-life/) | Contexto histórico dos princípios clássicos, timing, staging e performance animada | Livro e ilustrações protegidos; referência bibliográfica, sem texto/figuras redistribuídos |
| John Lasseter, “Principles of Traditional Animation Applied to 3D Computer Animation”, *Computer Graphics* 21(4), 1987, [paper](https://users.cs.northwestern.edu/~animation/Lasseter_1987.pdf) | Discussão primária de princípios tradicionais aplicados à animação 3D | Paper protegido; link somente, sem figuras/texto copiados |
| Richard Williams, *The Animator’s Survival Kit*, [Faber & Faber](https://www.faber.co.uk/product/9780571202287-the-animators-survival-kit/) | Timing, spacing, desenho e mecânica corporal como referência educacional | Livro protegido; referência, sem redistribuição |

## Matemática, plataforma e web

- [CSS Easing Functions Level 1 (W3C)](https://www.w3.org/TR/css-easing-1/) — curvas e timing funcional.
- [Web Animations 1 (W3C)](https://www.w3.org/TR/web-animations-1/) — timing/effect model; status do documento deve ser verificado antes de chamá-lo de Recommendation.
- [CSS Animations (MDN)](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_animations), [CSS Transitions (MDN)](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_transitions), [WAAPI (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Web_Animations_API), [View Transitions (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API) — docs de browser, compatibilidade e exemplos de API.
- [Canvas API (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API), [WebGL (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API), [WebGPU (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/WebGPU_API), [SVG 2 animation draft](https://svgwg.org/svg2-draft/animate.html) — render e caveats de suporte.
- [Apple Human Interface Guidelines: Motion](https://developer.apple.com/design/human-interface-guidelines/motion) — orientação específica de plataforma sobre finalidade, movimento cancelável, feedback e configuração; não é regra universal para outras plataformas/meios.

## Acessibilidade

- [WCAG 2.2 SC 2.2.2: Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html).
- [WCAG 2.2 SC 2.3.1: Three Flashes or Below Threshold](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html).
- [WCAG 2.2 SC 2.3.3: Animation from Interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) e [técnica CSS C39](https://www.w3.org/WAI/WCAG22/Techniques/css/C39).
- [Media Queries Level 5](https://www.w3.org/TR/mediaqueries-5/) — `prefers-reduced-motion`.

Essas páginas são fontes normativas/explanatórias; heurísticas da skill não certificam segurança ou conformidade. Consulte `references/accessibility.md`.

## Tecnologias e produção

`references/technologies/technology-matrix.md` lista fontes primárias para APIs, runtimes, bibliotecas, engines e licenças, com uso e limitações. Links-chave incluem [FFmpeg documentation/legal](https://ffmpeg.org/documentation.html), [Blender license/manual](https://www.blender.org/about/license/), [Godot license](https://godotengine.org/license/), [Unity terms](https://unity.com/legal/editor-terms-of-service/software), [Unreal EULA](https://www.unrealengine.com/eula/unrealengine), [Manim Community](https://docs.manim.community/en/stable/), [Three.js license](https://threejs.org/license/), [Rive pricing/runtime](https://rive.app/pricing), [GSAP standard license](https://gsap.com/community/standard-license/) e [Remotion terms](https://www.remotion.dev/docs/terms). Revise versão/termos e build antes de adoção.

## Projeto externo editorial auditado

[99phx/documentary-collage-motion](https://github.com/99phx/documentary-collage-motion) e seu [LICENSE](https://github.com/99phx/documentary-collage-motion/blob/main/LICENSE) foram examinados em 2026-12-14. O repo declara MIT para código próprio e copyright Paul Dantas, 2026. Nenhum código/asset foi copiado. Seu pipeline de beat sheet, preview, collage layers e inspection boards serviu como referência geral para `references/editorial-motion/workflow.md`; suas regras estéticas e ferramentas específicas não foram adotadas como normativas. Assets referenciados pelo upstream precisam de termos individuais.

## Skills adjacentes no repositório

Consulte `references/integration.md` para limites de proveniência e reuso. Esta skill não incorpora código, acervos de imagem/logos ou documentação literal de outras skills. Código MIT ou conteúdo Apache pode ser adaptado no futuro apenas se necessário, com licença/avisos e atribuição preservados. Para scripts sem licença declarada, reutilizar requer autorização do titular; não copie.
