# Schemas e contratos

## `motion-scene-v1.schema.json`

O contrato `1.0.0` descreve dimensões e frame rate da cena, elementos e camadas, transformações, tracks e keyframes, easing, propriedades, eventos, dependências sem ciclos, loop, markers e uma variante reduzida. JSON Schema valida formato; `scripts/motionkit.py validate` também valida referências, ordem temporal e limites da timeline. Nem o schema nem o validador são uma engine.

Os tipos de valor são números, vetores curtos, strings ou objetos simples. Strings podem representar conteúdo como cor, texto ou path; o significado e a unidade da propriedade devem ser declarados no campo `property`/`unit`. Efeitos e renderer específicos são metadados/extensões planejadas, não promessa de conversão executável.

## `tool-result-v1.schema.json`

Resultados têm versão, nome de ferramenta, status e `analysis_kind`: `deterministic`, `measured`, `heuristic`, `simulation` ou `estimate`. Achados têm código, severidade, descrição e localização opcional. `limitations` explicita escopo. Os comandos da CLI imprimem JSON para stdout; mensagens de falha vão como resultado estruturado para stderr.

## Exemplos

- Válido: [`examples/brand-reveal.motion.json`](../../examples/brand-reveal.motion.json).
- Inválido pelo schema (tipo de dimensão): [`examples/invalid-schema.motion.json`](../../examples/invalid-schema.motion.json).
- Compatível com o schema, mas inválido semanticamente (referência ausente, duração fora da cena e easing quebrado): [`examples/invalid-timeline.motion.json`](../../examples/invalid-timeline.motion.json).
- Família para comparar timings: [`examples/brand-family.json`](../../examples/brand-family.json).

O validador JSON Schema 2020-12 deve aceitar o exemplo válido e rejeitar `invalid-schema.motion.json`. A CLI em Python stdlib também rejeita `invalid-timeline.motion.json` por regras semânticas; ela não afirma implementar o validador completo JSON Schema.
