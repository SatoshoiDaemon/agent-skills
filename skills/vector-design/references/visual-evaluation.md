# Avaliação visual, geométrica e técnica

Avalie a arte que foi renderizada em seu contexto. Um relatório numérico ou um SVG válido não é uma nota estética. Registre evidências concretas, incerteza e o que ainda precisa de julgamento humano.

## Dimensões independentes

| Dimensão | Perguntas principais |
| --- | --- |
| Visual | Composição, equilíbrio, hierarquia, expressão, intenção, coerência e adequação ao conceito. |
| Geométrica | Proporções, continuidade, alinhamento, tangências, precisão necessária e correções ópticas. |
| Técnica | Validade, segurança, escalabilidade, compatibilidade, desempenho, editabilidade e otimização. |
| Sistêmica | Consistência com família/identidade, coerência de variantes, reutilização e extensão futura. |
| Contextual | Leitura no tamanho real, fundos, crops, interface/ambiente, restrições e público. |

O peso de cada dimensão muda. Em um controle funcional, identificação e contraste contextual podem ser essenciais; em uma ilustração editorial, narrativa e composição podem dominar; em um emblema comemorativo, ornamentação detalhada pode ser apropriada.

## Evidências técnicas

Use `svg_audit.py` para XML, viewBox, estrutura, referências, cores, elementos e aproximações geométricas. Use `family_report.py` para confrontar tokens declarados. Use `render_previews.py` para gerar tamanhos e fundos comparáveis. A ferramenta deve responder uma pergunta concreta; não execute todas as variantes por hábito.

Classifique cada finding como observação automática, inferência heurística ou avaliação visual. Auditorias geométricas não cobrem integralmente clipping por transforms, stroke, filtros, CSS, `<use>`, masks ou paths complexos. Um resultado sem finding não prova ausência do problema.

## Inspeção visual

1. Renderize em tamanho natural e no contexto provável, não apenas em zoom.
2. Confira hierarquia e silhueta; compare os usos essenciais, variantes e fundos.
3. Examine junções, curvas, gaps, contornos, texto e efeitos no zoom de trabalho.
4. Verifique escala mínima apenas se houver um alvo mínimo definido. A 16 px é relevante para alguns logos e favicons, não para toda ilustração.
5. Observe variantes monocromáticas, recortes e fundos coloridos se esses usos estiverem no briefing.
6. Compare com a coleção da qual faz parte e com referências da categoria, sem usar uma biblioteca como padrão de qualidade absoluta.
7. Se houver risco semântico, técnico ou cultural alto, peça revisão de alguém com contexto relevante.

## Iteração e entrega de evidência

Corrija o problema de maior impacto que esteja sustentado por evidência. Salve iterações que representem mudanças de direção, compare as alternativas no mesmo contexto e volte ao briefing antes de aplicar feedback vago. Repita apenas as renderizações e auditorias afetadas.

Na entrega, diga o que foi observado e verificado. Não use score universal, limite de nós, contraste de logo ou parecer do próprio agente como garantia. Informe ausências materiais de renderização, compatibilidade, originalidade legal ou avaliação contextual.
