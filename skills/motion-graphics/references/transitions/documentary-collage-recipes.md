# Documentary collage: recipes de movimento físico e emendas

Esta referência preserva a gramática técnica específica de `99phx/documentary-collage-motion`, adaptada como perfil opcional. Os valores são exemplos do projeto vertical 720×1280 e devem ser normalizados pela resolução, taxa de quadros, conteúdo, codec e duração do plano. A documentação upstream descreve esses padrões como renderizados e aprovados, mas não distribui os renders, medições brutas ou relatórios; por isso esta skill preserva a receita, não a alegação de validação independente.

## Seis curvas mestras preservadas

Os pontos abaixo são os pontos de controle CSS cúbicos (x1, y1, x2, y2) e mantêm os IDs do projeto. Use-os como família de presets do perfil, não como uma regra universal. O avaliador local amostra posição, velocidade e aceleração normalizadas, incluindo overshoot.

| ID | Curva | Uso descrito no perfil | Observação de adaptação |
| --- | --- | --- | --- |
| `EXPO_OUT_SNAP` | `cubic-bezier(0.12, 0.88, 0.16, 1.00)` | Entrada de recorte, cartão, pílula ou zoom-out revelador; forte aceleração inicial seguida por cauda. | Harmonize o settle com massa aparente e cadência de entrega. |
| `WHIP_BELL_INOUT` | `cubic-bezier(0.76, 0.00, 0.24, 1.00)` | Whip-pan ou deslocamento que precisa de pico central e desaceleração. | A coordenada x perto de 1 retarda a curva no início e fim; verifique velocidade amostrada, não apenas o apelido “bell”. |
| `ANTICIPATE_EXIT_IN` | `cubic-bezier(0.70, 0.00, 0.90, 0.20)` | Saída acelerada para corte, zoom ou blur direcional. | Seu fim é baixo; normalize a propriedade de destino e deixe a montagem decidir o ponto de corte. |
| `BACK_OVERSHOOT_POP` | `cubic-bezier(0.18, 1.28, 0.32, 1.00)` | Pop de selo, card ou palavra com assentamento curto. | A referência afirma 8–15% de overshoot, mas a curva CSS preservada atinge aproximadamente 1,026 (2,6%) em amostragem numérica. Para 8–15%, escolha outros pontos ou um spring e registre a mudança. |
| `SMOOTH_PAN_SINE` | `cubic-bezier(0.42, 0.00, 0.18, 1.00)` | Pan de observação, percurso de mesa ou rotação de câmera orgânica. | Os pontos de controle x são válidos, mas não correspondem literalmente à fórmula seno; confira perfil de velocidade no destino. |
| `NEVER_DEAD_DRIFT` | `linear` | Micro push, pull, drift ou movimento residual de câmera em um plano longo. | O nome expressa um motivo estilístico, não obrigação; repouso visual pode ser intencional. |

CLI para inspeção matemática: `python3 scripts/mg.py timing easing sample BACK_OVERSHOOT_POP --samples 501 --format svg`. O SVG separa progresso, velocidade e aceleração por diferenças finitas. Velocidade e aceleração são normalizadas no progresso, não unidades físicas; descontinuidades de `steps()` são aproximações amostradas.

## Sete entradas físicas

As entradas do upstream evitam fade genérico como padrão para colagem tátil; outras linguagens continuam livres para usar fade quando a intenção pedir.

