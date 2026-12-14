# Alertas

Um alerta de plantão deve corresponder a impacto ou risco que requer ação humana/automação definida. Para cada regra registre finalidade, fonte e condição verificável, janela, severidade, destinatário, ação/runbook, tolerância a dados ausentes, agrupamento/deduplicação e validação. Notificação informativa pode ter menor urgência; não transforme cada erro em incidente.

## Condições e ruído

- Threshold simples serve para condição estável, com unidade e janela definidas.
- Rate/ratio considera volume/denominador; trate tráfego zero, resets e intervalos curtos.
- Burn rate mede consumo de error budget relativo ao objetivo, não substitui análise de impacto nem explica causa.
- Hysteresis usa condição distinta para resolver e reduz flapping; cooldown/suppression devem evitar esconder incidente novo.
- Dados ausentes precisam de semântica explícita: sem tráfego, exporter parado ou serviço não medido são estados diferentes.
- Agrupe duplicatas por incidente/serviço/causa provável e escolha dono/escalonamento que possa responder.
- Defina severidade e escalonamento; use suppression temporária para alertas secundários causados por incidente conhecido, com expiração clara. Notificação é sinal; incidente é processo de resposta com dono e timeline.

Antes de ativar, reproduza em histórico ou fixture. Meça quantas notificações, falsos positivos, tempo para detectar e ações associadas. Se ninguém sabe o que fazer, é um indicador para painel ou investigação, não alerta de pager. Ajuste regras após cada falso positivo/negativo e documente incerteza.

O `obs-kit alerts` simula séries por amostra, threshold, taxa de contador com timestamps, burn rate, janela, resolução hysteretic, dados ausentes e comparação de configurações. É um avaliador pedagógico, não um substituto de linguagem de regras do backend.
