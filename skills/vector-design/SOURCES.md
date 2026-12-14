# Fontes, proveniência e licenças

Verificado em 2026-12-13. Consulte as fontes originais para termos atuais de uso e redistribuição. A biblioteca local de logos é uma exceção deliberada: seus 1.432 SVGs, metadados e classificações foram copiados do repositório upstream para consulta offline, com o aviso original preservado. Os SVGs não são licenciados sob MIT; não se atribui a eles licença que o aviso do upstream exclui.

## Referência principal analisada

- [`kaankiziltug/logo-design-skill`](https://github.com/kaankiziltug/logo-design-skill), commit `9e92d677c1c4b971c13f492d62d81a3de7d27442`. O repositório foi clonado em `/tmp/vector-design-logo-design-skill` para examinar a skill, referências, ferramentas, testes, avaliações, exemplos e estrutura.
- `scripts/svg_core.py`, `scripts/logo_library_core.py` e `scripts/search_library.py` reaproveitam/adaptam código MIT do upstream, com avisos e atribuições preservados em [`LICENSE`](LICENSE), [`UPSTREAM-LICENSE.txt`](library/logo-reference/UPSTREAM-LICENSE.txt) e nos cabeçalhos aplicáveis.
- `library/logo-reference/` preserva `catalog.json`, `classifications.json`, `stats.json`, `gallery.html` e os 1.432 SVGs do commit acima. `search_library.py` conserva os filtros por tipo, técnica, geometria, setor, cor, assunto, humor, variantes, resumo, valores e saída de paths/JSON.
- O arquivo [`UPSTREAM-TRADEMARKS.md`](library/logo-reference/UPSTREAM-TRADEMARKS.md) foi copiado do upstream sem alteração. Ele declara que cada logo é marca de seu titular, que os arquivos não são cobertos pela MIT e que servem como referência; também instrui a não copiar, traçar ou imitar as marcas. O aviso original continua valendo para a cópia local.
- A skill inclui os logos para pesquisa e estudo visual offline. A cópia não concede direitos pelos titulares nem afirma que o uso está autorizado em qualquer contexto. Os logos não são licenciados pela MIT e não são artes finais da skill. Não há serviço remoto nem cache. A disponibilidade local e os filtros de recuperação são mantidos independentemente da análise sobre redistribuição pública; esta skill não inventa uma licença ou uma autorização para esses arquivos.
- O MIT upstream acompanha o código reaproveitado e é preservado, mas não é atribuído aos SVGs. A redistribuição pública do acervo é uma questão distinta: esta implementação mantém a biblioteca no repositório local da skill, com os avisos, mas não executa publicação nem apresenta os logos como licenciados.
- O fluxo e os conhecimentos de design foram sintetizados e ampliados para outras categorias; não há cópia de seus documentos nem de seus resultados visuais. Os conceitos gerais de metodologia foram usados como referência, não como garantia de licença sobre os elementos proprietários listados acima.

## Fontes técnicas

- [Agent Skills — Specification](https://agentskills.io/specification): formato de diretório, frontmatter, carregamento progressivo e validação.
- [W3C SVG 2](https://www.w3.org/TR/SVG2/) e [SVG Working Group](https://www.w3.org/Graphics/SVG/): modelo, elementos, atributos, renderização e comportamento SVG. O snapshot SVG 2 publicado em outubro de 2026 é Candidate Recommendation, não afirma suporte idêntico em todo renderer.
- [MDN — SVG](https://developer.mozilla.org/en-US/docs/Web/SVG), incluindo [SVG como imagem](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image), [`<title>`](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/title) e [`<desc>`](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/desc): explicações e compatibilidade prática.
- [W3C CSS Color Module Level 4](https://www.w3.org/TR/css-color-4/): espaços sRGB e perceptuais, incluindo OKLab/OKLCH, conversão e mapeamento para gamut. O módulo continua no trilho de Candidate Recommendation; serializar cores de produção em sRGB amplia interoperabilidade.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [1.4.3 Contraste mínimo](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) e [1.4.11 Contraste não textual](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html): critérios para texto e elementos gráficos funcionais; logos de marca têm a exceção definida em 1.4.3. Uma ilustração decorativa não recebe automaticamente os requisitos de um controle funcional.
- [W3C WAI — Images Tutorial](https://www.w3.org/WAI/tutorials/images/): alternativas textuais informativas, funcionais e decorativas.
- [W3C SVG Accessibility API Mappings](https://www.w3.org/TR/svg-aam-1.0/): contexto sobre nomes e descrições acessíveis. A versão consultada declara ser um Working Draft inicial com conteúdo desatualizado; não é tratada aqui como fonte normativa para implementação.
- [MDN — SVG `<script>`](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/script): scripts são parte do modelo SVG, motivo para tratar SVG recebido como conteúdo ativo e auditar antes de abrir/renderizar.

## Ferramentas referenciadas

- [SVGO](https://svgo.dev/docs/introduction/): otimizador Node.js sob MIT; a documentação e os assets do site são CC-BY-4.0. Só é recomendado como etapa opcional com comparação visual depois da otimização.
- [resvg](https://github.com/linebender/resvg): renderer estático mantido pelo projeto Linebender, licenciado dualmente MIT/Apache-2.0. Suporte de renderer varia; compare resultados em ambientes alvo quando necessário.
- [Inkscape — linha de comando](https://wiki.inkscape.org/wiki/Using_the_Command_Line): documentação do projeto para exportação e automação local.

## Referências visuais por categoria

- [Kenney — Input Prompts](https://kenney.nl/assets/input-prompts): a página declara CC0; a documentação da coleção informa que os arquivos incluem SVG e PNG. Usada como referência para famílias de assets de jogo e UI, sem arquivos copiados.
- [Kenney — perguntas sobre licenças](https://kenney.nl/support): confirma a declaração CC0 do catálogo de assets. Para cada pacote, consulte também os arquivos de licença entregues com o download.
- [Game-icons.net — About](https://game-icons.net/about.html): declara CC BY 3.0 e requisito de atribuição. É um repertório de referência para assuntos de jogo e emblemas; nenhum SVG foi incorporado.
- [Openclipart — FAQ](https://openclipart.org/faq): declara CC0 para os uploads vetoriais. A FAQ não elimina a necessidade de conferir a origem do item e direitos de marca, personalidade ou privacidade; nenhum arquivo foi copiado.
- [Wikimedia Commons — guia de reutilização](https://commons.wikimedia.org/wiki/Commons:Reuse_content_outside_Wikimedia): documenta que a licença varia por arquivo e que proveniência, atribuição e outros direitos devem ser verificados individualmente.
- [Textures.js](https://github.com/riccardoscalco/textures): ferramenta de padrões SVG sob MIT. Não copiamos código; a licença do gerador não é tratada como licença automática de qualquer saída.

Esses recursos ampliam o mapa visual para ilustração, jogos, UI, emblemas, ornamentos e padrões. São links de referência, não uma segunda coleção baixada indiscriminadamente. `library/index.json` registra a categoria, a fonte, os termos e os limites observados.

## Decisão sobre disponibilidade local e publicação

A biblioteca de logos preservada tem aproximadamente 14 MB. Mantê-la localmente exige somente os arquivos já existentes: não adiciona serviços, downloads sob demanda, cache, estado de atualização ou dependências de rede. A busca e a galeria funcionam offline e os 1.432 SVGs continuam acessíveis em clones do repositório.

Não há base confiável nas fontes consultadas para dar uma probabilidade numérica de contestação. A inferência operacional é que uma cópia local, sem divulgação, tem exposição materialmente menor que um repositório público; uma publicação pública aumenta a descoberta e a possibilidade de reclamação, ainda que o contexto seja educacional e sem alegação de afiliação. Em uma reclamação de plataforma, a resposta mais provável é um pedido para alterar/remover conteúdo ou um fluxo de remoção, antes de litígio; isso é uma inferência sobre o primeiro passo operacional, não uma previsão jurídica.

GitHub descreve processos distintos para copyright e trademark: sua política de trademark trata de usos que possam confundir sobre afiliação, enquanto o processo DMCA de copyright pode pedir alterações ou remoção e, em certas condições, desabilitar um repositório. Essas regras descrevem os processos da plataforma, não a probabilidade de reclamação nem o resultado jurídico do uso educacional. Veja [GitHub Trademark Policy](https://docs.github.com/en/site-policy/content-removal-policies/github-trademark-policy) e [DMCA Takedown Policy](https://docs.github.com/en/site-policy/content-removal-policies/dmca-takedown-policy).

A escolha de implementação é manter agora a biblioteca inteira no diretório versionável da skill e preservar o aviso do autor sem chamar os logos de MIT. Não foi feito push ou publicação nesta tarefa; qualquer liberação pública é uma ação separada do acesso local e mantém a proveniência e os avisos no pacote.

Uma auditoria estática dos 1.432 SVGs foi executada com `scripts/svg_audit.py`; o resumo completo está em `evaluations/logo-library-audit.json`. Não houve erros de XML, scripts, handlers, DTD/entidades ou referências externas. A auditoria registrou 66 alertas de limites aproximados, um SVG com `<image>`/dados embutidos e ausência de nome acessível nos 1.432 logos. Os limites são heurísticos, e arte de marca isolada normalmente deixa a semântica para o contexto hospedeiro.

## Referências de design

- Rudolf Arnheim, [*Art and Visual Perception: A Psychology of the Creative Eye*](https://www.ucpress.edu/book/9780520243835/art-and-visual-perception-second-edition), University of California Press. Referência para percepção, forças composicionais e organização visual.
- Donis A. Dondis, [*A Primer of Visual Literacy*](https://mitpress.mit.edu/9780262540292/a-primer-of-visual-literacy/), MIT Press. Vocabulário de comunicação visual e leitura de forma.
- Josef Albers, [*Interaction of Color*](https://yalebooks.yale.edu/book/9780300179354/interaction-of-color/), Yale University Press. Exercícios perceptuais sobre interação, valor e contexto cromático.
- Ellen Lupton e Jennifer Cole Phillips, [*Graphic Design: The New Basics*](https://papress.com/products/graphic-design-the-new-basics-3rd-edition), Princeton Architectural Press. Elementos e relações usados na composição gráfica. A editora pode atualizar URL/edição.
- [Stanford Encyclopedia of Philosophy — Peirce’s Theory of Signs](https://plato.stanford.edu/archives/spr2024/entries/peirce-semiotics/): referência acadêmica secundária para a distinção entre ícone, índice e símbolo; sinais concretos podem combinar essas relações.

## Autoria dos exemplos

Os SVGs em `assets/examples/orbit-rank/` foram construídos para esta skill, sem fonte, imagem, logo ou raster de terceiros. `comparison-sheet.png` é uma folha produzida por `rsvg-convert` a partir dos SVGs originais e foi inspecionada em fundo claro, escuro e transparente; existe para comparação, não substitui os vetores. Os arquivos de amostra são exemplos pedagógicos, não um padrão visual obrigatório.
