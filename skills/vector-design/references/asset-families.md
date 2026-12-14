# Famílias e gramáticas visuais

Consistência não significa copiar um master e trocar a cor. Uma família compartilha relações reconhecíveis e permite diferenças que comunicam conteúdo, escala, estado ou categoria.

## Ler uma coleção existente

Escolha membros representativos, variantes e outliers. Compare-os em tamanho e fundo equivalentes. Registre observações em camadas:

1. **Invariantes:** silhueta, proporção, moldura, perspectiva, alinhamento, construção ou elemento repetido.
2. **Tokens:** cores aprovadas, espessuras, raios, ângulos, unidades, espaçamentos e contrastes.
3. **Regras de composição:** posição do foco, margens, hierarquia, uso do negativo, densidade, direção de luz e ornamento.
4. **Faixa de variação:** quais partes podem mudar, quanto podem mudar e o que cada mudança significa.
5. **Exceções:** correções ópticas, níveis raros, crops ou estados que quebram uma regra com intenção.

Não deduza regra a partir de um único exemplo ou de ruído do arquivo-fonte. Se dois membros divergem, determine se é uma variante planejada, uma evolução ou uma inconsistência antes de adicionar o próximo.

## Definir uma nova família

Descreva em termos que outro agente consiga aplicar: unidade de construção, viewBox ou proporções, silhueta, paleta nomeada, tratamentos de borda, densidade, perspectiva, iluminação, camadas, ornamento e regras de variação. Inclua também o que deve permanecer diferente entre membros para que categorias ou estados não colapsem.

Use `assets/templates/family-spec.example.json` como ponto de partida. O formato é simples e declarativo; campos de tokens que o script conhece podem ser comparados automaticamente, enquanto diretrizes semânticas continuam humanas. Não preencha uma métrica apenas para torná-la mensurável.

## Comparar e evoluir

Gere renderizações lado a lado com crop e tamanho equivalentes. Avalie consistência das relações, não pixel idêntico. Uma exceção está correta quando a forma precisa responder a uma diferença real e a família continua reconhecível. Marque o motivo no spec. Atualize o spec e os exemplos quando a gramática mudar; não corrija retrospectivamente diferenças intencionais só para reduzir um relatório.

## Validação automatizada

`scripts/family_report.py spec.json` pode verificar viewBox, cores e espessuras listadas no spec, além de reportar contagens estruturais. Esses dados podem revelar divergências, mas não avaliam semelhança percebida, ritmo, legibilidade ou qualidade. Veja `scripts/README.md`.
