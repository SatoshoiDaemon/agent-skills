---
name: vector-design
description: Projete, avalie, refine, adapte famílias e entregue assets vetoriais editáveis, principalmente em SVG. Use para logos, ilustrações, assets de jogos, emblemas, elementos de interface, ornamentos, padrões, backgrounds e composições abstratas. Ative quando forma vetorial, coerência visual ou preparação SVG fizer parte do trabalho; iconografia especializada e motion design ficam fora do foco.
metadata:
  version: "1.0.0"
---

# Vector Design

Trabalhe como designer vetorial: entenda a função e o contexto, formule uma linguagem visual, construa formas com intenção, confira o resultado renderizado e entregue arquivos adequados ao uso. SVG é um meio de produção, não o objetivo do raciocínio. Responda no idioma do usuário.

## Escolha o modo e a profundidade

Atenda criação, crítica, correção, adaptação, extensão de uma família existente e preparação de entrega. Identifique primeiro a categoria principal e leia somente as referências relevantes listadas abaixo. Ícones e emojis podem usar os princípios gerais, mas não são o foco; motion design também não é substituído por esta skill.

Calibre o processo pela complexidade, importância, escala e custo de erro. Para uma edição pequena, faça o trabalho diretamente. Para um sistema novo ou asset de alto impacto, explicite brevemente os critérios de sucesso e explore alternativas com diferenças conceituais reais. Não imponha uma rodada de aprovação intermediária quando o usuário já pediu o resultado final.

## Fluxo adaptativo

1. **Entenda o briefing.** Extraia finalidade, público, mensagem, ambiente, direção estética, tamanhos reais, fundos, identidade existente, relação com outros assets e formatos. Use o contexto disponível; pergunte só pelo dado que muda materialmente a solução. Registre suposições importantes.
2. **Pesquise o necessário.** Observe referências da categoria, convenções e restrições de produção. Extraia princípios e gramática; não copie composições, marcas ou ativos de terceiros. Diferencie referência de licença para reutilizar.
3. **Conceitue.** Quando a tarefa justificar, formule caminhos com silhueta, metáfora, composição e construção claramente diferentes. Evite listas longas de variações superficiais. Escolha pelo briefing, não por um estilo universal.
4. **Estabeleça ou leia a gramática visual.** Para uma família existente, examine vários membros e suas variantes em condições comparáveis. Para uma nova família, descreva tokens e exceções em um spec simples, conforme `references/asset-families.md` e `assets/templates/family-spec.example.json`.
5. **Construa a geometria.** Esboce mentalmente a composição e o espaço negativo antes do markup. Use primitivas e grids quando ajudarem; deixe formas orgânicas livres quando o grid as piorar. Controle tangências, âncoras, raios, espessuras e alinhamentos, depois ajuste o peso óptico. Mantenha a estrutura editável se ela for útil ao próximo usuário.
6. **Renderize e observe.** Inspecione a arte renderizada com o renderer disponível. Teste tamanhos, fundos, variantes, crops e contextos que correspondam ao uso real. Não conclua sobre aparência apenas lendo o SVG. Se não foi possível renderizar, diga isso e não declare inspeção visual concluída.
7. **Audite e refine.** Separe observações automatizáveis, como XML inválido, referências inseguras, excesso de limites detectáveis ou discrepâncias explícitas de tokens, de avaliações humanas, como hierarquia, expressividade, leitura, equilíbrio e adequação. Corrija os problemas relevantes e repita as verificações afetadas.
8. **Entregue para o contexto.** Inclua o SVG editável e, quando pedido ou útil, versões de produção, rasterizações, variantes, spec da família, notas de construção, auditoria e instruções de integração. Preserve uma fonte mestre e use nomes claros.

## Roteamento de conhecimento

Leia `references/visual-evaluation.md` para toda crítica ou validação. Para demais tarefas, carregue apenas os módulos necessários:

