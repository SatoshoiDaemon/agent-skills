# NOTICE — origem, adaptação e licenças

## Projeto de referência

- **Repositório:** [99phx/documentary-collage-motion](https://github.com/99phx/documentary-collage-motion)
- **Autor upstream:** Paul Dantas
- **Commit consultado:** `c2c32f4f26680fad736008cfea066403c24473c7`
- **Licença upstream confirmada:** MIT; copyright © 2026 Paul Dantas. O texto foi preservado em `LICENSE`.
- **Conteúdo de origem:** `README.md`, `rules/AGENTS.md`, `agents/collage-qa-reviewer.md`, skill `SKILL.md`, nove referências (`01`–`09`) e scripts `archive_fetcher.py`, `audit_motion.py`, `roto_studio.py`, `style_grade.py`, `synth_foley.py`, `tactile_studio.py`, `setup_env.sh`.

## Conhecimento preservado e mudanças

O projeto upstream é uma competência de colagem documental vertical para Antigravity/HyperFrames/GSAP. Esta skill não é uma conversão direta do plugin nem representa Paul Dantas como autor desta coleção.

Foram preservados/generalizados: seis IDs de curvas mestras; as dezoito famílias de transição e quatro recipes físicas hero complementares; sete entradas físicas; catorze módulos visuais/tipográficos; método Creative Remix Engine e seus seis eixos; matriz de metáforas; Speed-Blur Seam Law; Looks A/B e variações C–F; processo de inspeção em três gates; ideias úteis e armadilhas de produção. IDs/nomes e algumas relações de receitas são derivados do upstream e continuam atribuídos. Restrições como 10/12 fps, grain/scanlines/drift contínuo, alta cadência de cortes e proibições de layout ficam no perfil documental e suas referências, não se tornam regras universais.

Scripts locais foram reimplementados/adaptados como módulos menores: `archive_fetcher.py`, `media_tool.py`/`audit_motion.py`, `imaging_tool.py`/`roto_studio.py`/`tactile_studio.py`, `style_grade.py`, `audio_tool.py`/`synth_foley.py`, `timing.py`, `catalog.py` e `setup_env.sh`. Nenhum arquivo de script upstream foi copiado byte a byte; mantiveram-se nomes de compatibilidade em wrappers e conhecimento de uso. Não foram incorporados vídeos, fotogramas, logos, fontes, modelos, código HyperFrames/GSAP ou assets do upstream.

O material de origem cita medições sobre 2.951 frames e renders “PASS”, mas os vídeos de referência, medições brutas, testes/fixtures e relatórios de auditoria não estão versionados no commit consultado. Portanto, esses valores não são alegados como validados por esta skill. A inspeção independente encontrou inconsistências entre FPS de captura/render/posterização, requisitos Python/Blender, quantidade de beats e claims de qualidade; os pontos relevantes foram registrados em `references/rendering/production-gotchas.md` como afirmações condicionais.

## Termos e materiais de terceiros

- Conteúdo adaptado do upstream permanece sob MIT e mantém os avisos acima.
- Conteúdo novo e ferramentas locais desta pasta são oferecidos sob MIT conforme `LICENSE`; isso não transfere direitos sobre material de terceiros.
- FFmpeg/FFprobe, Python, Pillow, OpenCV, NumPy, rembg/ONNX Runtime, modelos de segmentação, Blender, browser, fonts, música, vídeo e assets possuem licenças/termos próprios. São opcionais e não estão redistribuídos aqui.
- Conteúdo em Internet Archive não é automaticamente domínio público. A ferramenta local retorna metadata mas requer conferência do item e do arquivo individual.
- Texturas procedurais criadas localmente não usam corpus externo. Superfícies com manchetes/texto decorativo incluem aviso de que não são documentos históricos.
- Sem modelos, fontes, datasets ou mídia externa incluídos; não há licença desses materiais para esta coleção.

Confira [SOURCES.md](SOURCES.md) e `references/quality-assurance/assets-and-rights.md` antes de reutilizar ou publicar assets.
