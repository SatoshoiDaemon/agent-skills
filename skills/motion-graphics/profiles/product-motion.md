# Product motion

Perfil de movimento que demonstra benefício, operação ou estrutura de um produto. A animação deve tornar uma capacidade mais fácil de entender ou avaliar e não deve sugerir desempenho, precisão ou resultado que o produto não oferece.

## Gramática visual

Construa em torno de uma tarefa ou benefício específico. Elementos de interface, produto físico, dados e cenário devem manter escala e comportamento plausíveis. Faça cada movimento responder a uma pergunta: o que mudou, por quê, qual resultado e com que limites.

## Características temporais

Use ritmo da demonstração, não da música apenas. Faça transições rápidas o bastante para manter atenção e lentas o bastante para mostrar causa e efeito. Inclua holds em estados finais e tempo suficiente para comparação antes/depois. Em conteúdo de UI, preserve delays reais ou marque claramente uma aceleração editorial.

## Técnicas recomendadas

Captura de tela ou protótipo fiel; foco e callouts; tracking e zooms de atenção moderados; comparação dividida; estados antes/depois; macro do produto com luz e câmera consistentes; motion tokens; gravação de fluxo real quando precisão importa; legendas e títulos concisos.

## Composição

Faça interface e callouts ocuparem área suficiente para leitura; evite fundos que reduzam contraste. Se houver cursor ou gesto, ele deve mostrar a ação causadora, não ocultá-la. Mantenha o produto principal em primeiro plano e legenda/benefício em área estável.

## Usos adequados

Lançamentos, demos, tutoriais, onboarding, apresentações de funcionalidades, comparações e estudos de produto. Use captura real quando fidelidade à operação for requisito.

## Antipadrões

- Simular feature, latência ou resultado que o produto não tem.
- Ocultar passos necessários, erros, estados vazios ou limitações relevantes.
- Acelerar gravação sem indicar a edição quando o tempo operacional importa.
- Callouts ou zoom que escondem o estado real da tela.

## Pontos de referência

- Apple Human Interface Guidelines — [Motion](https://developer.apple.com/design/human-interface-guidelines/motion) para comportamento de interface em plataformas Apple.
- [Material Design — Motion](https://m3.material.io/styles/motion/overview) para comportamento e significado em interfaces.
- [Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/) para movimento, foco e leitura em conteúdo interativo publicado na web.

## Critérios de QA do perfil

Verifique cada ação demonstrada contra versão real do produto; valide que estado anterior e final correspondem à implementação; confira legibilidade no aparelho alvo; confirme ritmo de leitura, cursor e callout; procure claims visuais não comprovados; teste áudio desligado, legendas e crops; reavalie capturas após mudanças de versão.

## Considerações de acessibilidade

Legende fala, mantenha contraste e não use só cor para apontar controles. Limite zooms, flashes e deslocamentos; deixe a pessoa pausar a demonstração quando possível. Inclua descrição textual do fluxo e uma versão reduzida ou estática quando necessário.
