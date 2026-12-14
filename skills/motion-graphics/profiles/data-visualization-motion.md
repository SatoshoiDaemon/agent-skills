# Data visualization motion

Perfil para animar dados, relações e explicações quantitativas sem distorcer valores ou encobrir incerteza. A animação pode guiar comparação e revelar mudança, mas não substitui escala, fonte, unidade ou contexto.

## Gramática visual

Vincule cada marca gráfica a dados e variáveis explícitas. Defina escala, unidade, período, fonte, denominador e tratamento de ausências. Use identidade persistente durante transições: um ponto ou série deve permanecer reconhecível quando possível. Distinga dado observado, estimativa e transformação.

## Características temporais

Revele dados por fases quando isso ajuda a comparação causal ou temporal. Faça transições de atualização suficientemente lentas para acompanhar e curtas para preservar contexto. Não altere escala ou baseline silenciosamente. Intervalos temporais mostrados devem refletir os dados, sem dramatização indevida por velocidade.

## Técnicas recomendadas

Transição com identidade de marca; desenho progressivo; pequenas múltiplas; scrubbing temporal; coordenação de filtros e legendas; realce e foco contextual; keyframes de câmera em datasets espaciais; animação de incerteza e intervalos; geração declarativa a partir dos dados, com versão e provenance.

## Composição

Priorize comparação e legibilidade das unidades, escalas e legendas. Use anotação próxima ao dado. Evite reorganizar layout durante leitura sem preservar localização. Mantenha labels visíveis e contraste; para séries densas, apresente overview e detalhe sem esconder contexto.

## Usos adequados

Jornalismo de dados, explicações científicas, dashboards, apresentações, dados temporais e comparações de cenário, quando mudança, ordem ou relação forem parte da pergunta.

## Antipadrões

- Easing ou interpolação que sugere mudanças que não foram observadas.
- Eixos, baselines, bins, normalização ou escalas que mudam sem indicação.
- Animação que torna comparação entre estados mais difícil que pequenos múltiplos.
- Excluir incerteza ou observações ausentes para ganhar impacto visual.
- Codificar categorias apenas por cor ou trajetória.

## Pontos de referência

- [Observable Plot — Transforms](https://observablehq.com/plot/transforms) e [D3 — Transitions](https://d3js.org/d3-transition), referências para transformações e animação de visualizações.
- [W3C SVG 2](https://www.w3.org/TR/SVG2/) para formatos vetoriais de gráficos.
- Alberto Cairo, *The Truthful Art* e *How Charts Lie*, para crítica de afirmações visuais; trate como referências editoriais, não norma formal.

## Critérios de QA do perfil

Valide os dados e transformações contra fonte; teste pontos de início, meio e fim com labels e unidades; compare estados antes/depois sem animação; confirme precisão de escala/posição em render; confira acesso a valores por teclado/tabela/texto alternativo quando aplicável; verifique se pontos faltantes e incerteza são representados fielmente.

## Considerações de acessibilidade

Ofereça tabela, resumo textual ou equivalente acessível; garanta contraste e distinção além de cor; permita pausar/scrub e respeite movimento reduzido. Não dependa de velocidade ou caminho espacial para comunicar a única versão do dado; mantenha labels e unidades legíveis.
