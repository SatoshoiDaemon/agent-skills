# Game motion

Jogo combina estado em tempo real, controle, efeito audiovisual e restrições de frame pacing. Diferencie sinal funcional (alvo, dano, interação, cooldown, raridade, progressão) de efeito expressivo (impact frame, hitstop, partículas, câmera). O segundo pode reforçar o primeiro, mas não ocultá-lo.

## Sistemas de interface

HUD, menus, inventários, seleção de personagens, progress bars, recompensas e estados de vitória/derrota devem preservar posição, leitura e prioridade durante mudança de cena. Use movimento para apontar uma mudança ou recompensar ação; não esconda informação competitiva atrás de animações não interrompíveis. Controle focus/selection e navegação por teclado/gamepad nas transições.

## Feedback de ação

Hit flash, impact frame, hitstop, knockback, indicador de dano, tela trepidante e partículas podem comunicar contato, peso ou raridade. Afine por tipo de ação e escala. Considere opções para reduzir shake, flashes, movimento de câmera e intensidade de partículas. Confirme que feedback para eventos essenciais continua presente na alternativa reduzida. Para jogo competitivo, prioridade e latência de leitura podem importar mais que continuidade cinematográfica.

## Screen shake e legibilidade

Shake é sinal de energia, não confirmação suficiente de dano. Evite alterar o referencial do HUD essencial; se a câmera mexe, mantenha texto e retícula firmes quando sua função exige. Reduza amplitudes, duração e componente rotacional quando configurado. Shake constante perde contraste e pode prejudicar mira, equilíbrio ou captura de gameplay.

## Orçamento

Meça no hardware e cena alvo, incluindo picos, overdraw, transparência, draw calls, resolução de render e partículas simultâneas. Aumentar frame rate não corrige um pico de GPU; reduzir partículas pode alterar direção de arte, então negocie LOD e densidade. Em jogos fixos, a integração lógica pode usar tick definido; apresentação deve lidar com taxas variáveis e sincronização da engine.
