# SVG e Canvas

**Status: referência técnica; nenhum adapter executável é incluído.** Fonte: [SVG 2](https://www.w3.org/TR/SVG2/), [`viewBox`](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/viewBox) e Canvas 2D [HTML Standard](https://html.spec.whatwg.org/multipage/canvas.html).

SVG preserva vetores, paths, clipping, máscaras, gradients, filtros e texto editável. `viewBox` e `preserveAspectRatio` governam viewport e crop/letterbox. Path drawing usa comprimento/`stroke-dasharray`/`stroke-dashoffset`; `getPointAtLength` pode localizar nib. Browser support, filter cost, font fallback e SVG filter order variam.

Canvas é uma superfície raster imperativa; `requestAnimationFrame` favorece tempo real, não um relógio reprodutível fora de ordem. Para cold seek, redesenhe todo frame a partir dos parâmetros do frame ou use pipeline indexado. Considere DPR, limpeza de canvas, blending, contexto colorido e ausência de semântica acessível automática.

Para converter motion: guarde path/coords normalizadas, seed e frame; renderize SVG ou Canvas com a mesma função temporal; mantenha fontes e imagens locais; compare raster em resolução final. Export vetorial não preserva motion blur, state machine, audio, 3D ou comportamento sem implementation adicional.
