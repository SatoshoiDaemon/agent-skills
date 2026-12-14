# Método de avaliação visual e técnica

Avalie por dimensão e contexto. Não reduza qualidade estética a um score agregado. Se for útil priorizar achados, identifique impacto e evidência, sem fingir precisão matemática.

## Preparação

Registre briefing, intenção, meio, direção de arte, público, resolução/escala, frame rate, sistema/dispositivo, versão do renderer, output e configuração de movimento reduzido. Capture parâmetros e seed. Use build e arquivo de entrega reais sempre que possível.

## Dimensões

| Dimensão | Pergunta | Evidência observável |
| --- | --- | --- |
| Timing | A duração e pausa dão tempo certo ao objetivo? | timeline, quadro, replay em velocidade alvo |
| Ritmo | A sucessão de eventos sustenta leitura/energia? | sequência completa, markers e áudio |
| Continuidade | Espaço, identidade, direção ou ruptura são entendidos? | entrada/meio/saída e contexto de origem/destino |
| Clareza e hierarquia | O evento principal vence os secundários? | atenção direcionada, legibilidade em motion/pausa |
| Expressividade | Peso, humor, tensão ou caráter aparecem intencionalmente? | crítica qualitativa contra o briefing |
| Consistência | Variações parecem pertencer à família sem uniformidade indevida? | comparação de várias instâncias e tokens |
| Identidade visual | A gramática de movimento corresponde ao sistema da marca? | assinatura, tipografia, trajetória, contraste e som |
| Legibilidade | Mensagens e controls continuam compreensíveis? | escala/contraste, pausa, foco e estado intermediário |
| Performance | O custo cabe no dispositivo/renderer? | profiling de frame-time, CPU/GPU, memória e carga |
| Acessibilidade | Informação, controle e alternativa continuam disponíveis? | reduced motion, pause, keyboard, assistive tech e revisão de flashes |
| Render técnico | Arquivo, cor, borda, loop, áudio e compressão correspondem? | inspeção do encode final, metadados e comparação de frames |

## Classes de evidência

- **Determinístico:** ordenação de keyframes, ids, valores, contagem e continuidade de valores serializados.
- **Medido:** dimensões, tamanho, metadados de fps, frame time, bytes e pixel-difference no arquivo/hardware observados. Identifique amostragem e instrumento.
- **Heurístico:** flags de layout, saltos amostrados, densidade, loops suspeitos ou ausência de variant baseado em metadados.
- **Simulado/estimado:** curve/spring calculado, bytes derivados de bitrate ou custo estimado. Declare equações e hipóteses.
- **Julgamento humano:** clareza, ritmo, qualidade estética, expressividade, adequação cultural e coerência. Registre observação específica, timestamp, contexto e alternativas; não chame isso de medição objetiva.

## Evidência visual

1. Assista ao movimento inteiro, sem pausar, na escala de destino.
2. Gere uma prancha em intervalos definidos, incluindo início, meio, fim e marcadores; uma contact sheet não prova cadência.
3. Compare frames antes/depois, sequência de entrada/meio/saída e saída final comprimida.
4. Faça uma leitura com áudio e outra sem áudio se o trabalho inclui som.
5. Teste estado reduzido, pausa/interrupção, resolução/viewport alternativos e dispositivos representativos.
6. Relacione cada achado ao parâmetro, contexto e evidência; refine e repita as inspeções afetadas.

## Limites

Uma medição de render isolada não representa toda a frota. Uma estimativa de frames iguais pode ser afetada por codec, cor, scaling e thresholds. Uma ferramenta de flash não é certificado de segurança. Uma matriz de tokens não substitui review visual. Um frame estático não revela ritmo. Uma nota estética única apaga finalidade e contexto.
