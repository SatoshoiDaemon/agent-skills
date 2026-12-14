# Ferramentas

As ferramentas principais usam Python 3 e a biblioteca padrão. A renderização exige um backend local opcional. Execute da raiz da skill; caminhos de saída e entrada podem ser absolutos.

## `search_library.py`

Pesquisa a biblioteca local upstream sem rede. Preserva filtros por tipo, tipo de símbolo, técnica, geometria, setor, cor, número de cores, proporção, variante, estilo tipográfico, caixa, humor, assunto e texto livre.

```sh
python3 scripts/search_library.py --type emblem --geometry shield --limit 12
python3 scripts/search_library.py --technique negative-space --exemplary --format json
python3 scripts/search_library.py --subject bird --format paths
python3 scripts/search_library.py --industry payments-fintech --summary
python3 scripts/search_library.py --list-values
```

Os filtros em lista separados por vírgula combinam por AND. `--format paths` imprime caminhos locais existentes. A busca organiza referências; não licencia nem autoriza reutilizar as marcas. Consulte `library/logo-reference/UPSTREAM-TRADEMARKS.md`.

## `svg_audit.py`

Valida XML, identifica padrões SVG ativos ou referências externas, inventaria atributos e estima limites de geometria. `--json` gera saída legível por máquina; `--fail-on warning` ou `error` define um código de saída. As heurísticas de limites e complexidade não são medições estéticas nem sanitização completa.

```sh
python3 scripts/svg_audit.py asset.svg --json
python3 scripts/svg_audit.py asset.svg --fail-on warning
```

## `render_previews.py`

Audita e renderiza um SVG em vários tamanhos e fundos, depois pode montar uma folha comparativa. Requer um de `rsvg-convert`, `resvg`, Inkscape ou CairoSVG; `--renderer` fixa a escolha. Inspecione visualmente as imagens geradas.

```sh
python3 scripts/render_previews.py asset.svg --sizes 32 128 512 \
  --backgrounds '#ffffff' '#17212b' --out-dir /tmp/vector-preview
```

`comparison-sheet.svg` é um contêiner de prévia com PNGs incorporados, não uma ilustração vetorial de produção. Use os PNGs individuais ou `comparison-sheet.png` para comparação visual; não entregue o contêiner como artwork vetorial.

## `family_report.py`

Compara SVGs com os tokens explícitos de um family spec JSON: viewBox, cores, espessuras de traço e membros esperados. Não infere intenção ou consistência visual completa.

```sh
python3 scripts/family_report.py assets/examples/orbit-rank/family-spec.json
```
