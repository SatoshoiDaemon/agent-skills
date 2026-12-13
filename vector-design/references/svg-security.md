# Segurança de SVG

SVG combina estrutura vetorial com funcionalidades de documento. Arquivos recebidos podem conter conteúdo ativo, recursos remotos ou referências a caminhos locais. Uma auditoria estática ajuda a localizar riscos; não prova que um arquivo esteja seguro para abrir em qualquer programa.

## Conteúdo a inspecionar

- Elementos `script`, handlers de evento como `onload`, e elementos HTML via `foreignObject`.
- `href`/`xlink:href` externos, recursos `file:`, esquemas inesperados e imagens ou fontes remotas.
- CSS interno ou em atributo `style`: `url(...)`, `@import` e valores que carreguem outros recursos.
- DTD e declarações de entidades XML, metadados suspeitos, referências internas quebradas e IDs duplicados.
- `image`, `feImage`, conteúdo embutido em `data:` e elementos animados. Podem ser válidos para um asset, mas alteram a superfície de risco, a natureza vetorial ou o conteúdo ao longo do tempo.

## Fluxo defensivo

1. Trate arquivos externos como entrada não confiável; não os renderize automaticamente dentro de um ambiente com credenciais, arquivos locais sensíveis ou rede irrestrita.
2. Execute a análise estática e examine todas as referências. `scripts/svg_audit.py` bloqueia DTD/entidades no parser próprio e relata categorias de risco; falsos positivos e construções não reconhecidas continuam possíveis.
3. Para uma prévia, remova ou bloqueie conteúdo ativo e referências externas por um sanitizador mantido ou use um renderer isolado com política restritiva. O script de preview recusa findings marcados como risco antes de renderizar.
4. Mantenha as saídas sem JavaScript, sem handlers e sem dependências remotas quando o asset só precisa desenhar.
5. Revalide a versão que será entregue, não uma versão anterior ou apenas o input.

Não tente “sanitizar” uma entrada arbitrária com regex nem interprete a palavra “safe” no relatório como certificação. A lista desta auditoria é deliberadamente conservadora; verifique o spec de segurança do consumidor e a ferramenta em uso.

### Limite dos scripts

O auditor é um scanner local, não um sandbox, validador XML completo, antivírus ou sanitizador certificado. Ele detecta padrões comuns por estrutura XML e strings; CSS moderno, namespaces não usuais, recursos embutidos e comportamento específico de renderer podem escapar. Para sistemas que aceitam uploads, use defesa em profundidade no pipeline da aplicação.
