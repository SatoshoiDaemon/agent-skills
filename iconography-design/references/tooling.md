# Ferramentas e limites

As ferramentas locais resolvem tarefas concretas e usam Python 3 e biblioteca padrão. A inspeção visual continua necessária.

## CLI

- `scripts/search_library.py`: consulta nomes, tags, conceito, categoria, fonte, variante e licença. `--format paths` devolve caminhos locais; `--gallery PATH` gera HTML offline com resultados.
- `scripts/svg_audit.py`: confere parsing XML, viewBox, referências externas, conteúdo ativo, cores, elementos e bounds aproximados. `--json` exporta findings; `--fail-on error|warning` é útil em CI.
- `scripts/family_report.py`: lê `family-spec.json`, verifica arquivos, viewBox e propriedades declaradas/observadas. Diferenças são prompts para revisão; exceções intencionais podem estar corretas.
- `scripts/render_family.py`: cria variantes rasterizadas e folha de contato com `rsvg-convert`. Constrói um contexto simples quando solicitado.
- `scripts/similarity_report.py`: opcional; rasteriza até 200 SVGs e ordena pares por um hash de diferença de 64 bits sobre ocupação alfa, sem dependências Python externas.
- `scripts/generate_examples.py`: recria as famílias autorais e seus specs a partir de receitas locais.

## Interpretação

Todo finding precisa ser ligado a um problema real de uso. Bounds e ocupação aproximados não incluem integralmente transformações, filtros, clip/mask, CSS, `<use>` ou strokes. Contagem de paths não é qualidade. O hash de silhueta ignora cor, mas continua sensível à renderização e à composição; ele só encontra pares candidatos, não prova duplicação, equivalência semântica ou confusão perceptual. Renderizadores diferem; sucesso em um só ambiente não garante compatibilidade.

Datasets locais são referências visuais, não recomendação de copiar assets ou marca. Leia `library/README.md` e `SOURCES.md`, preserve avisos e consulte os termos atuais antes de redistribuir ou usar comercialmente. Atualização de catálogo é tarefa deliberada, com revisão de novos termos, metadados e cópias locais.
