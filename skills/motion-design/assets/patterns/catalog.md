# Catálogo de padrões

Padrão é uma opção contextual que ajuda a resolver um problema recorrente. A presença no catálogo não o torna obrigatório.

## Purposeful motion

**Contexto:** escolha se o elemento comunica estado, hierarquia, identidade, causalidade, narrativa ou expressão estética. **Exemplo:** um botão confirma imediatamente a pressão e a ação atualiza o estado. **Benefícios:** intenção rastreável e revisão mais focada. **Custos/trade-offs:** escrever intenção não prova sucesso visual; uma ação pode ter mais de uma intenção. **Aplicação:** registre intenção no briefing/timeline. **Avaliação:** compare com solução estática e peça para alguém explicar o que mudou.

## Spatial continuity

**Contexto:** estados compartilham localização ou relação de conteúdo. **Exemplo:** um card expande preservando o item de origem. **Benefícios:** continuidade e orientação. **Custos/trade-offs:** movimento pode atrasar acesso e competir com conteúdo; geometria e foco precisam acompanhar. **Aplicação:** mantenha poucos elementos focais e tenha fallback. **Avaliação:** teste entrada, saída, foco, tamanho de viewport e navegação rápida.

## Shared-element transitions

**Contexto:** o mesmo item persiste entre vistas. **Exemplo:** miniatura cresce para imagem de detalhe. **Benefícios:** preserva identidade. **Custos/trade-offs:** duplicação/oclusão temporária e suporte de API/renderer. **Aplicação:** atribua id estável, política de crop e cancelamento. **Avaliação:** veja frames intermediários, retorno, back/forward e carregamento lento.

## Interruptible animations

**Contexto:** input pode mudar durante a transição. **Exemplo:** submenu fecha pela trajetória atual ao receber nova navegação. **Benefícios:** resposta sem bloqueio e continuidade. **Custos/trade-offs:** estado concorrente e callback desatualizado. **Aplicação:** defina cancelamento, retarget ou reversal; dados semânticos não dependem de callback visual. **Avaliação:** acione repetidamente em início/meio/fim e confirme estado/foco.

## Progressive disclosure

**Contexto:** informação aparece sob demanda. **Exemplo:** painel abre para revelar controles adicionais. **Benefícios:** reforça relação entre gesto e conteúdo. **Custos/trade-offs:** animação de altura pode causar reflow, reordenar leitura ou esconder foco. **Aplicação:** preserve ordem e posição e permita abertura imediata. **Avaliação:** teclado, screen reader, reduced motion, zoom e conteúdo variável.

## Coordinated stagger

**Contexto:** grupo de elementos deve aparecer em sequência. **Exemplo:** lista de resultados revela primeiro o item ativo e depois os demais. **Benefícios:** agrupamento ou hierarquia temporal. **Custos/trade-offs:** atraso acumulado, aparência de lentidão e ruído. **Aplicação:** escalone apenas o necessário, revele o conteúdo funcional cedo. **Avaliação:** compare simultâneo, sequência completa e corte por interrupção.

## Spring-based interaction

**Contexto:** movimento acompanha input contínuo e precisa de resposta física/expressiva adaptativa. **Exemplo:** objeto arrastado assenta ao ser solto. **Benefícios:** retargeting pode manter continuidade e velocidade. **Custos/trade-offs:** afinação pode oscilar, divergir ou inconsistente em diferentes fps; curva fixa é mais previsível. **Aplicação:** fixe massa/stiffness/damping e um fallback. **Avaliação:** retarget durante deslocamento e simule taxa de quadros diferente.

## Consistent motion tokens

**Contexto:** uma família precisa compartilhar comportamento reconhecível. **Exemplo:** entradas de conteúdo usam easing e intensidade relacionados. **Benefícios:** eficiência e previsibilidade. **Custos/trade-offs:** token único pode nivelar diferenças de urgência/narrativa. **Aplicação:** tokens nomeados por papel, exceções registradas. **Avaliação:** compare várias instâncias em contextos, não só JSON.

## Anticipatory feedback

**Contexto:** intenção precisa de confirmação antes de conclusão. **Exemplo:** botão armado responde no press e apresenta sucesso depois do servidor. **Benefícios:** feedback rápido e causalidade legível. **Custos/trade-offs:** confirmação otimista pode parecer promessa falsa. **Aplicação:** diferencie estado pendente, sucesso e erro. **Avaliação:** latência, falha e cancelamento reais.

## Seamless loops

**Contexto:** movimento precisa se repetir sem corte perceptível. **Exemplo:** textura procedural retorna a estado compatível no fim. **Benefícios:** duração controlada e continuidade. **Custos/trade-offs:** repetição pode chamar atenção ou causar desconforto. **Aplicação:** alinhe extremos de posição, velocidade e, se necessário, aceleração; veja repetição por vários ciclos. **Avaliação:** compare costura e fase, não só valores endpoint.

## Reduced-motion alternative

**Contexto:** movimento espacial não é essencial para o resultado. **Exemplo:** deslocamento decorativo vira troca imediata de contorno. **Benefícios:** reduz exposição mantendo significado. **Custos/trade-offs:** substituição pode remover contexto se aplicada globalmente sem intenção. **Aplicação:** declarar alternativa por finalidade. **Avaliação:** validar estado, informação e controle em ambas as variantes.
