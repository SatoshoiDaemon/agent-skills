# Documentary collage

Perfil de montagem audiovisual que combina fotografia, arquivo, tipografia, recortes, texturas e movimento para produzir uma leitura documental ou ensaística. Sua gramática é uma opção autoral, não a aparência padrão de motion graphics. O projeto-base e seus catálogos devem ser tratados como uma linhagem estética específica.

## Gramática visual

- Colagem de materiais com proveniência visível: fotografias, documentos, mapas, diagramas e recortes conservam sinais de sua origem quando isso ajuda a leitura.
- Sobreposições, bordas de recorte, máscaras e variações de escala podem enfatizar evidência, memória, arquivo ou associação; não devem sugerir autenticidade documental que o material não possui.
- Granulação, papel, poeira, halation, scanlines, aberração cromática e desgaste são opções de acabamento motivadas pelo conteúdo. Escolha poucos sinais coerentes, não uma camada automática de “vintage”.
- Use as seis curvas mestras e o catálogo de 18 transições preservados no material de referência deste perfil; mantenha IDs, parâmetros e proveniência ao adaptar. Não invente uma correspondência entre um nome novo e um item upstream sem registrar a transformação.
- Para pontos de controle, sete entradas físicas, quatro emendas hero, Looks A/B e as inconsistências registradas na fonte, consulte [`references/transitions/documentary-collage-recipes.md`](../references/transitions/documentary-collage-recipes.md).

## Características temporais

- O ritmo pode alternar observação sustentada, montagem associativa e aceleração pontual. As pausas têm valor narrativo.
- 10 ou 12 fps podem criar posterização intencional, mas a composição e a leitura precisam continuar estáveis. Em outras cadências, preserve o caráter por spacing, hold e desenho de movimento.
- Movimento residual contínuo pode manter uma colagem viva, mas só quando não competir com texto, evidência ou contemplação.
- Entradas físicas podem combinar antecipação, aceleração, contato, overshoot curto e settle; a inércia deve corresponder ao material representado.

## Técnicas recomendadas

Recorte e máscara com borda deliberada; separação em planos e parallax moderado; animação de documentos e mapas; tracking 2.5D; keyframes com curvas do perfil; composição de grão por camada; match cut por forma, gesto, palavra ou direção; sound design de papel, projetor, fita, impacto ou ruído quando justificável. Rotoscopia e reconstrução de fundo devem conservar artefatos e limites de confiança.

## Composição

Organize a tela em planos legíveis e estabeleça qual camada carrega a evidência e qual oferece comentário. Preserve a hierarquia entre imagem, texto e textura. A profundidade não implica espaço 3D real: declare o plano de foco e evite parallax que distorça relações ou escalas documentais. Reserve margens seguras conforme a entrega e teste crops.

## Usos adequados

Ensaios visuais, documentários, explicações históricas, campanhas editoriais, títulos, visualização de arquivo e narrativas que se beneficiem de materialidade e associação visual. Pode ser adaptado para outros fins se a metáfora e a textura forem compatíveis com o briefing.

## Antipadrões

- Tratar ruído, scanlines, jitter, grão ou chromatic aberration como prova de autenticidade.
- Aplicar posterização em 10/12 fps, movimento residual constante ou desgaste a todo projeto.
- Obedecer proibições de transição deste perfil fora de uma produção que explicitamente adote sua gramática ou precise de continuidade com ela.
- Fazer parallax esconder o conteúdo, cortar texto relevante ou sugerir profundidade inexistente em uma fonte.
- Usar arquivo sem licença, data, autor ou contexto verificável como se fosse evidência.

## Pontos de referência

- Projeto de origem e proveniência: [99phx/documentary-collage-motion](https://github.com/99phx/documentary-collage-motion). Consulte o commit e NOTICE da skill para saber o que foi preservado, adaptado ou apenas estudado.
- Adobe After Effects — [animar texto](https://helpx.adobe.com/after-effects/using/animating-text.html) e [máscaras e formas](https://helpx.adobe.com/after-effects/using/alpha-channels-masks-mattes.html), como documentação de técnicas, não dependência.
- [Library of Congress — digital collections](https://www.loc.gov/collections/): referência para metadados, contexto e consulta de materiais de arquivo; cada item mantém seus termos próprios.

## Critérios de QA do perfil

1. Para cada imagem, documento, fonte e áudio: registrar origem, licença, data/contexto conhecidos e transformações. Marcar hipóteses como hipóteses.
2. Revisar os três gates: assets (integridade, alpha e recortes); composição (hierarquia, legibilidade, ritmo e continuidade); render final (cadência, transições, artefatos, sync e conformidade).
3. Inspecionar início, contato, settle, holds, transições e saída em frames efetivamente renderizados. Comparar a textura aplicada em trechos claros, escuros e com texto fino.
4. Confirmar que transições e curvas adaptadas do upstream mantêm proveniência e que restrições estilísticas permanecem confinadas a este perfil.

## Considerações de acessibilidade

Evite flashes, cintilação de scanlines e jitter de alta frequência; limite movimento de câmera e parallax para espectadores sensíveis. Mantenha contraste e tempo de leitura suficientes, especialmente sobre material fotográfico. Forneça legendas/transcrição quando houver fala, não dependa só de cor ou textura para indicar evidência, e prepare uma variante reduzida com menos tremor, deslocamento e camadas móveis quando o contexto exigir.
