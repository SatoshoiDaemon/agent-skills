---
name: motion-design
description: "Conceba, implemente, produza, renderize, avalie e otimize movimento para interfaces, marcas, jogos, audiovisual, editorial e sistemas procedurais. Ative quando timing, trajetória, ritmo, transição ou composição temporal fizerem parte do problema; motion design é uma disciplina visual e técnica, não apenas frontend."
metadata:
  version: "0.1.0"
---

# Motion Design

**Motion is a language, not an ornament.** Trate duração, trajetória, ritmo, pausa e transformação como decisões de direção de arte. Movimento deve ter intenção: comunicar significado, estado, hierarquia, narrativa ou identidade. Complexidade não é qualidade por si só. Preserve leitura e uso, respeite o contexto e a identidade existente, e considere performance e acessibilidade desde o briefing. Ornamentação é válida quando cumpre finalidade expressiva. Não imponha minimalismo nem converta recomendações de UI utilitária em leis para cinema, jogos ou animação editorial.

Responda no idioma do usuário. Identifique o meio, público, direção de arte, plataforma, escala, cadência, requisitos de entrega, fontes de assets, capacidade de interrupção e necessidades de movimento reduzido. Use apenas módulos pertinentes, isoladamente ou em conjunto. Para cada produção importante: planeje beats e timing, defina um modelo ou protótipo, implemente/renderize, inspecione quadros em contexto, revise evidências e refine. Se não renderizou ou não viu o resultado, diga isso e não declare inspeção visual concluída.

## Carregamento progressivo

Carregue `references/fundamentals/index.md` como base; depois leia apenas os módulos que atendem à tarefa. Para avaliar ou auditar, acrescente `references/audit/method.md`. A matriz tecnológica é um mapa comparativo, não uma recomendação universal. Veja `references/README.md` para o índice completo.

| Módulo | Use quando | Leitura |
| --- | --- | --- |
| `fundamentals` | Princípios, timing, spacing, staging e linguagem temporal | `references/fundamentals/index.md` |
| `ui-motion` | Microinterações, feedback, navegação e estados | `references/ui-motion/index.md` |
| `transitions` | Continuidade espacial, transições de estado e interrupção | `references/transitions/index.md` |
| `motion-graphics` | Tipografia, composição, máscaras, câmera e som | `references/motion-graphics/index.md` |
| `brand-motion` | Assinaturas, logo e gramática de marca | `references/brand-motion/index.md` |
| `game-motion` | HUD, combate, recompensa e VFX | `references/game-motion/index.md` |
| `editorial-motion` | Narrativa, colagem, documentário, storyboard e animatic | `references/editorial-motion/workflow.md` |
| `procedural-motion` | Matemática, simulação, partículas e geração | `references/procedural-motion/index.md` |
| `motion-systems` | Tokens, famílias e regras reutilizáveis | `references/motion-systems/index.md` |
| `rendering` | Render offline, exportação, codecs e handoff | `references/rendering/index.md` |
| `performance` | Profiling, orçamentos, frame pacing e otimização | `references/performance/index.md` |
| `accessibility` | Movimento reduzido, flashes, pausa e equivalentes | `references/accessibility.md` |
| `audit` | Revisão técnica, estética e baseada em evidências | `references/audit/method.md` |

## Fluxo de trabalho

