# Áudio e sound design para movimento

## Cue sheet e sincronização

Descreva cada evento com ID, instante/frame ou tempo racional, tipo, duração, ganho, intenção, fonte/proveniência e relação com imagem. Cues podem ser eventos de contato, whoosh, interface, textura, room tone, música, fala, silêncio, ambiência ou transição. Separe onset visual, onset acústico, ataque e pico; o pico do som pode vir após o contato.

Use o relógio da timeline e converta a frames apenas com regra declarada. Mantenha mídia original e stems separados durante edição. Teste sincronização com markers no áudio renderizado, não apenas com o timestamp nominal da composição.

## Foley e síntese procedural

Peso pode combinar thud grave, transiente e ressonância; papel inclui ruído irregular de fricção; whoosh pode varrer conteúdo espectral e envelope; brass clank usa parciais inarmônicos. A ferramenta `audio synthesize` cria materiais mono determinísticos com seed fixa. São efeitos sintéticos, não gravações foley; adapte timbre, espacialização e mix conforme o contexto.

Uma receita procedural deve expor frequência, envelope, duração, ganho, seed e no máximo de eventos. Converta a uma taxa de amostragem explícita. O sintetizador normaliza sample peak; isso não equivale a LUFS nem true peak. Evite normalização automática que apague intenção dinâmica.

## Envelopes, filtros e eventos

Envelope descreve ataque, decay, sustain e release; whooshes podem usar curva de energia em sino ou assimétrica; impactos geralmente têm ataque curto e cauda material-dependente. Filtros low-pass/high-pass/band-pass ajudam a caracterizar peso e material, mas ressonâncias precisam de Q controlado. Analise energia por janela e limiar para localizar silêncio ou picos; verifique manualmente, pois música sustentada e fala suave invalidam detecção ingênua.

## Mixagem, loudness e clipping

Meça loudness integrado, loudness range, sample peak e true peak. True peak estima pico entre amostras e pode superar o máximo sample peak. `ffmpeg -af ebur128=peak=true` reporta M/S/I/LRA e true peak na versão instalada; verifique resultados do render depois da codificação. Um nível de destino não é universal: broadcast, streaming, trailer, instalação e produto têm especificações distintas. EBU R128 -23 LUFS é referência de broadcast, não recomendação para qualquer mídia.

Ouça em fones, alto-falante pequeno e mono quando aplicável. Confira mascaramento de voz, caudas cortadas, ruído, fase, panning e o balanço entre transientes. Legendas/captions e alternativa sem áudio podem ser relevantes para acessibilidade.
