# Dashboards e visualização operacional

Comece pelo título em forma de pergunta (“o checkout está saudável?”) e usuário do painel. Mostre a conclusão de maior valor primeiro, depois tendências/segmentos que apoiam investigação. Cada gráfico precisa de definição, unidade, janela, população, fonte, refresh e indicação de dados ausentes.

- Use visão geral para alcance, experiência, erro e saturação; drill-down para operação, dependência, região ou classe com cardinalidade controlada.
- Mostre distribuição e volume junto a percentis; alinhe buckets, unidades e janelas. Use anotação de deploy/incidente com fonte, não infira causalidade.
- Escolha séries temporais para evolução, histogramas/heatmaps para distribuição, taxas/proporções para volume relativo e indicadores de saturação para recurso limitado; inclua unidade e significado de dados ausentes.
- Distinga sem amostras, valor zero, atraso de ingestão e falha de coleta. Evite eixos duplos/escalas cortadas que exageram mudança.
- Painel de investigação pode ser rico e temporário; painel operacional precisa de público, frequência e ação claros.
- Faça deduplicação de painéis: reutilize painel/plataforma existente se responder à pergunta.

Não existe número ideal de gráficos. Remova visualização sem decisão, sem leitor ou que duplique informação. Um dashboard pode apoiar exploração, mas não deve ser a única notificação de incidente crítico.
