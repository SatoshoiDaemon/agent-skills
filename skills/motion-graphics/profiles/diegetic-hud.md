# HUD e interfaces diegéticas

Perfil para informação de interface apresentada como parte do mundo ou da perspectiva do personagem. A diegese pode reforçar imersão, mas clareza, conforto e acesso à informação continuam requisitos de interface.

## Gramática visual

Escolha se a interface pertence ao mundo (objeto, visor, projeção), à câmera/personagem ou a uma sobreposição híbrida. Materiais, perspectiva, iluminação e desgaste sustentam a plausibilidade, enquanto forma, contraste, iconografia e hierarquia identificam a função. Separe ficção de dados de jogo reais.

## Características temporais

Entradas podem surgir por ação física, ativação de dispositivo ou mudança de estado. Mudança de distância, foco, transparência e alinhamento devem manter a informação localizável. Estados críticos não devem desaparecer por fade ou pulsação quando o jogador precisa agir.

## Técnicas recomendadas

Composição world-space e camera-space em conjunto; elementos ancorados ao objeto; parallax e oclusão com limites; animação de material, scan ou projeção conforme a ficção; path/occlusion-aware placement; proxies de acessibilidade; configuração de escala, contraste e posicionamento.

## Composição

Defina zonas de leitura que respeitam FOV, profundidade, oclusão e visão periférica. Teste em movimento e em distância real de jogo. Mantenha tamanho angular ou escala equivalente dentro da faixa de câmera prevista. Elementos diegéticos podem coexistir com controles HUD redundantes quando a ação ou acessibilidade exigirem.

## Usos adequados

Interfaces de capacete, veículos, scanner, visor, dispositivos e jogos que usam perspectiva de personagem; sinais contextuais no mundo; tutoriais que relacionam interface a objetos físicos.

## Antipadrões

- Sacrificar legibilidade ou localização para manter a ficção.
- Oclusão e distorção que escondem status crítico.
- Informação importante em ângulo, profundidade ou contraste não acessível.
- Scans ou alertas pulsantes constantes sem evento significativo.
- Tratar diegese como justificativa para ausência de controles de interface.

## Pontos de referência

- [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/) para opções e necessidades de acesso em jogos.
- [Unreal Engine — UMG UI Designer](https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-ui-designer-in-unreal-engine) como referência de construção de interface, não recomendação de framework.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) como referência de contraste, foco e conteúdo para partes apresentadas em contextos web/menus.

## Critérios de QA do perfil

Teste de pé, em movimento e em visão periférica; valide contraste e leitura com fundos claros, escuros e animados; confira obstrução por geometria e objetos; verifique consistência entre estado diegético e estado do jogo; ofereça modo HUD fixo ou redundante e inspecione conforto durante sessão longa.

## Considerações de acessibilidade

Permita ajustar posição, escala, opacidade e contraste; mantenha informação crítica em alternativa HUD/caption; não exija foco ocular prolongado ou acomodação repetida. Controle flashes e ruído visual, inclua opções de motion reduction e considere náusea em VR, FOV e distância interpupilar conforme plataforma.
