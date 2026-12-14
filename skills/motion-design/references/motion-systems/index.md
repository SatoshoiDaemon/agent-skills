# Sistemas de movimento

Um sistema de movimento descreve intenção, relações temporais e exceções, não apenas tabela de milissegundos. Registre tokens por propósito (resposta, transição, entrada, ênfase, identidade), contexto e intensidade. Tokens com nomes apenas numéricos como `fast` podem não descrever papel nem acessibilidade.

## Conteúdo mínimo

- Duração e forma de easing por intenção, com unidade e intervalos apropriados a contexto.
- Escala de distância/transformação e comportamento de entrada/saída.
- Regras de sequência/stagger, overlap e pause.
- Variante reduzida, interrompida e estática.
- Propriedades aprovadas por ambiente e restrições de layout/performance.
- Componentes/famílias que usam o token e exceções com motivo.

## Consistência sem rigidez

Uma família pode compartilhar curva e lógica sem todos os membros durarem igual. Interação urgente, payoff de jogo, assinatura cinematográfica e transição de conteúdo têm prioridades distintas. Teste tokens com exemplos reais e contraprovas; métricas só verificam valores explicitamente declarados. Não avalie coerência sem observar os resultados em movimento.

Veja `assets/motion-tokens/interface.json` e `assets/motion-tokens/editorial.json` como exemplos de partida, não valores normativos. `motionkit tokens` gera CSS/JSON e reporta os parâmetros utilizados.
