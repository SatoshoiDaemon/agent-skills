# Biblioteca local de referências

O catálogo em `index.json` cobre microinterações, transições, easing, marca, tipografia cinética, motion graphics, jogos, colagem editorial, partículas, procedimentos, dados e sistemas. Cada registro carrega categoria, descrição, técnicas, propriedades/traços visuais, contexto, fonte, estado de licença, formato e preview opcional.

Pesquise localmente:

```sh
python3 scripts/search_library.py --category game --technique particles
python3 scripts/search_library.py --property opacity --visual restrained --format json
python3 scripts/search_library.py --query "shared element navigation"
```

`preview` pode apontar para demonstrações geradas pela skill ou ficar `null` quando a fonte externa não pode ser redistribuída. Fontes externas são índices e notas analíticas; o link não autoriza cópia. `reference-only` indica que se manteve apenas citação/metadados, não mídia. Verifique separadamente licença de código, música, fonte, footage, imagem, plugin, modelo e export antes de produção. Não estão incluídos vídeos, logos de marcas ou assets de terceiros nesta biblioteca.

Para adicionar referência, valide id único, URL estável, contexto/uso permitido, data e licença individual. Prefira uma demo procedural original a baixar um vídeo de terceiro. `SOURCES.md` registra o escopo de consulta e limitações.
