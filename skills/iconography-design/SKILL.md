---
name: iconography-design
description: Projete, avalie, refine e entregue ícones funcionais e semânticos, sistemas iconográficos, símbolos de jogos e emojis personalizados. Use quando reconhecimento, comunicação visual compacta, expressão ou coerência de uma família forem centrais; para ilustração vetorial sem esse foco, use uma skill de design vetorial.
license: MIT
metadata:
  version: "0.1.0"
---

# Iconography Design

Ajude a comunicar ações, conceitos, estados, emoções e identidades por meio de símbolos visuais compactos. Trate SVG, fonte, canvas ou raster como meios de entrega; comece pelo significado, pelo público e pela situação real de uso. Responda no idioma do usuário. A skill é independente de framework, editor, plataforma e provedor de IA; não exige `vector-design`.

## Escolha o modo

Atenda criação, crítica, correção, adaptação por escala, integração, extensão de uma coleção ou criação de uma família. Classifique o problema antes de desenhar:

- **Funcional:** controles, navegação, ações, ferramentas e feedback. Familiaridade e reconhecimento rápido costumam importar mais que originalidade.
- **Semântico:** conceitos, categorias, objetos, relações e processos. Use pistas reconhecíveis; símbolos novos podem exigir contexto, texto ou aprendizagem.
- **Jogo:** habilidades, efeitos, recursos, equipamentos, estados e facções. Combine identidade temática com discriminação rápida em HUDs e inventários.
- **Emoji ou reação:** rosto, gesto, personagem, objeto ou emoção. Expressividade, personalidade e continuidade da família podem ser mais importantes que geometria rígida.

Não force uma estética ou um grid universal. A mesma forma pode ser literal, convencional, abstrata ou expressiva; escolha pelo significado, contexto, público e restrições. Uma imagem de referência serve para estudar decisões e convenções, não concede direito de copiá-la.

## Fluxo adaptativo

1. **Entenda o briefing.** Identifique conceito ou intenção, ação que a pessoa precisa realizar, público, contexto, tamanho efetivo, estado, fundo, família existente, plataforma e entrega. Use o contexto disponível; pergunte somente pelo dado ausente que mudaria a solução.
2. **Confira convenções e referências.** Pesquise como públicos e sistemas próximos representam o conceito. Verifique semelhanças que causariam confusão, diferenças culturais e termos de uso. Consulte a biblioteca local com `python3 scripts/search_library.py --help` e leia `library/README.md` antes de reutilizar qualquer arquivo.
3. **Defina a prioridade semântica.** Escreva em uma frase o que deve ser reconhecido primeiro e o que deve ser distinguido dos vizinhos. Para controles convencionais, preserve pistas familiares. Para símbolos de identidade ou habilidades, procure originalidade que ainda sustente a leitura pretendida.
4. **Conceitue e construa.** Explore silhueta, metáfora, composição e espaço negativo. Considere alternativas conceitualmente distintas se isso ajudar a resolver ambiguidade; evite variações cosméticas disfarçadas de conceitos. Escolha grid, keylines, traço, preenchimento e detalhes conforme a família e a escala.
5. **Leia ou defina a gramática visual.** Para uma família existente, compare vários membros, estados, exceções e tamanhos. Para uma família nova, registre invariantes, variações permitidas e exceções em `assets/templates/family-spec.example.json`.
6. **Renderize no uso real.** Veja o arquivo renderizado, nos tamanhos efetivos e em fundos pertinentes. Simule controles, listas, mensagens, seletores ou HUDs quando fizerem parte do pedido. Uma ampliação não substitui a inspeção em tamanho natural.
7. **Audite, refine e valide.** Separe falhas estruturais, estimativas heurísticas e julgamentos visuais. Confira intenção, reconhecimento, distinção, expressão, consistência, integração e segurança técnica. Corrija primeiro o problema mais importante sustentado por evidência e repita as verificações afetadas.
8. **Entregue para o contexto.** Inclua fontes editáveis, variantes, previews, especificação, manifestos, nomes acessíveis e notas de integração quando necessários. Informe o que foi efetivamente renderizado ou testado e registre limitações materiais.

## Decisões que mudam a solução

