# Movimento procedural

## Modelo e reprodução

Declare coordenadas, unidades, convenção temporal, seed, integrador, substeps e condição inicial. Movimento determinístico é útil para reprodução, comparação e render offline; ruído sem seed ou tempo de parede impede comparação confiável. Use tempo lógico e delta explícito. Ao retomar simulação após janela suspensa, escolha se atualiza elapsed real, limita `dt` ou reinicia; cada escolha altera física percebida.

## Simulação

Spring, amortecimento, mola, gravidade, constraints, campos de força, steering, IK, oscilação e rig são modelos diferentes. Valide estabilidade com passos temporais distintos, limites de velocidade e condições extremas. Uma física plausível não é automaticamente uma boa escolha estética: afinação pode deliberadamente exagerar ou estilizar.

## Partículas e ruído

Planeje densidade, emissão, lifespan, mistura, espaço ocupado e limite de partículas antes do acabamento. Pooling e batching podem reduzir alocação/custo de submissão, mas devem ser perfilados. Ruído pode variar posição, escala, cor, atraso e trajetória; limite amplitudes para proteger silhueta, texto e leitura de ação. Defina resposta a movimento reduzido.

## Ferramenta

`motionkit spring` simula a equação massa-mola-amortecedor com Euler semi-implícito e parâmetros reproduzíveis. O resultado é uma simulação com hipóteses idealizadas; não representa o motor, display ou hardware real. `labs/motion-lab.html` oferece comparação de easing, spring, timing, stagger, trajetórias e taxa de quadros em preview Canvas.
