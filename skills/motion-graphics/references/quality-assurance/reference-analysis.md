# Workflow de análise técnica de referências

O objetivo é decompor decisões visuais e temporais de forma reproduzível, não adivinhar o software original nem copiar composição protegida. Analise frames que a fonte mostra, cite timestamp e preserve separação entre medidas e interpretação.

## Procedimento

1. **Preservar entrada:** registre URL/path, hash, container, codecs, resolução, duração, taxa/timebase, áudio, origem, direitos e contexto de exibição.
2. **Detectar estrutura:** usar scene score/candidate cuts, revisar mudanças graduais, sobreposições, inserts, cores e reformulações de composição. Corrija manualmente limites falsos.
3. **Extrair amostras:** contato inicial por intervalos regulares, depois frames ao redor de beats, cortes, extremos de movimento e eventos sonoros. Preserve números/PTS originais.
4. **Medir movimento:** estimar deslocamento/câmera, direção, escala, velocidade e aceleração. Optical flow é estimativa e pode falhar em oclusão, low texture, cortes e flashes; informe algoritmo, escala e limiar.
5. **Medir cadence:** FPS nominal/timebase, frame hashes exatos, runs de frames, frames duplicados e duração dos holds. Diferencie atraso do decoder, cadence do arquivo, posterização e motion blur.
6. **Paleta/acabamento:** amostre luminância/contraste e cores dominantes; identifique ruído, borda, blur, retícula, halation, grain, grade e tipo de compressão. Captura/players podem alterar cor.
7. **Câmera/transições:** classifique observavelmente deslocamento, rotação, zoom, foco, parallax, matte, dissolve, cut, whip ou match. Relacione com vetor e timestamps.
8. **Áudio:** waveform/envelope, loudness, transientes, fala, música, ambiente, pausa e eventos que coincidem com movimento. Não atribua intenção/causa sem evidência.
9. **Síntese:** entregue sequências-chave, medições com método, mapa de beats, gramática provável, hipóteses alternativas, confiança e limites.
10. **Reuso original:** converta princípios em preset/receita parametrizada, substitua conteúdo protegido, avalie licenças e verifique que a adaptação não copia uma composição expressiva identificável.

## Rótulos de evidência

- **Observação mensurada:** “entre 00:02.10 e 00:02.45, o centro do objeto desloca 42 px no quadro de 1280×720”, com método/frames.
- **Observação visual:** “a borda de rasgo cobre o corte no frame amostrado”. Inclua frame/timecode.
- **Interpretação:** “o gesto parece sugerir rejeição”. Declare como interpretação.
- **Hipótese de implementação:** “pode ser `clip-path` animado ou máscara raster; ambos explicam a evidência”. Nunca nomeie a engine como fato sem projeto fonte.

## CLI

`python3 scripts/mg.py media analyze reference.mp4 --out report.json` gera probe, cenas candidatas, black/freeze, hashes de frames, paleta/luma, envelope e loudness, quando disponíveis. `media contact-sheet`, `media frame`, `media compare` e `timing easing sample` apoiam inspeção. `media compare` compara timestamps iguais e reporta diferença de pixels, não SSIM/percepção. Abrir imagem/áudio continua sendo responsabilidade de um revisor.

## Relatório recomendado

Inclua resumo; tabela timestamp → evidência → interpretação → confiança; beats/cortes; curvas e caminhos estimados; paleta/contraste; mapa de áudio; possíveis receitas com parâmetros ajustáveis; dependências e limites; licença; frames de evidência. Relacione cada sugestão a intenção do projeto que fará a adaptação.
