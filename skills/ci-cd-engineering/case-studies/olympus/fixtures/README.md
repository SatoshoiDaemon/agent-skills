# Fixtures Olympus sanitizadas

`representative-pipeline.ir.json` é um fixture estrutural em IR normalizado, criado para esta skill a partir de relações observáveis no ZIP. Não é uma cópia de workflow pronta para deploy. IDs, nomes de componentes, paths e labels foram generalizados. Não há URLs, IDs de conta/aplicação, valores de segredo ou credenciais.

O fixture conserva apenas o que a análise estática permite representar: eventos, dependências, tipo de runner, chamadas reutilizáveis, artefatos por etapa e cardinalidade dinâmica de matriz. Duração e multiplicador são `null` porque não havia dados de execução nem política de faturamento no ZIP. Ele deve, portanto, resultar em “informação insuficiente” para projeção de minutos — nunca em uma estimativa zero.

Validar com as ferramentas da skill:

```bash
PYTHONPATH=../../scripts python -m cicd_tools validate --input fixtures/representative-pipeline.ir.json
PYTHONPATH=../../scripts python -m cicd_tools analyze --input fixtures/representative-pipeline.ir.json
```

Os valores de duração da seção de cenários no estudo de caso são estimativas narrativas separadas. Não devem ser copiados para este fixture sem uma etiqueta de estimativa e sem especificar frequência, retries, cancelamentos, matriz, reserva e multiplicadores.
