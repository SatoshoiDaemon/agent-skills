# Workflow: analyze-reference

## Carregue

`references/quality-assurance/reference-analysis.md`, `references/cinematography/camera-and-editing.md` e `references/fundamentals/timing-cadence.md`; adicione sound/composition/finish conforme a referência inclua esses aspectos.

## Processo

1. Registre arquivo/URL, autorização/direitos, hash, duração e metadata; se streaming ou protegido, não contorne proteção.
2. Rode `media probe`, `media analyze --out`, `media contact-sheet`; selecione cut, movimento, beat, som e estilo para detalhar.
3. Extraia frames identificados por timestamp e compare sequência. Mede flow/curva só se a ferramenta/procedimento estiver disponível; descreva limitações.
4. Construa tabelas de corte/beat, posição/escala/câmera, palette/finish e cue-sound. Relacione frame evidence, medidas, interpretação e hipóteses separadamente.
5. Identifique padrões recorrentes e alternativa plausible de implementação. Não afirme framework, codec intermediate ou model sem evidência.
6. Proponha receitas reutilizáveis que conservem princípio/gramática, substituam expressão específica e citem direitos/licença.
7. Inclua exemplos originais de uso, confiança, limitações, dados do método e caminhos dos frames de prova.

## Saída

JSON/Markdown de análise mais contact sheets; cada hipótese de tecnologia fica etiquetada como hipótese. Um pacote de receitas não é licença para reutilizar os assets originais.