1. **Rise Snap.** Comece abaixo do quadro, entre com escala ligeiramente maior, cruze o alvo e assente com rotação residual pequena. A fonte fornece deslocamentos diferentes em versões (por exemplo, +480 px em 0,30 s e +480 px em 0,45 s); trate-os como estudos alternativos, não uma especificação única.
2. **Heavy Drop + Rebound + Impact Shake.** Queda com aceleração, contato no frame declarado, compressão/rebound curto e tremor de câmera de 3 frames na cadência de referência. Vincule o áudio ao frame de contato. A amplitude depende de massa visual, lente simulada e tamanho de saída.
3. **3D Perspective Toss.** Cartão entra em perspectiva com rotações X/Y/Z, escala e deslocamento convergindo. O parent precisa definir perspectiva e a sombra deve concordar com a iluminação. Mapeie a projeção para CSS 3D, plano Blender ou câmera do compositor sem pressupor equivalência de motores.
4. **Brush ou Mask Clip-Path Reveal.** Revele tipografia ou imagem com matte direcional que segue a lógica do gesto. Garanta margem de rasterização, overscan e contraste durante estados parciais; desative ou simplifique para texto que precisa permanecer acessível.
5. **Hand-Follow-Path.** Revele o stroke SVG pelo comprimento de caminho e derive posição do nib do mesmo parâmetro normalizado. Calibre a ponta no asset e compartilhe a posição temporal entre traço e mão; evite atualizar com relógio de parede ou estado não determinístico.
6. **Stop-Motion Background Swap.** Alterne placas discretas de jornal/ledger em holds declarados enquanto foreground e câmera podem permanecer contínuos. O intervalo de 0,36–0,44 s pertence ao exemplo do perfil; ajuste à leitura e ao contraste de movimento.
7. **Anchor-Locked Match-Cut Montage.** Mantenha âncora do objeto em posição estável e acelere as trocas de fundo; golpe de escala, retícula e clique podem acentuar cortes. Diferencie corte intencional de flicker, preserve duração suficiente para reconhecer cada fundo e evite frequência de flash perigosa.

## Quatro emendas físicas do perfil

Estas receitas complementam os 18 IDs de transição no catálogo. Cada uma também está disponível como entrada `recipe.*` para busca declarativa. `Speed-Blur Seam Law` descreve a técnica original de parear saída e entrada: direção, âncora e pico de velocidade devem concordar através do corte. Ela não é uma lei universal e blur nunca deve mascarar continuidade incorreta.

### Speed-blur com varredura de rotação Z

Exemplo de zoom: saída acelera para escala aproximada de 2,35 e blur 0→14 px em 0,22 s; chegada inicia entre 0,78× e 1,36× e recupera foco em cerca de 0,24 s. Exemplo de whip-pan: saída e entrada compartilham o eixo e o vetor, com valores de deslocamento normalizados pelo quadro. Para sweep em Z, a fonte usa rotação próxima de 38 graus e overscan de aproximadamente 160 px. Esses números variam com proporção e lente simulada. Faça overscan suficiente para que nenhum canto revele vazio; procure black flashes frame a frame.

### Two-Sided Silhouette Lens Wipe

Uma única silhueta de foreground atravessa o final do plano A, ocupa toda a tela no frame do corte e continua no plano B até sair pelo lado oposto. A fonte propõe primeiro trecho de 0,58 s e segundo de 0,34 s em um canvas largo. Para adaptar, calcule a cobertura pela máscara composta em vez de confiar em coordenadas em pixels. A mesma escala e o mesmo sentido de movimento precisam atravessar o corte.

### 1:1 Scale-Matched Hollow Portal Fly-Through

Expanda uma lente, anel ou objeto vazado envolvendo uma prévia recortada do plano B. Compense a escala interna e comece a câmera de B no mesmo fator de enquadramento efetivo. Exemplo documentado: rig 1,0→5,8×, mundo dentro do portal 0,72→0,25 e câmera de B 1,42→1,0. A igualdade aproximada de escalas só serve como ponto inicial: compare crop, âncora, pixels, borda, alfa e foco nos frames imediatamente antes/depois do handoff. Máscara circular ou curvada pode produzir aliasing depois de compressão.

### Pixel-Exact Torn-Paper Rip

Capture a imagem final já renderizada do plano A. No plano B, mapeie essa placa às metades esquerda/direita de uma máscara complementar irregular. Mantenha fibras invisíveis até o rasgo começar para evitar uma seam prematura; abra as metades e revele o plano B por trás. A referência sugere início em 0,02 s, entrada do próximo objeto em 0,08 s e movimento de aproximadamente ±560 px por 0,44 s. Regere a placa sempre que o render de A mudar e compare crop, cor, alpha, dimensões e frame. Nunca substitua a placa por textura vazia antes da separação.

## Looks, módulos visuais e tipografia do perfil

### Looks e variações Creative Remix

