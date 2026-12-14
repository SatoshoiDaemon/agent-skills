# Workflow: create

## Carregue

`SKILL.md`; o perfil mais próximo em `../profiles/`; `references/fundamentals/animation-principles.md`; `references/art-direction/visual-storytelling.md`; e módulos de composição, tipografia, câmera, som ou render apenas conforme a peça.

## Processo

1. Enquadre conteúdo, público, intenção, proporção, plataforma, tempo, FPS, som, assets, licença, acessibilidade e formato de entrega. Declare desconhecidos que mudam a decisão.
2. Defina a gramática e uma escala proporcional: nota de beats para interação curta; storyboard + animatic para sequência narrativa; plano de shots, assets e mix para produção complexa.
3. Especifique timing em frames/rational timebase, duração de leitura, curvas, entradas/saídas, câmera, áudio e estados reduzidos/interrompidos. Escolha stack depois da necessidade.
4. Gere/prepare assets por `generate-assets.md`; estabeleça fontes e proveniência. Faça modelo/protótipo para a pergunta de maior risco.
5. Construa peça concreta no renderer selecionado. Para render offline, avalie estado por frame; para tempo real, preserve update/input/reversão e budget.
6. Execute os gates proporcionais; veja frames reais/preview sequencial e ouça áudio quando disponível. Corrija problemas comprovados antes de polir detalhe.
7. Entregue fonte editável, versão final, parâmetros, versão de ferramentas, assets/rights, alvos alternativos e limites de verificação.

## Ferramentas

Comece em `python3 scripts/mg.py capabilities`. Use `catalog search`, `timing easing sample`, `imaging texture`, `audio synthesize` ou `media` só se ajudarem. CLI não substitui composição real nem inspeção artística.
