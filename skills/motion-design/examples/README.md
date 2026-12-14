# Exemplos

- `brand-reveal.motion.json`: cena válida com elementos, tracks, keyframes, easing, evento, marker e alternativa reduced.
- `invalid-schema.motion.json`: forma incompatível com o schema (dimensão com tipo incorreto).
- `invalid-timeline.motion.json`: forma compatível com o schema, mas timeline semanticamente inválida (alvo ausente, easing fora de range e keyframe fora de duração).
- `brand-family.json`: dados para heurística de consistência.
- `../assets/motion-tokens/`: tokens por contexto com ressalva explícita de ponto de partida.

Gere uma prancha original com:

```sh
python3 scripts/motionkit.py storyboard examples/brand-reveal.motion.json /tmp/brand-preview.svg
```

O storyboard é um SVG simplificado, não conversão fiel de qualquer formato nem render completo. Revise o arquivo produzido visualmente.
