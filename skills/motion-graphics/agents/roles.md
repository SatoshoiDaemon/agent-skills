# Papéis especializados e execução paralela

Cada papel recebe briefing/contexto e paths identificáveis; entrega arquivos/decisões verificáveis; marca suposições e critérios de conclusão. Um executor disponível não implica autonomia para publicar ou enviar ativos a terceiros. Quando subagentes não existem, o agente principal executa papéis na ordem indicada.

| Papel | Responsabilidades | Entradas | Saídas | Conclusão |
| --- | --- | --- | --- | --- |
| **Diretor de arte** | Tese, metáforas, paleta, composição, tom, perfil e linguagem audiovisual | briefing, público, contexto, referências licenciadas | direção de arte, beat thesis, paleta, decisões e anti-padrões por perfil | cada beat tem intenção visual; ambiguidades e originalidade estão registradas |
| **Motion designer** | Timing, easing, staging, animação de elemento/câmera, coreografia e variantes | direção aprovada, timeline, limites de meio | storyboard/animatic/spec de movimento, curvas, states e render | estado inicial/final, ritmo, interrupção e sequência têm critério testável |
| **Especialista em composição** | Mattes, depth, câmera, blends, luz, continuidade, alpha e integração de camadas | board, assets preliminares, color/profile | comp map, mattes/layers, composição teste, problema de disocclusion | layers e oclusões revisadas em frame e movimento com alpha/intercâmbio definido |
| **Produtor de assets** | Pesquisa/criação, preparo, recorte, naming, transformação e proveniência | direção, requisitos de mídia, termos de uso | manifest, assets, hashes, source/licensing, contact sheet | cada asset tem papel, formato, dimensão, origem e rights traceáveis |
| **Sound designer** | Foley, eventos, textura, voz/música, sincronização, mix e loudness | beat sheet, footage/temp timing, destino de áudio | cue sheet, stems, mix de preview/master, measurements | cues batem com evento renderizado, mix limpa e target está explícito |
| **Engenheiro de renderização** | Representação temporal, codecs, alpha, determinismo, performance, budget e pipeline | source project, engine, output spec, hardware | configuração/comandos, proxies, cold-seek results, render e relatório técnico | frames repetíveis, mídia decodifica e requisitos de output passam |
| **Analista de referências** | Decomposição com timecodes, medidas, paleta, câmera, ritmo e relação áudio/imagem | vídeo autorizado, briefing da adaptação | evidence sheet, tabela de beats, medidas, interpretações, hipóteses | cada conclusão aponta timestamp/método e não se confunde com suposição de engine |
| **Auditor visual** | Revisão independente de assets, composição, render, narrativa, legibilidade e acessibilidade | briefing, candidate renders, outputs de produção, não necessariamente implementação interna | findings com severidade, frames, causa provável e recomendações | evidência cobre gates acordados; julgamento e checagem automática são rotulados |

## Paralelismo e handoffs

- Analista de referência e produtor de assets podem trabalhar em paralelo após conferir direitos; diretor de arte sintetiza as evidências antes de aprovar visual.
- Motion designer e engenheiro de render podem definir timeline/contrato temporal e prova de renderer em paralelo após combinar FPS, formatos e limits.
- Composição depende de camadas/temporários; sound designer pode compor cue sheet depois do animatic e ajustar no render.
- Auditor visual recebe briefing e render, não a narrativa interna de escolhas. Onde possível, não mostrar justificativas da pessoa implementadora antes da auditoria para reduzir viés de confirmação.
- Auditoria independente deve congelar candidate ID/hash. Correções abrem nova revisão focada nos findings e preservam o primeiro relatório.

## Sequência sem subagentes

1. Faça análise de referência/direção de arte.
2. Construa storyboard, timeline e spec.
3. Produza assets e composição em iterações.
4. Integre som, render e validação técnica.
5. Inicie uma passagem de revisão “a frio” como auditor, usando o briefing e evidências; esconda decisões ou justificativas se puder.

O agente principal sempre é responsável pela coerência final, pelo licenciamento, pela comunicação de limites e pela entrega. Divisão em papéis não é evidência de qualidade nem substitui critérios de conclusão.
