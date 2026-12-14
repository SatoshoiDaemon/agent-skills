# Biblioteca local de referência de logos

Esta pasta preserva a biblioteca visual da [skill original](https://github.com/kaankiziltug/logo-design-skill), no commit `9e92d677c1c4b971c13f492d62d81a3de7d27442`.

## Conteúdo preservado

- `svg/`: 1.432 arquivos SVG de marcas.
- `catalog.json`: metadados detalhados para pesquisa, incluindo dimensões, cor, setor, tipologia, técnicas, geometria e observações.
- `classifications.json`: classificações editoriais dos mesmos 1.432 arquivos.
- `stats.json`: estatísticas do acervo.
- `gallery.html`: galeria visual do upstream.
- `UPSTREAM-TRADEMARKS.md`: aviso original copiado sem alteração.
- `UPSTREAM-LICENSE.txt`: texto MIT do repositório de origem, preservado para o código e materiais aos quais se aplica.

O acervo foi mantido para consulta offline. `gallery.html` contém os metadados embutidos e carrega os SVGs por caminhos relativos; ela não busca dados na rede. Pesquise com `python3 scripts/search_library.py --help` a partir da raiz da skill. Para caminhos de arquivos, use `--format paths`; para valores classificados, `--list-values`; para resumos por filtro, `--summary`.

## Uso e licenças

Cada logo é uma marca de seu titular. O `UPSTREAM-TRADEMARKS.md` diz que os logos não são cobertos pela MIT, que estão ali como referências de estudo e que não devem ser copiados, traçados ou imitados. Mantenha esse aviso ao mover ou distribuir esta biblioteca. A licença MIT preservada nesta pasta não é uma licença dos SVGs.

A presença dos arquivos neste checkout atende à disponibilidade local e não declara que os titulares concederam uma licença de redistribuição. A publicação pública da coleção requer uma decisão específica e não deve ser confundida com a licença do código da skill. Nenhuma imagem é usada como saída ou exemplo autoral de `vector-design`.
