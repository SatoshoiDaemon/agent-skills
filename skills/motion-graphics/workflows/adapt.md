# Workflow: adapt

## Carregue

`references/composition/dynamic-composition.md`, `references/rendering/deterministic-rendering.md`, perfil e docs do formato/origem/destino.

## Processo

1. Registre entrega fonte e constraints do destino: aspect ratio, resolução, duração, fps, alpha, áudio, layout safe areas, interação, codec e público.
2. Distingua conversão preservável de decisões que exigem novo desenho. Retiming, frame-rate conversion, crop/reframe, re-layout, type, audio mix e reduced motion afetam composição.
3. Mapeie capabilities/limites de origem e destino. Não prometa morph, 3D, fonts, particles, blur ou alpha interoperáveis sem teste real.
4. Defina transformação de canvas/anchors, focal points, safe areas, line wraps, duração e regras de timebase; crie variants sem ocultar informação.
5. Converta assets/perfil/stack e preserve licenças. Faça versões candidatas em cada output, teste rasterização e cor.
6. Compare os mesmos momentos fonte/destino e avalie leitura, pace, camera, audio sync, continuity, alpha, metadata e responsive/state behavior.
7. Entregue adapters/conversions, mapeamento de feature, decisões manuais, loss/tradeoffs e validador do novo destino.

## Saída

Peça adaptada, feature map por técnica, specs de render e relatório de diferenças intencionais/inevitáveis. Frame-rate conversion não é só trocar número de FPS.
