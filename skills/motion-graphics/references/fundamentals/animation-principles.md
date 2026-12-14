# Princípios de animação: repertório para decisões

Os doze princípios popularizados por Frank Thomas e Ollie Johnston surgiram de animação de personagens. John Lasseter descreveu a aplicação deles a animação por computador. Use-os como vocabulário para construir leitura, intenção e comportamento. Não são leis universais: um gráfico, uma transição de UI e um plano abstrato podem deliberadamente dispensar squash, antecipação ou follow-through.

## 1. Squash and stretch

Deformar o volume em torno de uma massa aparente pode comunicar impacto, elasticidade ou mudança de velocidade. Preserve volume quando a forma representar um objeto rígido; use escala não uniforme, malha deformável ou uma troca de pose conforme o meio. Em tipografia e logos, o overshoot geométrico pode danificar reconhecimento e marca.

## 2. Anticipation

Uma preparação desloca atenção e torna a ação seguinte previsível: um breve recuo antes de avançar, uma pausa antes de uma queda, ou uma pré-indicação visual antes de navegação. A preparação deve ser mais curta que a ação principal quando a intenção é rapidez; pode ser longa quando suspense é o objetivo. Não atrase uma resposta de interface necessária.

## 3. Staging

Organize pose, contraste, escala, posição e tempo para que a ação ou informação principal seja lida primeiro. Staging é testado no quadro, na sequência e no contexto final de visualização. Uma cena com movimento forte em muitas camadas pode ter staging fraco mesmo que cada camada seja bem animada.

## 4. Straight ahead e pose-to-pose

Straight ahead constrói o movimento sequencialmente e favorece espontaneidade; pose-to-pose define estados-chave e relações temporais antes de preencher intervalos. Motion graphics costuma combinar: registre keyframes e beats para estrutura, depois use simulação, proceduralidade ou desenho quadro a quadro onde isso melhora o gesto. Para render paralelo, a avaliação por pose/frame deve ser determinística.

## 5. Follow-through

Partes flexíveis ou secundárias continuam após o corpo principal parar. Relacione atraso, amplitude e duração à massa, material e escala percebidos. Um atraso arbitrário faz o objeto parecer frouxo; atraso zero faz tecido, cabelo, correntes e papéis parecerem rígidos.

## 6. Overlapping action

Partes diferentes iniciam ou terminam em tempos distintos. Isso separa ações e evita que tudo se mova como um bloco. A sobreposição pode ocorrer entre membros, camadas, caracteres, câmera e som; não deve comprometer uma leitura que exija sincronização exata.

## 7. Slow in and slow out

Distribuir quadros com mais amostras perto do repouso e menos durante a passagem rápida produz aceleração e desaceleração. Pense em curva de posição e sua derivada de velocidade, não apenas no nome da função. Uma easing não corrige uma distância ou duração mal dimensionada. Para gráficos de dados, easing pode distorcer a interpretação de uma variável: considere interpolação linear ou passos explícitos.

## 8. Arcs

Movimentos de membros, objetos arremessados e câmeras frequentemente seguem arcos. Uma trajetória em arco dá continuidade e sugere forças; trajetórias retas são apropriadas para tradução mecânica, alinhamento e interfaces. Verifique o caminho da silhueta, não só o ponto de origem.

## 9. Secondary action

Uma ação menor sustenta a primária: um indicador vibra no contato, uma sombra acompanha uma queda, um som de tecido acompanha o manuseio. Ela deve reforçar e não disputar a hierarquia. Movimento decorativo também pode ser intencional se servir à linguagem visual.

## 10. Timing

Timing define duração, espaçamento, pausas e ordem. O mesmo deslocamento em 6, 12 ou 48 frames sugere pesos e intenções diferentes. Faça uma versão em silhueta ou sem detalhes para avaliar o ritmo; marque beats em frames na taxa de entrega e depois traduza para qualquer relógio de render.

## 11. Exaggeration

Amplifique uma característica para tornar intenção legível em tamanho, distância ou velocidade de exibição. Exagero adequado a jogo arcade pode parecer inadequado a uma ferramenta financeira; exaggeration está subordinado ao contexto e pode ser reduzido por preferências de acessibilidade.

## 12. Appeal

Appeal é clareza, ritmo e caráter visual que mantêm atenção, não sinônimo de fofura ou simetria. Em interfaces, pode vir de uma resposta precisa; numa colagem, de materialidade; numa marca, de uma assinatura reconhecível. Avalie em relação ao briefing, público e uso, não por uma escala estética universal.

## Extensões úteis

- **Solid drawing / forma legível:** preserve volume, eixo, silhueta e orientação ao atravessar poses e perspectivas.
- **Weight / massa:** conecte aceleração, contato, deformação, som, sombra e deslocamento do ambiente.
- **Clarity / legibilidade:** reduza concorrência de movimento durante leitura ou decisões críticas.
- **Continuity:** mantenha âncoras, vetores e relações espaciais quando isso ajuda a compreender uma mudança.

### Revisão rápida

Descreva a intenção de cada ação; localize antecipação, ação, contato, overshoot e settle quando existirem; compare curvas e distâncias; confira áreas de repouso e concorrência visual. Documente princípios deliberadamente omitidos quando forem relevantes. Fontes e escopo em [`../sources.md`](../sources.md).