- Diferencie **familiaridade**, **legibilidade**, **reconhecimento**, **expressividade** e **qualidade estética**. Uma forma pode ser bonita e ambígua, reconhecível e sem personalidade, ou legível apenas com um rótulo.
- Avalie silhueta e figura/fundo antes de adicionar detalhe. Verifique se espaço negativo sobrevive ao menor tamanho requerido; simplifique, aumente o suporte ou faça uma variante quando escalar geometricamente não preservar a leitura.
- Não use cor como único indicador de tipo, estado, raridade, seleção ou emoção. Combine cor com forma, padrão, posição, rótulo ou outro sinal adequado ao uso.
- Separe ícone visual de área interativa. Integre nome acessível e foco no componente hospedeiro; um `title` em SVG não substitui automaticamente o nome acessível do controle.
- Trate expressões próximas como decisões de comunicação. Olhos, sobrancelhas, boca, direção do olhar, inclinação e postura devem mudar de modo deliberado. Não mude o personagem sem motivo ao variar a emoção.
- Não trate um asset gráfico de reação como um caractere Unicode. O Unicode define códigos e sequências; o desenho exibido varia entre fontes e plataformas. Um emoji personalizado pode ser um asset independente sem significado universal padronizado.
- Use métricas e auditorias como evidência limitada. Proximidade geométrica não prova equivalência semântica; distância geométrica não prova distinção perceptual.
- Preserve a licença de cada coleção de referência separada da licença da skill. Nunca converta atribuição, share-alike, restrições de marca ou termos por arquivo em uma licença genérica.

## Ferramentas locais

Os scripts funcionam offline com Python 3 e biblioteca padrão. Renderização e comparação de silhuetas exigem um backend SVG local, como `rsvg-convert`. Execute a partir desta pasta:

```sh
python3 scripts/search_library.py --query "warning" --format paths
python3 scripts/search_library.py --concept heart --gallery /tmp/icons.html
python3 scripts/svg_audit.py assets/examples/functional-family/home.svg --json
python3 scripts/family_report.py assets/examples/functional-family/family-spec.json
python3 scripts/render_family.py assets/examples/functional-family --out-dir /tmp/icon-previews
python3 scripts/similarity_report.py assets/examples/game-ability-family --threshold 0.8
python3 -m unittest discover -s tests -v
```

`search_library.py` filtra conceitos, nomes, funções, contextos, famílias, estilos, variantes, categorias, emoções e licenças. `svg_audit.py` valida estrutura e relata medidas aproximadas; `family_report.py` compara somente propriedades declaradas ou observáveis; `render_family.py` gera previews multiescala, folhas de contato e um cenário simples de uso; `similarity_report.py` ordena pares por semelhança aproximada da máscara alfa. Nenhuma dessas ferramentas certifica semântica, estética, segurança completa de SVG ou conformidade entre todos os renderizadores. Leia `references/tooling.md` para opções, dependências e limites.

## Conhecimento sob demanda

Carregue somente as referências pertinentes à tarefa:

- Semiótica e familiaridade cultural: `references/visual-semiotics.md`.
- Reconhecimento, silhueta e atenção: `references/visual-perception.md`.
- Grid, keylines, geometria e escala: `references/icon-geometry.md` e `references/scale-dependent-design.md`.
- Leitura, construção e validação de famílias: `references/icon-families.md` e `references/semantic-consistency.md`.
- Controles e estados: `references/icon-types/functional.md` e `references/color-and-states.md`.
- Símbolos abstratos e relações: `references/icon-types/semantic.md`.
- Habilidades e HUDs: `references/icon-types/game-icons.md` e `references/icon-types/status-indicators.md`.
- Expressões, gestos e personagens: `references/emoji/expressive-design.md`, `facial-construction.md`, `emotion-and-gesture.md` e `character-consistency.md`.
- Variação, animação e código do caractere: `references/emoji/emoji-families.md` e `animation-readiness.md`.
- Acessibilidade, integração e SVG: `references/accessibility.md` e `references/svg-engineering.md`.
- Inspeção, testes com pessoas e interpretação de métricas: `references/visual-evaluation.md`.

## Limites e conclusão

Não invente resultados de pesquisa com usuários, cobertura de acervo, compatibilidade, licença ou inspeção visual. Não faça uma votação de preferência substituir o briefing. Se a interpretação cultural ou o risco de confusão for material, exponha a incerteza e recomende validação com pessoas do público relevante. Uma saída técnica válida ainda precisa comunicar a intenção no contexto em que será usada.
