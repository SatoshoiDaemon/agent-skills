# Adobe After Effects

**Status: referência técnica; integração executável não implementada.** Fonte: [Adobe After Effects user guide](https://helpx.adobe.com/after-effects/user-guide.html).

After Effects oferece layers, precomps, keyframes/easing, masks, mattes, effects, expressions, 3D layers/camera, audio timeline, scripts e render queue. Traduza frame/timecode, compositions, anchor points, parenting, blending, track matte, color management, motion blur shutter e fonts explicitamente. Expressions, effects/plugins e renderer 3D podem não existir em outros ambientes.

Integração programática pode depender de versão e extensão (ExtendScript, CEP ou UXP), políticas de licença e instalação comercial. Nenhum código ou preset universal está embutido aqui. Para render farm, fixe versão AE, plugin, font, footage, template, color profile e output module; prepare proxies e verifique alembic/sequence/dependency collection.

Compare frames e audio em timestamps; confira alpha e codec. Um export para Lottie/JSON não preserva qualquer efeito de AE; use relatório de recurso suportado/alternativa.
