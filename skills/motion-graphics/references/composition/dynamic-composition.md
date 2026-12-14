# Composição dinâmica, camadas e profundidade

## Hierarquia temporal

Hierarquia depende de escala, contraste, posição, isolamento, orientação, tempo e movimento relativo. Um elemento que chega depois pode ganhar prioridade; o primeiro movimento pode criar atenção antes do texto aparecer. Defina uma prioridade primária, uma secundária e áreas de repouso. Avalie em silhueta, luminância, cor e escala efetiva de tela.

Áreas seguras variam por plataforma, recorte, legendas e dispositivo. Leia especificações atuais de destino e renderize overlays na proporção final. Para cortes alternativos, verifique que rostos, textos, HUD, CTA e informação essencial não dependem de pixels removidos.

## Vetores, ancoragem e continuidade espacial

Documente coordenadas em canvas, normalizadas, mundo, câmera ou pixels. Transformações concatenadas precisam de ordem e pivô conhecidos. Use pontos de ancoragem visuais para conectar planos e objetos. Uma posição consistente pode manter continuidade; mudar deliberadamente escala e perspectiva pode separar conceitos.

No whip, match cut ou transferência de objeto, registre direção, centro, velocidade de chegada e distância. Faça inspeção da borda de corte em múltiplos frames. Blur pode esconder o corte, mas não substitui continuidade quando o entendimento da ação depende dela.

## Planos e oclusão

Ordene BG, midground, herói, texto e foreground/occluder. Um sujeito em 2.5D precisa matte fechado, borda sem halo, sombra e parallax coerente. Texto atrás do sujeito é legível apenas se contraste e oclusão estiverem planejados. Para um objeto passar “dentro” de uma janela, separe fundo da cavidade, objeto, parede de trás, borda e máscara frontal.

## Parallax e câmera

Múltiplas camadas podem usar aceleração proporcional a profundidade relativa, mas razão fixa de velocidade não é uma lei. Oclusores próximos movem mais e podem ficar desfocados, desde que a lente e o movimento sustentem essa inferência. Dimensione overscan para a maior combinação de rotação, zoom e pan; teste cantos, não só centro.

## Composição responsiva e tipográfica

Componha à resolução real e em miniatura. Texto cinético precisa de contraste, tamanho, safe area, duração de leitura, quebra de linha e tracking que sobrevivam a conversão. Escolha se letras movem juntas, por palavra, sílaba ou glifo por significado e legibilidade, não para preencher cada sílaba automaticamente. Evite dependência de cor como único sinal.

## Luz e cor dentro do espaço

Direção de luz em recortes, sombras, reflexos e props deve apontar para uma fonte coerente. Em materiais híbridos, diferenças podem ser intencionais, mas identifique a linguagem. Profundidade atmosférica reduz contraste à distância; use-a com parcimônia para não achatar informação. Grading após composição pode unir camadas, mas também mascarar problemas de contraste e alpha.
