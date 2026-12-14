# Procedural motion

Perfil em que movimento e variação são definidos por funções, regras, sistemas, dados ou simulações, em vez de serem desenhados apenas como keyframes fixos. Procedural não implica aleatório nem necessidade de GPU: regras simples e determinísticas podem ser suficientes.

## Gramática visual

Defina variáveis, restrições, distribuição, relações entre entidades e objetivos visuais. Separe parâmetros de direção de arte de parâmetros de simulação. A regra deve produzir uma família de resultados coerente e permitir a fixação de estados importantes.

## Características temporais

Declare relógio e unidade temporal; amostre estado por frame/timestamp, não pelo número de chamadas. Use seed explícita para aleatoriedade reprodutível. Se a simulação depender de estado anterior, defina checkpoint, passo e política para seek frio e avaliação fora de ordem. Documente substeps e interpolação.

## Técnicas recomendadas

Funções paramétricas, ruído com seed, sistemas de partículas, restrições, campos, agentes, simulações físicas, geração geométrica, animação orientada a dados e blends por estado. Faça versão determinística para testes; exponha controles com limites; registre configuração, versão do código e precisão necessária.

## Composição

Defina limites visuais e densidade para casos extremos, número de entidades, contraste e silhueta. Sistemas globais podem reduzir a legibilidade local; use camadas ou grupos com hierarquia. Construa fallback visual quando resolução ou orçamento de computação diminuir.

## Usos adequados

Partículas, fundos, visualização de dados, motion systems extensíveis, simulações, efeitos de jogo, identidades generativas, sequências em lote e animações que precisam de muitas variações consistentes.

## Antipadrões

- Aleatoriedade sem seed em produção ou testes.
- Integrar o estado só por frame delta e assumir que preview, seek e render são equivalentes.
- Não validar parâmetros extremos, estabilidade numérica, memória ou custo por frame.
- Confiar em simulação não determinística para conteúdo que exige reprodutibilidade.
- Usar proceduralidade para evitar definir intenção, composição ou critérios de parada.

## Pontos de referência

- [Processing — Reference](https://processing.org/reference/) para desenho e animação computacional.
- [p5.js — Reference](https://p5js.org/reference/) para práticas de desenho e interação procedural.
- [Blender Manual — Geometry Nodes](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html) como referência de nós e geração procedural 3D.
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html) para considerar renderização e codificação determinísticas no pipeline de mídia.

## Critérios de QA do perfil

Renderize frames em ordem crescente, aleatória e seek frio; compare hashes ou tolerâncias visuais adequadas; fixe seed e clock; valide extremos e ausência de parâmetros; teste troca de resolução/FPS e desempenho; confira checkpoints, memória e cancelamento; gere evidência de versão, configuração e dependências.

## Considerações de acessibilidade

Limite flashes, densidade, movimento periférico e variação imprevisível. Para interatividade, permita pausar, reduzir intensidade e manter acesso ao conteúdo com movimento desligado. Não use saída aleatória como único sinal de status ou seleção.
