# Remotion

**Status: referência técnica; nenhum adapter executável é incluído.** Documentação: [renderFrames](https://www.remotion.dev/docs/renderer/render-frames), [determinism/flicker](https://www.remotion.dev/docs/flickering), [CSS animations warning](https://www.remotion.dev/docs/troubleshooting/css-animations).

Remotion usa composição React e configurações por dimensão/FPS/duração. Seu renderer pode renderizar frames em paralelo e fora de ordem; estado visual deve derivar de `useCurrentFrame()`/props imutáveis. CSS animation e timers não acompanham frame pedido. `renderFrames()` oferece frame ranges/array e concorrência; documentação e capabilities mudam entre versões.

Use quando projetos já usam React e composição de vídeo. Instalação traz Node, bundler e browser, portanto é opcional. Observe carga de fonte/assets, CORS, cache de vídeo, memória, concurrency e versão de Chromium. Para interoperar com o core, modele valores em frame, rational FPS e seeds; compare cold seek, preview e master em timestamps repetidos.

Não presuma que toda animação CSS, canvas, `<video>`, WebGL/WebGPU, filtro ou plugin exporte igual ao preview. Transições e motion blur reais requerem estratégia do renderer.
