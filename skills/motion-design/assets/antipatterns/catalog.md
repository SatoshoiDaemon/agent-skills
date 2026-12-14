# Catálogo de antipadrões

Um alerta não declara que toda ocorrência é um erro. Analise intenção, audiência, meio, tolerância e alternativa.

## Excessive / gratuitous animation

**Contexto:** muita ação sem hierarquia, ou repetida sem informação/expressão. **Exemplo:** cada componente se move independentemente ao entrar. **Benefício/custo/trade-off:** exuberância pode ser desejada; ruído disputa atenção, tempo e custo. **Aplicação:** reordene por protagonismo e corte as ações que não ajudam. **Avaliação:** assistir sem áudio, pausar em quadro intermediário e comparar com still.

## Layout thrashing

**Contexto:** leitura/escrita de layout repetida em ciclo. **Exemplo:** medir bounding box e mudar width em cada frame. **Benefícios e custos:** pode ser uma solução deliberada de tipografia/geom, mas pode provocar recálculo repetido. **Aplicação:** agrupe leituras/escritas, pré-calcule posições ou anime transform quando sentido e perfil permitem. **Avaliação:** trace o pipeline; não deduza custo apenas do nome da propriedade.

## Inconsistent easing

**Contexto:** movimentos da mesma família têm aceleração sem razão. **Exemplo:** entradas paralelas usam easing opostos e timing sem relação. **Benefícios e custos:** variação pode codificar caráter; inconsistência acidental confunde sistema. **Aplicação:** compare motion token por finalidade. **Avaliação:** reveja as animações lado a lado e registre exceções.

## Excessive screen shake

**Contexto:** câmera/UI se desloca repetidamente ou afeta todo o quadro. **Exemplo:** trepidação persiste em cada impacto. **Benefícios/custos:** comunica força, mas pode ofuscar alvo/HUD e causar desconforto. **Aplicação:** reserve para acentos, separe HUD e ofereça controles. **Avaliação:** veja opção reduzida e captura sem shake; confira leitura e eventos competitivos.

## Uninterruptible / blocking transitions

**Contexto:** input fica bloqueado até animação terminar. **Exemplo:** modal leva 800 ms para fechar sem poder cancelar. **Benefícios/custos:** lock pode proteger uma ação transacional, mas degrada resposta de entrada ordinária. **Aplicação:** bloqueie só o que precisa de consistência; mantenha feedback de input e política de redução. **Avaliação:** acione eventos concorrentes, teclado e navegação.

## Frame-dependent motion

**Contexto:** deslocamento por quadro ao invés de tempo lógico/dt. **Exemplo:** `x += 5` em callback por frame. **Benefícios/custos:** simples em taxa travada; velocidade varia com refresh, perda de frames e suspensão. **Aplicação:** use delta de tempo, timeline absoluta ou tick definido com interpolação. **Avaliação:** compare 24/30/60/120 fps e tabs retomadas.

## Animation-induced layout shift

**Contexto:** movimento altera layout de conteúdo que não deveria refluír. **Exemplo:** uma legenda empurra todo o painel ao entrar. **Benefícios/custos:** mudança de tamanho pode comunicar expansão real; salto acidental desloca foco e compreensão. **Aplicação:** reserve espaço ou use estratégia de layout deliberada. **Avaliação:** compare ancoragem, scroll, foco e conteúdo variável.

## Excessive visual noise

**Contexto:** partículas, overlays, textura e transições concorrentes. **Exemplo:** confete cobre estado final e label de recompensa. **Benefícios/custos:** densidade pode ser assinatura; o ruído reduz informação útil. **Aplicação:** defina planos e área protegida de leitura. **Avaliação:** inspecione reduzido, stills e resolução pequena.

## Accessibility-breaking motion

**Contexto:** movimento automático sem controle, flashes ou transições sem alternativa. **Exemplo:** fundo infinito distrai conteúdo e não pode pausar. **Benefícios/custos:** loop pode expressar identidade; a ausência de controle exclui pessoas e viola requisitos em alguns contextos. **Aplicação:** pausa/ocultação, reduced variant, teclado e alternativa adequada. **Avaliação:** teste preferências da plataforma, controle manual e critérios WCAG aplicáveis; heurística não certifica conformidade.

## Non-seamless loop

**Contexto:** frame final salta para o início ou velocidade muda bruscamente. **Exemplo:** camada para no fim de um ciclo e retorna vários pixels. **Benefícios/custos:** loop evidente pode ser uma batida intencional; falha de continuidade distrai quando o objetivo é seamless. **Aplicação:** alinhe posição e tangentes ou use ping-pong/fade. **Avaliação:** reveja vários ciclos em velocidade normal.

## Motion used for hidden state

**Contexto:** status só pode ser descoberto se a pessoa notar o movimento. **Exemplo:** erro marcado por um flash de cor/posição sem texto ou foco. **Benefícios/custos:** acento pode elevar percepção; sozinho falha leitores, cor, visão reduzida e atenção dividida. **Aplicação:** mantenha semântica e feedback persistentes. **Avaliação:** navegue sem ver animação ou som.
