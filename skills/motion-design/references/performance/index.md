# Performance de movimento

## Contexto antes de orçamento

Especifique dispositivo, resolução, taxa de atualização, concorrência, térmica/bateria, complexidade da cena, modo de render, entrega e nível de qualidade. Não há um único limite de duração, frame rate, partículas ou tamanho de arquivo para todos os trabalhos. Uma interface precisa responder ao input e manter frame pacing; um render offline pode preferir qualidade e throughput; cutscenes e animações editoriais têm prioridades próprias.

## Pipeline web

Alterar layout pode acionar style/layout, paint e composição; paint pode ser caro em áreas extensas. Transform e opacity frequentemente dão ao navegador mais oportunidade de composição, mas a promoção em GPU não é automática nem sem custo. Camadas demais consomem memória e podem causar overdraw. Verifique a timeline do browser, long tasks, recálculos de layout, paint, raster e composite no cenário real. Evite supor que `will-change` é uma otimização gratuita.

## Jogos e composição

Meça CPU/GPU, picos, frame time, apresentação/drop, memória, draw calls, batches, transparência e fill rate. Efeitos com blur, sombra, partículas e grandes quads transparentes podem se tornar fill-rate bound. Reduzir resolução ou simulação pode degradar direção de arte; use LOD e budgets visuais negociados.

## Mídia e render offline

Resolução, fps, bit depth, alpha, codec, bitrate, compressão, duração e quantidade de camadas afetam tamanho/custo. Use proxies quando apropriado e compare visualmente depois da compressão. Medição de bytes/tempo em um encoder é real para aquele ambiente/arquivo; estimativa de tamanho baseada em bitrate não garante output.

## Diagnóstico

1. Capture cenário comparável com ferramenta de medição e registre ambiente/build.
2. Localize gargalo no frame pipeline; frame perdido é consequência, não causa.
3. Reduza/varie uma categoria por vez: layout, shader/filtro, camada, partículas, resolução, asset ou bitrate.
4. Compare p50 e cauda de frame time, picos, memória e qualidade visual em conjunto.
5. Revalide em dispositivos de destino e com movimento reduzido ativado.

Leia também a skill `software-performance` se ela estiver no repositório e fizer sentido; esta skill é executável de forma independente e não importa código dela.
