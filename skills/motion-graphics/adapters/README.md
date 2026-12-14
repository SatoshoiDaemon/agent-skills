# Adaptadores e referências tecnológicas

O modelo temporal, o vocabulário e os critérios centrais não dependem de software. Este diretório documenta a tradução das técnicas e lista status reais dos adaptadores em `status.json`. “Referência” não significa integração. `scripts/mg.py capabilities` detecta executáveis/módulos locais, mas não certifica que uma versão de software suporte um efeito.

| Tecnologia | Status local | Use o documento |
| --- | --- | --- |
| CSS Animations / Web Animations API | referência, sem adapter | [`css-waapi.md`](css-waapi.md) |
| SVG / Canvas | referência, sem adapter | [`svg-canvas.md`](svg-canvas.md) |
| GSAP / Motion | referência, sem adapter | [`gsap-motion.md`](gsap-motion.md) |
| Remotion | referência, sem adapter | [`remotion.md`](remotion.md) |
| HyperFrames | referência, sem adapter | [`hyperframes.md`](hyperframes.md) |
| Blender | referência, sem adapter | [`blender.md`](blender.md) |
| FFmpeg / FFprobe | scripts executáveis no pacote | [`ffmpeg.md`](ffmpeg.md) |
| OpenCV / optical flow | análise opcional executada em imagens amostradas; não foi possível validar a medição positiva neste ambiente | [`../scripts/README.md`](../scripts/README.md#limites-de-interface) |
| Lottie / Rive | referência, sem adapter | [`lottie-rive.md`](lottie-rive.md) |
| After Effects | referência, sem adapter | [`after-effects.md`](after-effects.md) |

## Traduzir de uma stack a outra

1. Identifique estado/props, timeline, FPS/timebase, transforms, curvas, máscara, depth/camera, áudio, dependências e efeitos.
2. Mapeie cada recurso para função nativa ou alternativa; registre unsupported/approximation/loss.
3. Preserve valores de origem e compare frames em timestamps comuns. Easing pode ter semântica diferente entre bibliotecas; converta função/curva, não apenas o nome.
4. Teste fontes, filtros, antialias, blend space, alpha, motion blur e codec no renderer alvo.
5. Gere relatório de conversão com diferenças, features não reproduzíveis e caminhos de regressão.

Nunca prometa conversão automática entre aplicativos, SVG, JSON, keyframes ou runtime sem testar um exemplo real da versão instalada.