| Variante | Paleta/material | Gramática de acabamento | Uso dentro do perfil |
| --- | --- | --- | --- |
| **Look A — Editorial Archival CRT** | Papel cinza claro (`#bfc0bf`), carvão (`#080808`), tinta, azul/coral/verde/dourado como acentos seletivos. | A fonte propõe posterização temporal perto de 10 fps; microblur, scanlines senoidais com período aproximado H/238 e depth 0,132, canais R/B deslocados progressivamente até ±1,7 px nas bordas, halation em highlights, halftone opcional e grão gaussiano leve (σ declarado 3,2–3,6 em escala 0–255). Vinheta clara quase nula. | Biografia, ciência, finanças e arquivo de tecnologia contemporânea quando essa referência for desejada. Teste contraste, leitura e flashes. |
| **Look B — Vintage Parchment Scrapbook** | Pergaminho (`#e6d0a9`), madeira (`#463725`), tinta café (`#1c140d`), vermelho selo (`#8c241b`) e latão (`#c7a25a`). | A fonte propõe perto de 12 fps, grade sépia/âmbar, sem scanlines/RGB split, textura de papel Multiply em baixa opacidade, grão discreto e vinheta forte com razão canto/centro por volta de 0,33–0,39. | História, invenções, documentos e objetos artesanais; não use para falsificar envelhecimento ou autenticidade de um documento. |
| **Chapter-Split Hybrid** | Abre em papel/âmbar e migra para cinza/azul digital na fronteira entre passado e presente. | Trate a mudança de cor, contraste, exposição, textura e cadência como arco de capítulo explícito; mantenha continuidade de leitura. | Narrativas sobre transformação temporal ou tecnológica. |
| **Cyanotype Blueprint** | Azul prussiano profundo, traços brancos e acento âmbar discreto. | Diagrama, grade, linhas e etiquetas técnicas substituem grão/scanlines. | Engenharia, arquitetura, aviação, patentes e processos técnicos. |
| **Broadsheet / Microfilm** | Papel jornal, tinta escura e marca-texto vermelho ou amarelo. | Colunas, recortes, sublinhados e textura impressa; não invente manchetes que pareçam fontes. | Investigação, finanças e jornalismo, preservando atribuição e contexto do documento real. |
| **Dark Telemetry / War Room** | Carvão, grade de baixa opacidade, ciano/âmbar ou verde radar. | Malha, radar, curvas topográficas e glow pequeno; se houver dado, preserve escalas e origem. | Geopolítica, aviação e sistemas complexos em linguagem de painel analítico ou ficcional identificada. |

Os parâmetros são valores reportados pelo projeto original, não calibração independente desta skill: o commit não contém imagens ou medições brutas suficientes para revalidar a promessa de aparência “forense”. Trate como pontos de partida e inspecione a exportação real. Posters em 10/12 fps e texturas eletrônicas são escolhas exclusivas destas variantes.

### Os 14 módulos gráficos recorrentes

| Módulo | Composição e movimento | Verificação específica |
| --- | --- | --- |
| **1. Flash card palavra a palavra** | Uma palavra serifada em fundo de papel; troca em estresse falado, com pequena pausa antes do clímax e pop curto opcional. | Duração de leitura e alinhamento com fala; o hold vazio deve ser intencional. |
| **2. Typewriter + seleção iOS** | Documento/patente desbotado; texto cresce por steps; caixa de seleção e handles expandem com os caracteres; punch-in opcional. | Texto real e fonte legível; caixa não pode sugerir UI funcional se for apenas encenação. |
| **3. Callout desenhado e seta curva** | Círculo ou seta SVG revelados pelo comprimento de path (fonte sugere cerca de 0,32–0,42 s). | A ponta aponta para o detalhe correto; caminho não cobre informação. |
| **4. Diorama parallax 2.5D** | Fundo, meio-plano, herói recortado e oclusor de foreground em profundidades declaradas, com velocidades diferentes. | Disocclusion, cobertura, bordas, escala e direção devem se manter plausíveis. |
| **5. Texto atrás do sujeito** | Manchete de grande escala atrás de alpha recortado/rotoscopiado. | Matte precisa preservar cabelo/bordas e texto tem de continuar inteligível. |
| **6. Faixa cilíndrica 3D** | Fita curva com segmento traseiro, personagem e frente tipográfica em planos de profundidade diferentes. | Oclusão e curvatura precisam concordar; testar aliasing e o movimento dentro da máscara. |
| **7. Odometer / slot-machine timeline** | Datas em coluna dentro de máscara vertical com holds e deslocamento de desaceleração. | Datas, lacunas e ordem temporal exatas; não sugerir continuidade entre amostras ausentes. |
| **8. Virada de página 3D** | Livro sobre mesa; rotação ao redor da lombada com sombra/verso, viradas discretas ou contínuas. | Página não desaparece, espessura e eixo são coerentes, e datas não passam rápido demais. |
| **9. Anéis de radar e pílulas em cascata** | Anéis concêntricos com pills entrando em stagger diagonal sobre fundo escuro. | Contraste, ordem de aparecimento e semântica de cada rótulo; limitar brilho repetitivo. |
| **10. Balão de HQ / carimbo** | Balão nasce de escala baixa; selo pesado pode cair, comprimir e assentar. | Direção do impacto, ponto de origem e leitura não devem competir com o beat falado. |
| **11. Ink-bleed orgânico** | Turbulence/displacement e blur diminuem enquanto tipografia emerge no papel. | Não comprometer contorno/legibilidade; manter filtro estável entre browsers/renderers. |
| **12. Conspiracy pinboard** | Recortes inclinados, alfinetes e linhas conectam evidências; rack focus pode priorizar cartão. | Linhas não afirmam causalidade sem evidência; câmera não pode esconder fontes. |
| **13. Metáfora gráfica / diagrama** | Espaço minimalista (ex.: oceano, trajetória, moedas) torna tese ou hipótese visível. | Eixos, escalas, causalidade e grau de abstração devem ser explícitos. |
| **14. Moldura de museu / Polaroid** | Foto/clipe em passe-partout, sombra e legenda abaixo ou ao lado. | Fonte, licença, data/contexto e texto da legenda permanecem ligados ao asset. |

