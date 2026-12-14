# Biblioteca visual local

Este acervo é uma referência de estudo offline, com os arquivos upstream preservados e um índice local gerado. A licença MIT da skill não se aplica às coleções aqui guardadas. Antes de reutilizar ou redistribuir qualquer asset, consulte a licença dentro de sua pasta e a proveniência em [`../SOURCES.md`](../SOURCES.md).

O snapshot indexa **41.678 assets**: 20.086 ícones de interface, 17.141 assets de emoji e 4.451 símbolos de jogo. São totais de arquivos gráficos (SVG/PNG), não número de conceitos únicos; veja o detalhamento por fonte abaixo.

## Buscar

Na raiz de `iconography-design`:

```sh
python3 scripts/search_library.py --query "heart" --limit 20
python3 scripts/search_library.py --concept "warning" --type icon
python3 scripts/search_library.py --query "crying" --source openmoji --format paths
python3 scripts/search_library.py --query "shield" --family game-icons --gallery /tmp/shields.html
python3 scripts/search_library.py --category "smileys-emotion" --limit 30 --format json
```

Use `python3 scripts/search_library.py --help` para ver todos os filtros. O índice `index.json` guarda caminho, nome, família, fonte, categoria, conceitos, tags, estilo, variante, formato e licença declarada. Metadados de Lucide e OpenMoji foram preservados ou incorporados; para acervos sem tags distribuídas, o índice infere termos do nome e mantém as dimensões upstream em `variant`.

Atualize o índice depois de qualquer alteração local no acervo:

```sh
python3 scripts/build_catalog.py
```

## Conteúdo e licenças

- `icon-reference/`: Lucide (ISC), Phosphor (MIT), Material Symbols (Apache-2.0), Heroicons (MIT), Tabler (MIT) e Radix Icons (MIT). Licenças upstream estão junto aos arquivos.
- `emoji-reference/`: OpenMoji, 9.142 SVGs; Twemoji, 4.009 SVGs; Fluent Emoji, 220 SVGs e 20 PNGs em 98 conceitos; Noto Emoji, 3.750 SVGs. OpenMoji: gráficos CC BY-SA 4.0/código LGPL. Twemoji: gráficos CC BY 4.0/código MIT. Fluent: licença MIT upstream. Noto: maioria das imagens Apache-2.0; fontes OFL 1.1 e exceções de bandeiras explicadas pelo upstream.
- `game-icon-reference/`: Game-icons.net (CC BY 3.0 na maioria; artistas `viscious-speed` e `zeromancer` marcados CC0 na licença preservada) e Kenney Game Icons (CC0).

Os assets gráficos têm termos próprios, mesmo quando os arquivos de código do repositório usam outra licença. Game-icons conserva as pastas de artistas para manter atribuição por arquivo. Kenney está representado por 105 conceitos, duas folhas SVG vetoriais e variantes PNG preto/branco 1×. Material Symbols e Fluent Emoji são subconjuntos selecionados para variedade de estilo e tamanho administrável, não cópias completas dos projetos.

## Limites

O índice é para descoberta, não é uma autorização de uso. Similaridade, tags, nomes e categorias são pistas. Algumas correspondências de Unicode variam entre CLDR e os nomes de arquivo do upstream. Verifique o desenho, o contexto e os termos atuais antes de integrar. A biblioteca não contém fontes Noto, fontes de ícones nem dependências de runtime.
