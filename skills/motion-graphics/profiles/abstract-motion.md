# Abstract motion

Perfil em que forma, cor, espaço, ritmo e transformação são o conteúdo principal, sem exigir representação literal. A abstração ainda comunica por peso, direção, repetição, contraste, escala, textura e relações perceptuais.

## Gramática visual

Defina vocabulário de formas, relações e operações: expansão, contração, atração, ruptura, rotação, multiplicação, transformação e repouso. Estabeleça regras de repetição e exceção. A ausência de objeto figurativo não elimina intenção nem hierarquia.

## Características temporais

Use pulsações, loops, aceleração, suspensão, instabilidade e mudanças de densidade como material rítmico. Delimite ciclos e transições para que repetições se sustentem. Rupturas temporais devem ser contrastes deliberados, não falhas de interpolação.

## Técnicas recomendadas

Animação vetorial, shape morphing, campos procedurais, partículas, feedback visual, simulação, composição em camadas, ruído determinístico, paletas controladas e som generativo sincronizado. Registre seed e parâmetros para reproduzir resultados.

## Composição

Defina âncoras visuais e áreas de densidade. Teste balanceamento, figura/fundo, bordas, escala e persistência em crop. Variação procedural precisa manter limites e coerência de intenção; a aleatoriedade não deve apagar estrutura necessária.

## Usos adequados

Visualização musical, identidades abstratas, fundos, arte generativa, experimentos audiovisuais, interlúdios, transições e peças em que sensação ou energia é a mensagem.

## Antipadrões

- Aleatoriedade sem controle, repetição visual sem desenvolvimento ou movimento constante sem repouso.
- Formas rápidas que produzem flashes involuntários.
- Complexidade que torna difícil identificar o foco em qualquer momento.
- Parâmetros não registrados em resultados que precisam ser reproduzidos.

## Pontos de referência

- [Processing — Reference](https://processing.org/reference/) para desenho e animação procedural.
- [openFrameworks — Documentation](https://openframeworks.cc/documentation/) para sistemas audiovisuais criativos.
- [TouchDesigner Documentation](https://docs.derivative.ca/) para redes visuais interativas e composição em tempo real.

## Critérios de QA do perfil

Valide seed e determinismo; avalie loops, transientes e cortes; inspecione contraste em escala e no quadro menor; verifique risco de flash e aliasing; compare reprodução em hardware de referência; confirme que os parâmetros entregues reproduzem o render e que o movimento mantém foco ao longo do tempo.

## Considerações de acessibilidade

Ofereça versão estática ou menos intensa quando aplicável. Controle flicker, strobe, alto contraste pulsante, movimento periférico e flashes; considere sensibilidade a som. Não esconda informação funcional em animação abstrata e permita pausa em superfícies interativas.