### Tipografia e sincronização sonora do perfil

A referência de origem sugere quatro funções tipográficas: serif itálica editorial, sans de headline, condensada para caps e monoespaçada de arquivo. Os nomes citados na fonte incluem Playfair Display/EB Garamond, Inter, Oswald/League Gothic e Space Mono/IBM Plex Mono. Nenhuma fonte é redistribuída: confira licença, versão, fallback, acentos/idiomas e embed antes de usar em produção.

Mapeamento de cues típico deste perfil (não obrigação de outros estilos):

| Evento | Cue candidato | Sincronia a prototipar |
| --- | --- | --- |
| Whip/zoom/entrada acelerada | whoosh de papel ou ar | ligeiramente antes do pico (o upstream sugere −2 frames) |
| Typewriter, seleção ou odometer | clique mecânico | por caractere ou step que realmente aparece |
| Caneta, seta ou círculo desenhado | risco de pena/lápis | durante o avanço do path |
| Queda, livro ou carimbo em contato | thud grave/desk slam | frame de contato declarado |
| Rasgo, dobra ou crinkle | fibras/papel | acompanha a abertura física e a cadência escolhida |
| Página, pop, moeda, zíper ou shutter | flick/pop/clink/zip/shutter | no evento visual correspondente |

Compense latência de execução, sample rate e encoder ao comparar com o frame final. Os BPM e estilos musicais citados na fonte não são requisitos universais; música e foley precisam ser licenciados ou gerados com proveniência registrada.

O método Creative Remix Engine e a matriz de metáforas ficam em [`../art-direction/visual-storytelling.md`](../art-direction/visual-storytelling.md); técnicas de recorte/2.5D estão em [`../quality-assurance/assets-and-rights.md`](../quality-assurance/assets-and-rights.md) e [`../composition/dynamic-composition.md`](../composition/dynamic-composition.md). Use as receitas para recombinar paleta/mundo, espaço, técnica, metáfora, gramática temporal e acabamento sem repetir roteiros prontos.

## Verificação e limites de evidência

- Os IDs dos presets e famílias de transição são preservados com origem MIT no catálogo. Parâmetros físicos são referências específicas de projeto, não medições universais.
- A descrição upstream alega análise de 2.951 frames, Optical Flow, nitidez e resultados Gate 3. O commit consultado não contém vídeos, dados brutos, fixtures, testes ou relatórios para reproduzir esses resultados; trate números descritos como alegações da documentação original.
- Houve divergência de parâmetros dentro do próprio material (por exemplo, deslocamento/duração de Rise Snap e fase de posterização). Escolha um valor por produção, registre-o e valide no render final.
- A inspeção automatizada local mede hashes de frames e oferece Optical Flow opcional em imagens amostradas. Nenhum desses sinais identifica sozinho o motor ou a interpolação usada na criação original.
- Faça Gate 1 para recorte/proveniência, Gate 2 para desenho de movimento e continuidade, e Gate 3 sobre frames e áudio efetivamente renderizados. Um render sem erro não aprova a seam.