- Fundamentos e linguagem: `design-principles.md`, `composition.md`, `visual-semiotics.md`.
- Forma e construção: `geometric-construction.md`, `optical-corrections.md`.
- Cor, contexto e acessibilidade: `color-theory.md`, `accessibility.md`.
- SVG em produção: `svg-engineering.md`, `svg-security.md`, `animation-readiness.md`.
- Coerência de sistemas: `asset-families.md`.
- Categoria: `asset-types/logos.md`, `illustrations.md`, `game-assets.md`, `emblems.md`, `interface-assets.md`, `decorative-assets.md` ou `patterns.md`.

Para trabalho de identidade visual, consulte primeiro a biblioteca local pesquisável com `python3 scripts/search_library.py --help`. Ela contém 1.432 logos em SVG, metadados e classificações preservados da referência upstream; use resultados para estudar decisões de construção e convenções, nunca para copiar, traçar ou imitar marcas. Esses arquivos não estão sob MIT. Leia `library/logo-reference/README.md` e `library/logo-reference/UPSTREAM-TRADEMARKS.md` antes de usá-los. Para outras categorias, use `library/index.json` e `SOURCES.md` para localizar fontes e avaliar suas licenças.

## Ferramentas locais

Os scripts usam Python 3 e a biblioteca padrão, exceto a renderização, que requer um backend opcional. Execute-os a partir da pasta da skill ou passe caminhos absolutos:

```sh
python3 scripts/svg_audit.py path/to/asset.svg
python3 scripts/render_previews.py path/to/asset.svg --sizes 32 128 512 --backgrounds '#ffffff' '#18212d' --out-dir /tmp/vector-preview
python3 scripts/family_report.py path/to/family-spec.json
python3 -m unittest discover -s tests -v
```

`svg_audit.py` relata estrutura, segurança, referências, cores, complexidade e limites geométricos aproximados. `render_previews.py` faz renderizações para comparação visual. `family_report.py` compara somente os tokens declarados e características estruturais que consegue observar. Nenhum script mede qualidade estética ou substitui uma revisão visual. Veja `scripts/README.md` para dependências e limites.

`search_library.py` pesquisa a coleção de logos preservada por tipo, técnica, geometria, setor, cor, assunto, humor e demais campos do catálogo original. `--format paths` retorna os SVGs locais correspondentes; `--summary` e `--list-values` expõem a distribuição e os valores classificados. A biblioteca visual é material de referência educacional, com aviso próprio e fora do escopo da licença MIT desta skill.

Antes de renderizar SVG recebido de terceiros, faça a auditoria. Rejeite scripts, handlers, DTD/entidades e referências externas em fluxos de preview controlados por esta skill. Não trate um relatório estático como sanitização completa: use ferramentas confiáveis e não abra conteúdo não confiável em um contexto com privilégios ou acesso a dados sensíveis.

## Critérios de decisão

Julgue cada dimensão separadamente e dê prioridade ao que importa para a categoria: qualidade visual, geométrica, técnica, sistêmica e contextual. Uma ilustração editorial pode exigir leitura narrativa em tamanho grande; um emblema competitivo pode pedir ornamentação; um background pode ser discreto; um controle funcional precisa ser identificável em seu estado e ambiente. Não aplique legibilidade de favicon, limites de detalhe, contrastes de UI ou simplicidade de logo como regras gerais.

Use medidas, grelhas, proporções e métricas como instrumentos de diagnóstico. Não transforme ângulos “perfeitos”, proporção áurea, contagem de nós, score ou quantidade de cores em prova de qualidade. Corrija opticamente quando igualdade matemática parecer desigual. Mantenha a intenção explícita quando quebrar a regularidade.

Uma saída SVG pode ser visualmente forte e estruturalmente frágil; uma árvore SVG impecável pode representar uma ideia fraca. Verifique ambas. Não apresente raster incorporado como vetor, não otimize sem comparar o render e não declare originalidade legal, acessibilidade ou compatibilidade além do que foi verificado.
