# Experimentos reproduzíveis

Rode `python3 experiments/motion_experiment.py --out /tmp/motion-experiment.json`. A execução serializa parâmetros, ambiente, seed e resultados. Todos os cálculos são simulações/determinísticos ou estimativas locais; não representam benchmark de navegador, engine, GPU, codec ou avaliação visual. Para medições reais, use os comandos de mídia da CLI e ferramenta de profiling na máquina-alvo.

O runner cobre: curvas; spring em 24/30/60/120 fps; timing simultâneo/sequencial/stagger; retarget/reversão em interrupção; quantização por refresh; costura de loops; custo estimado por quantidade de partículas; classificação heurística layout/transform; estimativa de tamanho/compressão/formato; substituição reduzida e variação declarada de motion tokens. Altere o arquivo para fazer hipóteses/provas diferentes, preserve parâmetros e gere novo output em vez de substituir resultados importantes.

| Experimento | Método | Variáveis | Limitação principal |
| --- | --- | --- | --- |
| Curvas | Amostragem determinística | easing, número de amostras | não mede percepção |
| Springs | Simulação Euler semi-implícita | fps, stiffness, damping, mass | modelo idealizado |
| Estratégia temporal | cálculo determinístico | simultâneo, sequencial, stagger | não considera composição/carga cognitiva |
| Interrupção | modelo linear simplificado | tempo de retarget, política | não é spring real nem runtime de UI |
| Taxa de quadro | quantização temporal | fps, instante de evento | não mede frame pacing real |
| Loop | diferença endpoint/velocidade calculada | trajetória e fase | seam visual exige render e replay |
| Partículas | estimativa operações/frame | população, fps, duração | não prediz CPU/GPU e overdraw |
| Layout vs transform | classificação heurística | propriedade | medição exige profiler e layout real |
| Formato/compressão | modelo de bytes | resolução, fps, bitrate, duração | qualidade/codec não são simulados |
| Movimento reduzido | comparação declarativa | normal/reduced | não avalia acessibilidade por si só |
| Consistência de família | resumo de tokens | duração, easing, propósito | julgamento artístico exige revisão |

Para um experimento visual, gere preview nos laboratórios e grave os parâmetros exportados. Faça comparação de frames/filmes na mesma versão de renderer, escala, cor e dispositivos. Inclua revisão de arte e contexto; não derive uma nota estética do JSON.
