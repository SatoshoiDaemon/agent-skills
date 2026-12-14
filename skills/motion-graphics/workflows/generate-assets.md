# Workflow: generate-assets

## Carregue

`references/quality-assurance/assets-and-rights.md`, perfil, especificações de dimensões/alpha e referências de composição que o asset servirá.

## Processo

1. Especifique papel narrativo, escala final, ratio, resolução, alpha mode, frame rate, color space, requisitos de loop e engine.
2. Separe procedural original, fonte licenciada, asset existente de usuário e geração/modelo opcional. Registre proveniência antes da manipulação.
3. Descubra local capabilities com `mg.py capabilities`. Gere textura/folhas com seed local; obtenha assets externos apenas mediante fonte/termos conferidos.
4. Para cutout/rotoscopia, use backend/modelo instalado e escolhido explicitamente. Revise borda, consistência temporal, alpha e preenchimento de fundo.
5. Em 2.5D, descreva depth layers, matte, disocclusion/inpainting, sombras e occluder. Não represente área reconstruída como original.
6. Converta e prepare imagens/mídia com resolução adequada; faça checkerboard/contact sheet e inspeção no fundo claro/escuro real.
7. Exporte manifesto com filename, hash, função, dimensões, licença, origem, seed/parâmetros/modelo, transforms e limitações.

## Saída

Assets editáveis, outputs raster/sequence, manifesto/proveniência e material de preview do Gate 1. Fontes/modelos pesados não são baixados implicitamente.
