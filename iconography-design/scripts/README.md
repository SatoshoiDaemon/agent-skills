# Ferramentas CLI

Execute da raiz de `iconography-design`. Os comandos usam Python 3 e módulos padrão. `rsvg-convert`, `resvg`, Inkscape ou CairoSVG são necessários apenas para rasterizar/gerar previews e para o comparador de silhuetas.

## Catálogo e busca

```sh
python3 scripts/build_catalog.py
python3 scripts/search_library.py --query "heart" --limit 20
python3 scripts/search_library.py --concept "crying" --emotion sad --source openmoji
python3 scripts/search_library.py --query shield --context game --gallery /tmp/shields.html
python3 scripts/search_library.py --style outline --type icon --format paths
```

O catálogo é estático e pode ser pesquisado offline. `build_catalog.py` refaz `library/index.json`; execute após adicionar/remover arquivos. A busca filtra por nome, conceito, categoria, tag, tipo, função, contexto, estilo, família, fonte, variante, expressão, emoção e licença. `--gallery` produz HTML independente com imagens incorporadas.

## Auditorias e renderização

```sh
python3 scripts/svg_audit.py assets/examples/functional-family/home.svg --json
python3 scripts/family_report.py assets/examples/functional-family/family-spec.json
python3 scripts/render_family.py assets/examples/functional-family
python3 scripts/similarity_report.py assets/examples/game-ability-family --threshold 0.8
```

O relatório de SVG inclui parsing, conteúdo externo/ativo conhecido e estimativas geométricas. Relatório de família compara observações limitadas com tokens declarados. `render_family.py` renderiza membros em tamanhos adequados ao exemplo, gera uma folha de contato por tamanho e uma cena contextual (toolbar, HUD ou chat). As saídas de exemplo já estão em `assets/examples/*/previews/`.

O hash de diferença usa a máscara alfa de uma imagem rasterizada em 64 bits. Pares próximos são uma fila de revisão visual; um score alto não estabelece duplicação nem confusão semântica. O comparador limita a 200 arquivos por execução para manter custo quadrático previsível.

## Exemplos e licenças

`generate_examples.py` recria os SVGs e specs originais. As rotinas copiadas de `vector-design` mantêm a licença registrada em `DEPENDENCY-LICENSE-vector-design.txt`; os dados em `library/` têm licenças próprias. Consulte [`../SOURCES.md`](../SOURCES.md) antes de reutilizar.