1. **Enquadre o movimento.** Defina o que deve mudar na percepção ou no sistema. Registre meio de saída (interativo, tempo real ou render offline), ritmo, resolução, frame rate desejado, contexto de dispositivo, direção de arte, orçamento e condições de redução/pausa. Se a mudança já estiver clara e o custo de animação superar seu valor, escolha estado estático.
2. **Escolha a gramática.** Decida hierarquia, trajetória, timing/spacing, peso, easing, continuidade, pausas, relação com som e papel estético. Use os princípios como repertório, não como checklist universal. Leia `assets/patterns/catalog.md` e `assets/antipatterns/catalog.md` para decisões pertinentes.
3. **Selecione uma representação e ferramenta.** Fundamentos independentes da plataforma primeiro. Quando uma especificação agnóstica facilitar inspeção ou conversão, use `assets/schemas/motion-scene-v1.schema.json`. A representação documenta intenção e timeline; não é engine, não implica suporte de renderer nem converte automaticamente efeitos arbitrários.
4. **Construa e registre.** Use `scripts/motionkit.py` para validar cenas, gerar amostras de curvas/springs, tokens, storyboards e inspecionar assets locais. Registre parâmetros reproduzíveis em JSON. Para ferramentas externas (FFmpeg, browser, DCC ou engine), verifique disponibilidade, versão, licença e formato com `scripts/motionkit.py tools` e `references/technologies/technology-matrix.md`.
5. **Renderize e inspecione.** Reveja composição e legibilidade em movimento e em quadros-chave: início, aceleração, pico, settle, saída e loop. Confira sequência e cadência, não apenas um still ou uma métrica. Use labs para explorar variações e guarde parâmetros e resultados.
6. **Avalie e refine.** Separe fatos medidos, verificações determinísticas, alertas heurísticos e julgamento de direção de arte. Verifique acessibilidade, comportamento reduzido/interrompido, legibilidade, consistência, qualidade de render e custo no dispositivo alvo. Altere uma causa por vez quando investigar desempenho ou percepção.
7. **Entregue.** Inclua fonte editável, mídia renderizada nos formatos pedidos, especificação/parâmetros, versão das ferramentas, fontes/licenças de assets e limitações verificadas. Não prometa conversão ou interoperabilidade sem testar o caminho.

## Contratos locais

- Cena: `assets/schemas/motion-scene-v1.schema.json`, versão `1.0.0`. Um documento reúne cena, elementos, tracks, keyframes, dependências temporais, eventos, marcadores e variante reduzida. Validadores podem impor regras semânticas além do schema JSON.
- Resultado das ferramentas: `assets/schemas/tool-result-v1.schema.json`, versão `1.0.0`. Todo resultado identifica `analysis_kind` como `deterministic`, `measured`, `heuristic`, `simulation` ou `estimate`; inclui achados e limitações.
- CLI: `python3 scripts/motionkit.py <comando> --help`. JSON vai para stdout por padrão; `--out` grava um arquivo. Códigos de saída: `0` sem erros, `1` achados/validação reprovada, `2` erro de uso ou dependência/entrada inválida.
- Exemplos válidos e inválidos: `examples/`. Laboratórios independentes de instalação: abra os HTMLs de `labs/` localmente; exportam parâmetros JSON e incluem controles de movimento reduzido. Alguns não implementam renderização/export de vídeo.
- A biblioteca indexa links, metadados e exemplos procedurais originais. O índice não é permissão de redistribuição; confira licença de código, ferramenta, música, fonte, plugin e asset individualmente.

## Limites de decisão

Não há uma duração, easing, intensidade, frame rate ou número de partículas adequado a todo contexto. Um movimento de menu competitivo pode privilegiar latência e leitura de sinal; uma sequência documental pode privilegiar suspensão, textura e narrativa; um formulário administrativo pode precisar só de feedback discreto. Em jogos competitivos, exponha eventos de jogo sem esconder alvo, HUD ou causalidade; efeitos expressivos como hitstop e screen shake precisam de controle e opção reduzida apropriados. Uma heurística de mídia não certifica segurança, conformidade WCAG, qualidade estética, renderização final ou acessibilidade em tecnologias assistivas.

## Referências, integração e proveniência

Consulte `SOURCES.md` e a matriz tecnológica antes de escolher uma stack. A skill funciona com as próprias ferramentas e schema; referências a `vector-design`, `iconography-design`, `modern-web-development`, `software-performance`, `software-observability`, `testing-and-quality` e `pragmatic-engineering` são opcionais, sem dependência de runtime ou cópia de seus materiais. Consulte `references/integration.md` para limites de reaproveitamento e `CHANGELOG.md` para versão.
