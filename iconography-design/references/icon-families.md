# Famílias e gramática visual

Uma família compartilha relações observáveis, não uma forma repetida mecanicamente. A gramática deve permitir que outra pessoa crie um membro coerente e que o público ainda distinga os significados.

## Ler uma família existente

1. Reúna vários membros representativos, estados, pesos, tamanhos e outliers; compare-os no mesmo canvas e escala.
2. Anote separadamente observações e inferências. Um único arquivo ou uma coincidência repetida não prova uma regra de design.
3. Registre canvas, safe area, ocupação, keylines, traço, terminais, junções, raios, ângulos, curvas, perspectiva, paleta, luz, textura e densidade conforme a família pedir.
4. Identifique a semântica: metáforas recorrentes, modificadores, códigos de cor, contêineres, direções, badges e diferenças importantes entre itens próximos.
5. Declare invariantes, variantes permitidas, exceções e as evidências que sustentam a interpretação.

## Especificar uma nova família

Use `assets/templates/family-spec.example.json` como formato declarativo simples. Inclua, conforme necessário:

- finalidade, canal de uso, público, tamanho e categoria;
- canvas, área ocupada, grade/keylines, pesos, junções e paleta nomeada;
- silhueta, perspectiva, nível de abstração, luz, ornamentos e densidade;
- convenções e distinções semânticas entre vizinhos;
- variáveis, estados, formatos, optical sizes e exceções justificadas;
- membro, conceito, tags de busca, rótulo acessível e caminho do arquivo.

Automatize apenas tokens explícitos e propriedades mensuráveis. Não preencha campos só para produzir números. Deixe claro se o spec descreve requisito, convenção observada ou preferência.

## Revisar e ampliar

Gere comparações com membros no mesmo tamanho, fundo e escala. Examine consistência de peso, densidade, construção e semântica, além de identificação isolada. Uma exceção é válida quando atende necessidade real e mantém a família reconhecível; registre o motivo. Não normalize uma diferença intencional só para fazer o relatório passar.
