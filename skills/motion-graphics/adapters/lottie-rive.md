# Lottie e Rive

**Status: referência técnica; nenhum adapter executável é incluído.** Consulte [Lottie animation format](https://github.com/lottie-animation-community/docs) e [Rive documentation](https://rive.app/docs/).

Lottie é formato/runtime de animações vetoriais associado a export de After Effects, com suporte variando por player em shapes, expressions, masks, blends e assets. Trate JSON como distribuição runtime específica, valide no target, identifique fontes e teste performance/semântica. Pré-renderização não equivale à timeline editável de AE.

Rive combina artboards, keyframes, state machines e runtime interativo; adequada a interação/micro motion. State machine, events, data binding e tempo dependem do player/SDK. Para migrar, reproduza transições e estados, entrada/foco, pausa, reduzido, resize e plataforma; não converta um clip offline sem validar interação.

Ambos são mais apropriados a motion vetorial/interativo que montagem audiovisual completa com vídeo, áudio, composição fotográfica, 3D, grade e codec final. Construa alternativa ou export de vídeo quando necessário; mantenha fonte e licença do runtime.
