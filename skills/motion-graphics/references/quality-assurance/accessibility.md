# Acessibilidade, flashes e sensibilidade a movimento

Considere quem vê, em que aparelho, tamanho, distância, brilho, movimento do dispositivo, áudio disponível, idioma, leitura, vestibular/motion sensitivity, epilepsia fotossensível e preferência individual. Necessidades variam; uma versão reduzida e uma versão com movimento completo podem ser escolhas complementares.

## Flashes

Para conteúdo web sujeito à WCAG, avalie flashes contra os critérios aplicáveis, incluindo luminância, vermelho, área e janela temporal. “Até três por segundo” sozinho não é análise completa: exceções dependem de limiares de flash e área visual. Não assuma que sequência cinematográfica offline esteja sob WCAG automaticamente; regras de exibição e plataforma podem adicionar requisitos. Quando em dúvida, reduza flash abrupto e use variações de luminância/cor menores.

Automação pode sinalizar alternância de luminância e quadros, mas certificação exige algoritmo/tamanho de área corretos e interpretação do destino. Documente ferramenta/standard e versão.

## Movimento reduzido e controle

- Web/UI: respeite `prefers-reduced-motion`; permita desativar animações não essenciais, parallax, zoom, shake, auto-play e loop. Prefira crossfade curto ou mudança direta de estado, mantendo informação e feedback.
- Conteúdo automático em paralelo que dura mais que alguns segundos pode exigir pausa/stop/hide conforme contexto de WCAG 2.2.2 e suas exceções.
- Motion animation from interactions é critério AAA da WCAG 2.3.3, salvo se essencial à funcionalidade/informação. Não rotule requisito AAA como requisito de todo nível.
- Vídeo: fornecer versão estática/low-motion quando necessário, evitar câmera simulada forte, zoom em profundidade, shake e loops sem pausa. Não altere a compreensão nem esconda feedback necessário.
- Jogos: opção por efeito (camera shake, hitstop, blur, parallax), escalas e limites; preserve telegraphing e informação da mecânica.

## Legibilidade e conteúdo equivalente

Mantenha contraste suficiente em todos os frames; evite depender de cor, direção de movimento ou áudio como único sinal. Preserve tempo de leitura, captions/transcrição, descrição sonora/visual conforme conteúdo, labels para UI e foco. A animação não deve forçar leitura em velocidade incompatível com público ou língua. Forneça controls/reduced version e explique se algo foi removido.

## Critérios de revisão

1. Conte mudanças luminosas/cores saturadas em janela deslizante de um segundo; use analisador qualificado se a entrega exigir conformidade.
2. Verifique movimento auto, loops, capacidade de pause e reprodução sem hover/gesto inesperado.
3. Teste preferência de movimento reduzido, interrupção no meio, reinício, reversão e foco/controle.
4. Veja o filme em aparelho pequeno, escala real e sem áudio; escute em volume moderado e cheque clipping.
5. Separe conformidade normativa, preferência individual, mitigação de risco e intenção artística.

Fontes normativas e informativas em [`../sources.md`](../sources.md).
