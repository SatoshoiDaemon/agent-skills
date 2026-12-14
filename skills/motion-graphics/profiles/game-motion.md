# Game motion

Perfil para movimento em jogos, englobando personagens, câmera, feedback, combate, mundo, menus e efeitos em tempo real. A expressão visual deve manter causalidade jogável, legibilidade e orçamento de desempenho da plataforma.

## Gramática visual

Cada ação deve comunicar intenção, fase, ponto de contato, resultado e estado de recuperação. Silhueta, antecipação, trajetória, hit reaction e efeito visual precisam concordar com a mecânica. Defina o que é simulado, físico, procedural ou dirigido por animação.

## Características temporais

Sincronize wind-up, active frames, hitstop, recuperação e cancel windows com regras do jogo. Variação por contexto pode dar peso, mas não comprometer o timing competitivo. Loops precisam de transições limpas; blends e retargeting não devem alterar o significado da ação. Use hitstop e screen shake com parcimônia e controle do jogador.

## Técnicas recomendadas

Animação esquelética e blend trees; root motion ou movimento dirigido por código; partículas/VFX; animação procedural; câmera reativa; hitstop; curvas por gameplay state; layering de locomotion e reação; culling e LOD; testes com controle real, não apenas preview isolado.

## Composição

Preserve a leitura de alvo, ameaça, trajetória e resultado. A composição acompanha a câmera de jogo, HUD e limites de tela. Em multiplayer, evite efeitos que encubram participantes; diferencie eventos relevantes por forma, direção, timing e som, não apenas cor.

## Usos adequados

Jogabilidade, combate, recompensas, exploração, transições de nível, estados de personagem, menus e sistemas de feedback. Adequado quando o movimento participa diretamente de agência, legibilidade ou prazer de jogo.

## Antipadrões

- VFX, shake ou hitstop que escondem hitbox, alvo, telegraph ou perigo.
- Animações que invalidam regras de cancelamento ou sincronização de rede.
- Ciclos que quebram em blend, retarget ou mudança abrupta de estado.
- Efeitos densos que saturam GPU ou memória em situações de pico.
- Forçar câmera, flash ou shake sem opção de ajuste em jogos sensíveis a movimento.

## Pontos de referência

- [Unreal Engine — Niagara](https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-effects-for-unreal-engine) para conceitos de VFX em tempo real.
- [Unity Manual — Visual Effect Graph](https://docs.unity3d.com/Manual/VFXGraph.html) para sistemas de partículas GPU.
- [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/) como repertório prático; valide requisitos específicos da plataforma e do público.

## Critérios de QA do perfil

Teste a ação em gameplay, com câmera/HUD e variação de framerate; valide sincronização entre animação, hitbox, áudio, VFX e eventos de rede; inspecione silhueta e telegraph em fundos de combate; teste extremos de escala, FOV, resolução e câmera; perfilhe picos de partículas, draw calls, memória e custo de simulação.

## Considerações de acessibilidade

Ofereça controles para screen shake, flashes, motion blur, câmera e intensidade de VFX; inclua opção de movimento reduzido quando viável; não transmita perigo ou sucesso só por cor; mantenha legenda e indicação de áudio importante; permita pausar efeitos prolongados quando não interferir na mecânica.
