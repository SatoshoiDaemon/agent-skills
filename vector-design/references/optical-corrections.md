# Correções ópticas

Geometria matemática igual não garante aparência igual. Correções ópticas compensam a forma como contorno, área, contraste, vizinhança e orientação afetam a percepção. Aplique-as por comparação no contexto renderizado e preserve os valores geométricos originais quando eles forem importantes para manter a família editável.

## Situações recorrentes

- **Overshoot:** círculos ou pontas podem parecer menores que lados planos alinhados. Permita que ultrapassem uma linha-base quando a comparação visual pedir; a quantidade muda com a forma, a espessura e o tamanho.
- **Centralização:** uma forma inclinada ou irregular pode parecer fora do centro apesar de o bounding box coincidir. Compare margens e massa visual, depois ajuste sem ocultar o critério.
- **Tamanho aparente:** círculo, quadrado e triângulo com a mesma altura costumam ter pesos percebidos diferentes. Em coleções, compare no mesmo papel e peso pretendido, não apenas pela caixa externa.
- **Irradiação:** elementos claros em fundo escuro podem parecer mais espessos que elementos escuros em fundo claro. Compare versões lado a lado e ajuste traço ou escala apenas se isso trouxer equilíbrio real.
- **Tangência e junções:** contatos quase tangentes podem formar nós, pontas ou lacunas ópticas. Sobreposição intencional, continuidade de tangente ou separação clara costuma ler melhor; a escolha depende do conceito.
- **Transição de curvatura:** uma linha que encontra imediatamente um arco circular pode parecer comprimida. Ajuste handles ou use uma transição mais gradual quando a peça pedir suavidade; mantenha a junção abrupta se ela comunicar estrutura.
- **Contraste de espessura:** horizontais, verticais, diagonais e curvas podem parecer desiguais apesar do mesmo valor. Corrija só depois de comparar peso e reprodução no tamanho de uso.

## Como corrigir sem perder consistência

1. Renderize a forma atual ao lado da alternativa proposta, no mesmo fundo e escala.
2. Identifique a discrepância observável, não apenas “parece errado”.
3. Altere uma variável por vez: extensão, posição, largura, handle ou intervalo.
4. Verifique a correção em outros tamanhos e variantes relevantes.
5. Registre exceções que afetem componentes repetidos da família.

Não arredonde todas as pontas, engrosse todos os elementos invertidos ou centralize tudo geometricamente por padrão. As regras são sinais para olhar, não substitutos para julgamento.
