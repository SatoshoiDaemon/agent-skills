# Kinetic typography

Perfil em que a forma, a sequência e o movimento da tipografia são componentes centrais da mensagem. A tipografia pode atuar como voz, personagem, objeto ou estrutura espacial; a técnica deve servir ao conteúdo verbal e à leitura.

## Gramática visual

Defina uma família tipográfica, escala, pesos, caixa, tracking, alinhamento e regra de quebra. Variações de tamanho, peso, posição, deformação e orientação precisam corresponder a uma intenção (voz, ênfase, distância, ritmo ou mudança semântica). Caracteres e palavras podem formar imagens, desde que a leitura principal não desapareça acidentalmente.

## Características temporais

Sincronize entrada, duração e saída com sílabas, fonemas, palavras, frases ou pausas conforme a intenção. Use holds para compreensão e variação de espaçamento temporal para ênfase. Uma palavra pode antecipar a fala ou permanecer como eco visual, mas a relação deve ser deliberada.

## Técnicas recomendadas

Animadores de caracteres e palavras; tracking e baseline animados; reveals por máscara; path text; escala e rotação; tipografia variável por eixos; deslocamento por linhas; morphing de glifos apenas quando a legibilidade for recuperável; entrada por bloco, palavra ou sílaba; motion blur limitado ao deslocamento que o justifica.

## Composição

Trate a tela como superfície de leitura: marque direção, zonas de entrada, linhas de base e posição de pausa. Use ritmo e contraste para destacar uma hierarquia verbal. Ajuste quebra e escala ao idioma e à proporção do quadro; não presuma que métricas de uma fonte ou língua se transferem para outra.

## Usos adequados

Títulos, letras de música com direitos liberados, poemas, citações, campanhas, aberturas, explicadores verbais e peças sem voz. Boa opção quando a tipografia comunica tom e ritmo, além de exibir palavras.

## Antipadrões

- Animar cada caractere só para demonstrar técnica.
- Manter palavras em tela por menos tempo do que seu conteúdo exige.
- Deformar glifos até ficarem ambíguos ou usar fonte sem licença apropriada.
- Sincronizar palavra visual a uma fala diferente sem motivo editorial.
- Confiar apenas na cor, peso ou movimento para transmitir distinções importantes.

## Pontos de referência

- Adobe After Effects — [animar texto](https://helpx.adobe.com/after-effects/using/animating-text.html), documentação de animadores, seletores e caminhos de texto.
- W3C — [CSS Fonts Module Level 4](https://www.w3.org/TR/css-fonts-4/) para fontes variáveis e seleção tipográfica na web.
- [W3C WebVTT](https://www.w3.org/TR/webvtt1/) para formatos de legendas e sincronização textual em vídeo na web.

## Critérios de QA do perfil

Revise o texto literal contra o roteiro autorizado; valide licenças e disponibilidade das fontes; teste cada idioma, quebra e tamanho de entrega; reproduza a sequência em velocidade normal e em silêncio; meça se a duração de leitura atende à densidade; inspecione ligaduras, kerning e substituições em renderer alvo; compare motion blur e nitidez quadro a quadro.

## Considerações de acessibilidade

Forneça transcrição/legendas; preserve contraste e leitura em telas pequenas; não faça a palavra legível apenas num frame fugaz; limite tremor e flashes; evite texto correndo sem alternativa. Garanta que texto convertido em formas também tenha equivalente textual no contexto da publicação.
