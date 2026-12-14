# HyperFrames

**Status: referência de uma integração do projeto upstream; nenhum adapter é implementado/testado nesta skill.** O projeto [documentary-collage-motion](https://github.com/99phx/documentary-collage-motion) prescreve HyperFrames, GSAP e uma pipeline HTML/FFmpeg para shorts documentais.

Se o workspace já usa HyperFrames, leia sua documentação/versionamento local e converta beat, compositing, keyframes, mídia e export conforme o CLI ativo. O upstream descreve `data-fps`, `data-motion-blur`, `snapshot`, `lint` e `render`; não assuma sintaxe, disponibilidade ou compatibilidade de versão por esse texto. A skill não roda `npx` nem instala HyperFrames por padrão.

Preserve técnicas: entradas físicas, máscara, camadas 2.5D, mão seguindo path, montagem âncora, page flip, efeitos de superfície e seam visual. Mapeie para componentes HTML/CSS/GSAP; mantenha tempo/frame calculável e valide cold seek/render. O `Speed-Blur Seam Law`, Look A/B, 10/12 FPS, grão, scanlines e regras contra determinados layouts pertencem ao perfil documentary-collage.

Antes de converter, confirme licenciamento do projeto, disponibilidade da engine, motion blur, suporte de alpha, aspect ratio, seeking, fontes, audio map e versão de browser.
