# Armadilhas de produção e diagnóstico

Conhecimentos adaptados da revisão de produção do upstream. Revalide no renderer escolhido; comportamentos de GSAP, HyperFrames, browser e FFmpeg não são intercambiáveis.

| Sintoma | Causa provável | Verificação/correção |
| --- | --- | --- |
| Poses diferentes no mesmo timestamp | animação incremental, timers ou estado anterior | Avalie por frame independente, fixe inputs/seeds e teste ordem aleatória |
| Preview funciona e render para em frames frios | assets não carregados ou animação dependente de relógio | aguarde fontes/assets; renderize diretamente timestamps arbitrários |
| Saltos em início de tween | immediate render, estado inicial avaliado antes do timeline | declare origem explícita, teste frame zero e seek inverso |
| Erro em subcomposição | confusão de base de timestamp ou timebase | converta para tempo local e revise frame do corte/subcomp |
| Blur/grão muda cadência | efeito aleatório/temporal cria frame diferente em cada saída | fixe seed; aplique efeito antes/depois da posterização com intenção declarada |
| Vetor parece macio | viewport, fractional transform ou downsample | renderize em escala final, confira device/output scale e alinhamento a pixel |
| Layout se desloca ou fica caro | animar propriedades de layout como top/left | use transform quando compatível, perfil e CPU/GPU; verifique reflow e texto |
| Borda preta em câmera inclinada | composição menor que área varrida | calcule overscan para pior rotação/zoom e teste corners |
| Scanlines desaparecem ou geram moiré | frequência física incompatível com downscale/codec | avalie versão final no tamanho-alvo e ajuste período/intensidade |
| Recorte cintila em vídeo | inferência quadro a quadro e falta de estabilização temporal | inspecione no movimento; use tracker/flow opcional, reinicie em cuts e valide oclusões |
| Asset repetido aumenta memória e banda | mesma mídia carregada muitas vezes | reutilize recurso/cache e compare custo de decode e seeking |
| Timestamp deriva em vídeo longo | FPS racional arredondado ou soma de floats | use timebase/rational e verifique PTS final |
| Grade muda fim do vídeo ou áudio | saída CFR, arredondamento/fps, metadata/chapter perdido | compare duração, FPS, áudio e metadados após export |
| Imagem substituída antes do rasgo | seam reutiliza textura genérica em vez do frame final | capture o frame efetivamente renderizado e compare 1 frame antes/depois |
| Som parece atrasado embora cue esteja no beat | onset e pico sonoro diferem ou encoder desloca audio priming | alinhe ataque ao evento e meça waveform do master final |

As observações upstream sobre rembg/CoreML, thresholds de alpha e degradação de scans são hipóteses/evidências de produção específica. Não imponha CPUExecutionProvider em Linux/Windows/macOS sem medição local; descubra providers disponíveis e teste estabilidade real.
