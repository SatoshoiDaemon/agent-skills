# Engenharia SVG para iconografia

Produza SVG simples, previsível e editável. Preserve viewBox e proporção, forneça `width`/`height` conforme o contrato de integração e use paths/elementos que o renderer-alvo suporte. `currentColor` é útil para glyph monocromático; cores intrínsecas são adequadas quando fazem parte da identidade.

## Semântica e componentes

- Use `title`/`desc` apenas quando o SVG estiver atuando como imagem com descrição própria; no controle interativo, o nome acessível deve estar no componente hospedeiro.
- Dê IDs estáveis a layers quando houver alteração por estado, animação ou recoloração.
- Sprites e `<symbol>/<use>` reduzem repetição em alguns ambientes, mas teste a compatibilidade, herança de CSS e acessibilidade no stack real.
- Não misture tamanho visual com padding da área interativa. Nomeie o asset pelo conceito e variante, não pela cor temporária.

## Segurança e previsibilidade

SVG é um documento ativo em alguns contextos. Para preview de origem externa, recuse scripts, handlers de evento, DTD/entidades, folhas CSS importadas, referências de rede e imagens embutidas desconhecidas. Evite abrir assets não confiáveis num ambiente com privilégios. Uma auditoria estática não é um sanitizador completo; prefira pipeline/renderizador confiável e limites de tamanho.

Use somente recursos inline ou aprovados pelo pipeline. Não declare compatibilidade universal com base em um único renderer. Após otimização, compare antes/depois renderizados; mantenha o master editável se camadas, IDs ou estrutura forem usados pelo próximo editor.
