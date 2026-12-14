# GSAP e Motion

**Status: referência técnica; nenhum adapter executável é incluído.** Fontes: [GSAP documentation](https://gsap.com/docs/v3/) e [Motion documentation](https://motion.dev/docs).

GSAP timeline dá controle de sequencing, labels, overlaps, callbacks, plugins, transforms e seeking. Ao adaptar recipe, mapeie curva pelos números/shape, não só alias como `power4.out`; plugins e propriedades podem mudar com licença/versão. Side effects em callback e `onUpdate` que incrementam estado tornam cold seek frágil; derive de progress ou resete de modo determinístico.

Motion (Motion for JavaScript/React) oferece animate/spring/scroll and layout patterns; runtime e módulos evoluem, então confira docs atual. Para UI, interruption, gesture, layout e reduced motion são centrais; para offline render, sincronize timeline a frame index e faça seek determinístico.

Traduzir: timeline labels → frame markers; tween durations → inteiros/rational frames; ease → função equivalente verificada por amostras; callback/event → evento explícito no timeline. Verifique auto-overwrite, immediate rendering, plugin availability e timeline initialization na versão atual. Não instalar pacote apenas para consumir esta referência.
