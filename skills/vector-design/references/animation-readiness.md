# Preparação para animação

Esta skill prepara a estrutura de um asset quando ele poderá se mover depois; não define timing, coreografia, easing ou direção de motion design.

## Estrutura estática reutilizável

- Separe partes que podem receber movimentos independentes em grupos significativos; nomeie IDs estáveis pela função visual, não pela ordem acidental no arquivo.
- Escolha a origem local e o pivô que representam a ação provável. Transformações em volta de uma origem coerente evitam reposicionamento manual posterior.
- Mantenha camadas que se sobrepõem em uma ordem clara e deixe espaço para rotações, translações ou mudanças de escala que não devem expor buracos.
- Para morfismo, preserve correspondência e ordem de segmentos entre estados; dois paths com aparência semelhante podem não interpolar de forma estável se suas topologias diferirem.
- Prefira geometrias simples quando a animação precisar interpolar. Filters, masks e `use` podem depender do runtime; teste no renderer ou runtime final.
- Preserve um SVG mestre estático idêntico ao estado de repouso. Animação é uma variante ou comportamento do host, não um motivo para comprometer o master.

## Entrega mínima

Documente IDs, pivôs, grupos que podem se mover, estado inicial/final e restrições conhecidas. Inclua estados separados se uma interpolação não for desejável. O agente de motion deverá validar no runtime-alvo; a análise estrutural desta skill não prova que uma animação será fluida ou compatível.
