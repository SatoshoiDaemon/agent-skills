# Auditoria em três gates

Os gates devem criar evidência localizável, não uma palavra “PASS” sem material conferível. Um render bem-sucedido mostra que encoder concluiu, não que o filme comunica corretamente. Automatize verificações determinísticas; rotule toda heurística; peça inspeção humana para qualidade visual, narrativa, continuidade percebida e risco de acessibilidade.

Cada finding inclui `id`, gate, severidade (`blocker`, `major`, `minor`, `note`), timestamp/frame, evidência (imagem/log/medida), confiança/limite, causa provável, recomendação e estado (`open`, `accepted`, `fixed`, `retested`). A severidade considera intenção e destino. Findings sem timestamp ainda devem ter caminho de asset/track/parte identificável.

## Gate 1 — Assets

**Automatize quando viável:** existência e checksum; tipo, codec, resolução e duração; dimensões, aspect ratio, alpha/pixel format; frames pretos; cor/profile; nomes/estrutura; campos de licença, fonte e atribuição; assets ausentes e referências externas.

**Inspecione visualmente:** qualidade de recorte em fundo claro/escuro e textura real; halo/spill; borda e cabelo; transparência; fidelidade após resize; consistência de luz, escala, grain e direção; artefatos; adequação ao perfil; versão e licença da fonte. Checkerboard é auxílio, não prova de matte bom. Confirme reuso e licença por arquivo, modelo, fonte, dataset, áudio e textura.

Relate frame/asset, resolução, cobertura de alpha, checksum e proveniência. Para IA generativa ou modelo, registre provedor/versão e política aplicável quando forem usados.

## Gate 2 — Composição

**Automatize:** parse/compilação, caminhos e assets faltantes, tamanho/fps/duração da timeline, easing válido, keyframe fora do intervalo, relações de cue, safe area geométrica configurada, bounds/crop, função determinística de frame e checks de schema.

**Inspecione visualmente:** hierarquia, legibilidade e duração de leitura; composição em proporções e tamanhos efetivos; curvas, peso, settle e overlaps; continuidade de espaço; oclusão/camada 2.5D; contraste; tempo com/sem som; foco da câmera; motion blur; reação a interrupção e versão reduzida. Renderize stills estratégicos e sequência por beat, não uma única contact sheet sem ordem.

Entregue planilha com frames/timestamps e findings que possam ser reproduzidos. Corrija antes do render caro defeitos estruturais ou de conteúdo.

## Gate 3 — Master renderizado

**Automatize:** decode integral, resolução, duração, FPS declarado, timebase, codec/container, channels, alpha, áudio presente, frame hash, duplicatas, freeze/black candidates, scene cut candidates, luma/cor amostradas, loudness/sample peak/true peak, clipping, início/fim de áudio e conformidade com export spec.

**Inspecione visualmente/audivelmente:** frames realmente renderizados; cada transição e seam; cadence e judder; congelamentos que não são intenção; artefatos de composição; halos; letras; safe areas; proporções; grade e compressão; sync; mix; atendimento ao briefing; acessibilidade, flashes e preferência de movimento reduzido.

Uma detecção de freeze encontra trechos quase sem mudança, não “falhas”; filme pode conter still intencional. Scene score pode errar transições graduais/flashes. Pixel MAE não mede qualidade perceptual. Associe finding ao contexto e preserve evidência.

## Matriz de evidência

| Tipo | Exemplo | Afirmação permitida |
| --- | --- | --- |
| Determinístico | resolução lida por ffprobe difere da esperada | “o arquivo tem X×Y; spec pede A×B” |
| Medido | 12% hashes de frames adjacentes são idênticos | “o decoder encontrou repetição exata em X frames” |
| Heurístico | freezedetect marcou 2.4s | “revisar possível hold/freeze neste intervalo” |
| Inspeção | lettering fica fora de tela em 00:03.12 | “o frame renderizado corta texto; evidência anexa” |
| Julgamento | ritmo não combina com tensão pedida | declarar critério/briefing e evidência temporal |

## Relatório

O schema está em `../../schemas/audit-report-v1.schema.json`. Não chame uma auditoria de humana se frames não foram vistos ou áudio não foi ouvido. Registre ferramentas, versões, parâmetros, arquivos, limitações e status de cada gate.
