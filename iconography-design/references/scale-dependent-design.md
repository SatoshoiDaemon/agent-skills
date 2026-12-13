# Design dependente de escala

Defina as dimensões efetivas antes de decidir a quantidade de detalhe. Verifique tamanhos como 12, 16, 20, 24, 32, 48, 64, 96, 128 e 256 px apenas quando forem relevantes para o uso. Emoji em mensagens, ícone de toolbar e símbolo de inventário têm limites e tempos de leitura diferentes.

## O que muda ao reduzir

- Gaps fecham por stroke, antialiasing e contraste insuficiente.
- Raios, pontos e linhas finas ficam irregulares ou desaparecem.
- Muitas partes próximas viram uma massa escura ou clara.
- Detalhes no interior deixam de sustentar reconhecimento; a silhueta pode dominar.
- Contorno e preenchimento alteram densidade e peso aparente.

Renderize no tamanho CSS alvo e considere device pixel ratio; pixels físicos adicionais não garantem que o desenho funcione em tamanho natural. Inspecione a cópia final, não apenas o canvas ampliado.

## Escolher uma estratégia

1. **Escalar o master** quando a forma continua legível e a integração espera uma única fonte.
2. **Simplificar em breakpoint definido** quando remover detalhes preserva a intenção principal.
3. **Criar optical sizes** quando espessura, margens, aberturas ou proporções precisam de correção perceptual.
4. **Aumentar suporte ou usar rótulo** quando reduzir ainda mais mudaria a forma ou deixaria a função ambígua.
5. **Restringir os tamanhos suportados** quando o asset é expressivo ou ilustrativo e não se destina a um uso minúsculo.

Compare variantes lado a lado em contexto real e mantenha nomes e manifestos que deixem clara a escala-alvo. Um token de size não implica que todos os membros precisem da mesma largura visual. Registre a menor dimensão testada e a exceção mais importante no spec da família.
