# CSS Animations e Web Animations API

**Status: referência técnica; nenhum adapter executável é incluído.** Documentos primários: [CSS Easing Functions](https://www.w3.org/TR/css-easing-1/) e [Web Animations](https://www.w3.org/TR/web-animations-1/).

CSS Transitions/Keyframes são convenientes para animações ligadas ao ciclo normal da página, preferências de movimento e layout responsivo. Easing timing function define como progresso local se transforma em progresso de valores. WAAPI oferece controles de timeline (`currentTime`, `playState`, `pause`, `reverse`, `finish`, `cancel`) e objetos de keyframe.

Para uma sequência que precisa cold seek/render offline, dirija timeline explicitamente a partir de frame/time; não dependa de tempo de parede ou de estado anterior. `Animation.currentTime` permite inspeção/teste, porém rasterização, fontes, layout, compositor e navegador ainda mudam pixels. Transform/opacity frequentemente evita layout, mas medir compositor/render target continua necessário.

Mapeie: frame `f` → timestamp racional; keyframes → property interpolation; easing → cubic-bezier/steps; redução de movimento → versão sem trajetória/loop; timeline → WAAPI currentTime. CSS não fornece automaticamente determinismo para server render, áudio, scene cut, motion blur, alpha-master ou gerenciamento de cor broadcast.
