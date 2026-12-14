---
name: motion-graphics
description: "Plan, create, adapt, render, analyze, and audit motion graphics, animation, audiovisual sequences, and motion systems across platforms and tools. Use whenever timing, movement, temporal composition, transition, or audiovisual synchronization matters."
license: MIT
metadata:
  version: "1.0.0"
---

# Motion Graphics

Use this skill to deliver concrete audiovisual work and verifiable production evidence. Respond in the user's language. Start from intent, audience, delivery context, motion sensitivity, material, timebase and budget; do not impose one aesthetic, frame rate, duration, easing family, engine, or tool. The central methods work without subagents, image generation, GPU, external services, or a specific production framework.

## Route the workflow

Open only the requested workflow, then its listed references and relevant profile.

| Goal | Workflow |
| --- | --- |
| Create animation or audiovisual production | [`workflows/create.md`](workflows/create.md) |
| Audit an existing project or render | [`workflows/audit.md`](workflows/audit.md) |
| Correct or improve a production | [`workflows/improve.md`](workflows/improve.md) |
| Decompose a video reference | [`workflows/analyze-reference.md`](workflows/analyze-reference.md) |
| Produce, segment, prepare or source assets | [`workflows/generate-assets.md`](workflows/generate-assets.md) |
| Establish a consistent motion language | [`workflows/design-motion-system.md`](workflows/design-motion-system.md) |
| Render and validate deliverables | [`workflows/render.md`](workflows/render.md) |
| Adapt for another format or technology | [`workflows/adapt.md`](workflows/adapt.md) |

## Progressive knowledge loading

For a general animation problem, start with [`references/fundamentals/animation-principles.md`](references/fundamentals/animation-principles.md) and [`references/fundamentals/timing-cadence.md`](references/fundamentals/timing-cadence.md). Select one aesthetic/functional profile from [`profiles/`](profiles/) when useful; profiles are independent, combinable choices, not universal constraints.

| Need | Load |
| --- | --- |
| physics, inertia, springs, procedural motion | `references/motion-physics/physical-motion.md` |
| storytelling, storyboard, metaphors, remix | `references/art-direction/visual-storytelling.md` |
| hierarchy, dynamic layout, layers, parallax | `references/composition/dynamic-composition.md` |
| kinetic type, numbers, writing path | `references/typography/kinetic-type.md` |
| camera, lens, focus, continuity, montage | `references/cinematography/camera-and-editing.md` |
| transition recipes | `references/transitions/catalog.md`; use `references/transitions/documentary-collage-recipes.md` for the documentary-collage-specific physical recipes |
| foley, audio envelopes, sync, loudness | `references/sound-design/audio-cues.md` |
| grading, alpha, texture, codec | `references/post-production/finishing.md` |
| deterministic rendering, timestamps, resources | `references/rendering/deterministic-rendering.md` |
| production debugging | `references/rendering/production-gotchas.md` |
| evidence-based quality control | `references/quality-assurance/three-gates.md` |
| accessibility and reduced motion | `references/quality-assurance/accessibility.md` |
| audiovisual reference analysis | `references/quality-assurance/reference-analysis.md` |
| licensing/provenance | `references/quality-assurance/assets-and-rights.md` |

Use `references/README.md` for the full index. Consult adapters only after choosing a target; reference documents are not implemented integrations.

## Operational loop

1. Frame the brief and delivery contract: audience, intent, format, FPS/timebase, resolution, audio, alpha, platform, assets/rights, accessibility and compute limits.
2. Define beats, hierarchy, motion grammar and an appropriate level of effort. Use storyboard/animatic when narrative, timing or expensive assets make it valuable.
3. Choose a renderer and optional tool based on the actual needs. Check capabilities locally with `python3 scripts/mg.py capabilities`.
4. Produce editable source, timeline, assets and audio; make timing deterministic wherever frames can be evaluated out of order.
5. Run the three QA gates proportionate to the work. Separate measurements, heuristics, visual inspection and artistic judgment; attach timestamps, frames, severity and likely cause.
6. Deliver source, master/variants, manifests, tool versions, validation reports and limitations. Do not claim a visual or audio inspection that was not performed.

## Local tools

The base CLI uses Python 3.10+ standard library. FFmpeg/FFprobe enable actual media inspection/rendering; Pillow enables labeled image sheets and card assets; OpenCV/NumPy enable optional optical flow and background inpainting; rembg/ONNX model weights enable optional cutout/rotoscoping. Models are never installed automatically; `--allow-model-download` explicitly permits model retrieval for a segmentation command.

```sh
python3 scripts/mg.py capabilities
python3 scripts/mg.py catalog search --category transition --query "paper"
python3 scripts/mg.py catalog validate
python3 scripts/mg.py timing easing sample BACK_OVERSHOOT_POP --format svg --out /tmp/ease.svg
python3 scripts/mg.py timing timeline validate examples/timeline.motion.json
python3 scripts/mg.py media analyze input.mp4 --out /tmp/audit.json
python3 scripts/mg.py media analyze input.mp4 --optical-flow --flow-sample-fps 6 --out /tmp/flow.json
python3 scripts/mg.py media contact-sheet input.mp4 /tmp/contact.png --interval 1
python3 scripts/mg.py audio synthesize examples/foley-cues.json /tmp/cues.wav
python3 scripts/mg.py imaging texture parchment /tmp/parchment.png --seed 17
```

See [`README.md`](README.md), [`scripts/README.md`](scripts/README.md), [`adapters/README.md`](adapters/README.md), [`NOTICE.md`](NOTICE.md) and [`SOURCES.md`](SOURCES.md).
