# Acessibilidade e movimento

Preserve informação, controle e navegação em cada variante. Movimento reduzido não significa apagar feedback essencial: ofereça estado imediato, transição espacial menor, dissolve, ênfase de contorno ou outra representação. Pergunte ao usuário ou respeite preferências do sistema quando disponíveis. Em conteúdo de longa duração, forneça controle de pausa/ocultação conforme contexto. Evite flashes repetitivos e movimento de câmera que provoque desconforto. Os requisitos dependem do contexto e dos critérios normativos aplicáveis.

## WCAG 2.2

- **2.2.2 Pause, Stop, Hide (A):** conteúdo móvel, piscante ou em rolagem que começa automaticamente, dura mais de cinco segundos e é apresentado junto a outro conteúdo precisa de mecanismo para pausar, parar ou ocultar, salvo se o movimento for parte essencial de uma atividade. O critério também aborda conteúdo que se atualiza automaticamente. Veja a [compreensão oficial do critério](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html).
- **2.3.1 Three Flashes or Below Threshold (A):** evita mais de três flashes gerais/vermelhos em um segundo, exceto abaixo dos limiares definidos. A medição automatizada de frames não equivale a avaliação de conformidade em todos os tamanhos, campos visuais, dispositivos e condições; veja a [definição e limites normativos](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html).
- **2.3.3 Animation from Interactions (AAA):** movimento acionado por interação pode ser desabilitado, exceto quando essencial à funcionalidade ou informação. `prefers-reduced-motion` é uma técnica útil, não uma implementação completa nem a única técnica suficiente; veja [animação a partir de interação](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) e [técnica WAI C39](https://www.w3.org/WAI/WCAG22/Techniques/css/C39).

Os critérios normativos e nível de conformidade exigido variam conforme o produto e a jurisdição. Use a WCAG atual aplicável e avaliação assistiva/humana; esta skill não certifica conformidade. Para conteúdo audiovisual, considere também legendas, transcrição e descrição conforme necessidade do conteúdo e requisitos relevantes.

## Movimento reduzido

Web: consulte `prefers-reduced-motion: reduce` e teste tanto ativado quanto desativado; regras do produto também podem permitir desligar movimento independentemente da preferência do sistema. A preferência não é sinônimo de “sem animação em todo contexto”. Preserve mudanças de estado e orientação. Em apps/engines, use mecanismo equivalente de plataforma e disponibilize controle dentro do produto quando necessário.

```css
.panel { transition: transform 240ms cubic-bezier(.2,.7,.2,1), opacity 180ms ease-out; }

@media (prefers-reduced-motion: reduce) {
  .panel { transition: opacity 120ms linear; }
  .decorative-loop { animation: none; }
}
```

Esse exemplo troca deslocamento e loop decorativo por uma mudança de opacidade/estado; avalie se o dissolve é adequado para seu produto. Não coloque regra global que deixe conteúdo em estado oculto ou elimine um indicador necessário.

## Flash e movimento vestibular

Mudanças rápidas de luminância/cor, flashes vermelhos, zoom, parallax de fundo, rotação de câmera e movimento em grandes áreas merecem avaliação dedicada. Para mídia audiovisual, use analyzer apropriado e reveja contexto, tamanho aparente e edição final. Um script pode detectar cadência ou mudanças entre frames, mas não garante segurança médica. Evite depender de uma opção do usuário como substituto para evitar flashes de risco.

## Conteúdo automático e controle

Loops decorativos ou autoplay podem distrair conteúdo adjacente; ofereça pausa, controle de reprodução, ou alternativa estática quando apropriado. Controle deve ser encontrável por teclado, ter nome acessível e não roubar foco inesperadamente. Não bloqueie navegação enquanto uma animação termina. Confirme foco, ordem do DOM, announcement de status, target operável e estado final com tecnologias assistivas.

## Auditoria local

`motionkit accessibility-audit` pode marcar loops sem variante, grandes deslocamentos declarados e ausência de alternativa em uma cena estruturada. É **heurístico** e baseado apenas nos metadados disponíveis. Não detecta de forma confiável fotossensibilidade, causa de enjoo, foco incorreto, semântica DOM, pausa manual ou conformidade WCAG. Inspecione manualmente, teste em plataforma e registre limitações.
