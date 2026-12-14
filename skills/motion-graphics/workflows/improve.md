# Workflow: improve

## Carregue

`references/quality-assurance/three-gates.md`, profile e a referência que corresponde aos findings (timing, composition, typography, sound, rendering ou accessibility).

## Processo

1. Estabeleça baseline: copie metadados, hash, timestamps e frames críticos; preserve source e parâmetros do usuário.
2. Converta objetivo em evidência observável (“texto truncado em f=84”; “sem estado reduzido”), separe sintoma de causa provável.
3. Priorize por briefing, severidade, quantidade de cenas/saídas e custo de correção. Alterações focadas facilitam comparar.
4. Modifique fonte ou spec original; prefira parâmetros explícitos, tokens e estados determinísticos. Não aplique grade, easing ou transição só porque está no catálogo.
5. Re-renderize apenas trechos afetados para iteração, depois rode checks de regressão relevantes em formatos/alvos dependentes.
6. Compare source/final em timestamps comuns com contato sincronizado. Confirme leitura em motion, áudio, aspecto, acessibilidade e duração final.
7. Registre achados corrigidos, evidência antes/depois, limitações e assets/licenças.

## Saída

Fonte alterada, render/previews de comparação e relatório curto que identifique decisões e verificação real. Não declare melhoria estética como medida se foi julgamento; explique critério e evidência visual.
