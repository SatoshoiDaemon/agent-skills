# vector-design

Agent Skill independente para projetar, construir, avaliar e entregar assets vetoriais, com foco em SVG. A skill ensina uma prática de design adaptativa que parte do uso e da linguagem visual; os detalhes técnicos são carregados por referência conforme a categoria.

## Conteúdo

- `SKILL.md`: instruções operacionais e roteamento de referências.
- `references/`: fundamentos de design, construção vetorial, cor, acessibilidade, SVG, segurança, famílias, avaliação e guias por categoria.
- `scripts/`: auditoria estrutural e de segurança, geração de previews e relatório de família.
- `scripts/search_library.py`: pesquisa reproduzível na biblioteca de logos por filtros e metadados upstream.
- `library/logo-reference/`: catálogo, classificações, estatísticas, galeria e 1.432 SVGs locais de referência; os SVGs mantêm aviso de marcas e não são licenciados sob MIT.
- `assets/examples/orbit-rank/`: família original de emblemas de ranking, spec declarativo e folha PNG renderizada sobre três fundos para inspeção visual.
- `library/index.json`: fontes externas organizadas por tema, com links e notas de licença.
- `evaluations/fixtures.json`: cenários para avaliar comportamento futuro da skill.
- `evaluations/logo-library-audit.json`: resumo real da auditoria estática de segurança/estrutura executada nos 1.432 SVGs preservados.
- `tests/`: testes automatizados dos scripts e fixtures SVG.
- `SOURCES.md` e `LICENSE`: proveniência e termos de uso.

## Biblioteca de logos

Esta skill inclui cópias locais dos 1.432 SVGs e dos arquivos de catálogo da skill original, para busca e consulta offline. A coleção ocupa cerca de 14 MB e não exige serviço remoto, atualização de cache ou dependências adicionais. `scripts/search_library.py` conserva os filtros e os formatos de recuperação do upstream.

Os arquivos SVG são marcas de seus respectivos titulares. O upstream os disponibiliza como referência educacional, declara que não estão cobertos pela MIT e orienta que não sejam copiados ou usados como arte final. O aviso original está em `library/logo-reference/UPSTREAM-TRADEMARKS.md`; não interprete o arquivo `LICENSE` desta skill como licença dos logos.

O acervo está no diretório versionável junto dos avisos e atribuições. Isso mantém busca e consulta offline em clones da skill, sem presumir que o MIT cubra os logos. A distribuição pública dos arquivos é uma questão separada de sua classificação de licença e está explicitamente documentada em `SOURCES.md`.

## Uso

Copie a pasta inteira `vector-design` para um diretório de skills reconhecido pelo agente. O formato usa apenas `SKILL.md`, Markdown, JSON e scripts Python portáveis; a descoberta e ativação automática dependem do agente hospedeiro.

```sh
python3 vector-design/scripts/svg_audit.py asset.svg
python3 vector-design/scripts/render_previews.py asset.svg --sizes 32 128 512 --backgrounds '#ffffff' '#14202b' --out-dir /tmp/previews
python3 vector-design/scripts/family_report.py vector-design/assets/examples/orbit-rank/family-spec.json
python3 vector-design/scripts/search_library.py --technique negative-space --exemplary
python3 -m unittest discover -s vector-design/tests -v
```

`render_previews.py` precisa de um renderer instalado: `rsvg-convert`, `resvg`, Inkscape ou CairoSVG. A escolha é detectada automaticamente; `--renderer` permite fixá-la. A auditoria e o relatório de família não dependem de pacotes externos.

## Limites

As ferramentas são verificações estruturais e auxiliares. Os limites de paths usam amostragem e não modelam todos os efeitos de SVG; os tokens de família só podem ser comparados quando declarados; prévias não cobrem todos os navegadores ou programas de edição. Uma pessoa ou agente com inspeção visual ainda precisa avaliar intenção, composição, adequação e aparência renderizada. Veja `scripts/README.md` e `references/visual-evaluation.md`.
