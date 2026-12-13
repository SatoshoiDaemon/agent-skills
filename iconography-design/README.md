# iconography-design

Agent Skill independente para criar, avaliar e integrar ícones funcionais e semânticos, símbolos de jogos, emojis personalizados e famílias iconográficas.

## Conteúdo

- `SKILL.md`: fluxo operacional e roteamento de referências.
- `references/`: semiótica, percepção, geometria, escala, famílias, jogos, emojis, acessibilidade, integração e avaliação.
- `library/`: acervos visuais locais, catálogo pesquisável, guias de proveniência e avisos de licenças por fonte.
- `scripts/`: busca offline, auditorias estruturais, comparação de famílias, renderização e geração dos exemplos originais.
- `assets/examples/`: famílias autorais funcionais, de habilidades de jogo e de emojis expressivos, com specs e previews.
- `evaluations/fixtures.json`: cenários de avaliação comportamental preparados; não representa um estudo com usuários ou uma comparação de modelos executada.
- `SOURCES.md`, `LICENSE` e `CHANGELOG.md`: fontes, termos e histórico.

## Uso

Copie a pasta inteira para um diretório de skills reconhecido pelo agente. Os conhecimentos e scripts desta pasta não dependem de `vector-design`.

```sh
python3 scripts/search_library.py --query "heart" --limit 20
python3 scripts/search_library.py --concept settings --gallery /tmp/settings.html
python3 scripts/family_report.py assets/examples/game-ability-family/family-spec.json
python3 scripts/render_family.py assets/examples/expressive-emoji-family --out-dir /tmp/emoji-previews
python3 -m unittest discover -s tests -v
```

Busca e auditoria são locais. A renderização precisa de `rsvg-convert`; alguns recursos opcionais de comparação precisam de ImageMagick. Consulte `references/tooling.md` e `library/README.md` antes de reutilizar arquivos de terceiros.
