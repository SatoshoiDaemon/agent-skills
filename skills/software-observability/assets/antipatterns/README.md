# Antipadrões de observabilidade

Cada antipadrão abaixo exige evidência de impacto. Corrigir significa remover a causa da confusão/custo; não instalar outro produto por reflexo.

## Stack desproporcional

- **Contexto/sinal:** muitos serviços e dashboards para uma aplicação simples; consumo/operação supera aplicação.
- **Custo/risco:** RAM, patches, backups, segurança, alertas e novos modos de falha.
- **Alternativa:** recursos de hospedagem/runtime e instrumentação pontual.
- **Contraindicação:** requisitos concretos de retenção/consulta/correlação podem justificar componentes. **Validar:** estimar custo total e responder pergunta proposta antes/depois.

## Logging indiscriminado

- **Contexto/sinal:** cada etapa/payload vira log, volume alto e sinal útil é difícil de encontrar.
- **Custo/risco:** I/O, CPU, armazenamento, vazamento, log injection.
- **Alternativa:** eventos semânticos, agregação, limite e nível por ambiente.
- **Contraindicação:** trilha de auditoria obrigatória exige registro de ação. **Validar:** medir volume e remover evento sem pergunta.

## Alert fatigue e alertas sem ação

- **Contexto/sinal:** muitas notificações sem ação/pager ignorado.
- **Custo/risco:** resposta atrasada e falso senso de cobertura.
- **Alternativa:** alertar sintoma/impacto, agrupar, deduplicar, hysteresis e runbook.
- **Contraindicação:** alertas informativos fora de plantão podem servir outro público. **Validar:** taxa de ação, falsos positivos, tempo para reconhecer.

## Proliferação de dashboards

- **Contexto/sinal:** painéis duplicados/desatualizados sem dono.
- **Custo/risco:** manutenção e leitura contraditória.
- **Alternativa:** um painel por pergunta e drill-down reutilizável.
- **Contraindicação:** equipes diferentes podem precisar de visões distintas. **Validar:** owner, pergunta e última decisão de cada painel.

## Cardinalidade sem limite

- **Contexto/sinal:** user/request/session ID, URL completa ou texto livre em labels.
- **Custo/risco:** multiplicação de séries, memória/índice e custo.
- **Alternativa:** enumeração limitada em métrica; IDs em log/trace controlado.
- **Contraindicação:** análise de evento pode demandar detalhe, mas não implica métrica. **Validar:** distinct observado, upper bound e crescimento real.

## Segredo/PII em telemetria

- **Contexto/sinal:** token, body, e-mail ou dado financeiro serializado.
- **Custo/risco:** vazamento, acesso excessivo, retenção indevida e obrigação legal.
- **Alternativa:** minimização/redação em origem, ID pseudônimo, política e controle.
- **Contraindicação:** audit trail regulado tem campos definidos, não payload indiscriminado. **Validar:** fixtures com secret canário, revisão de destinos e acesso.

## Tracing sem pergunta operacional

- **Contexto/sinal:** spans em cada função sem consulta ou investigação que os use.
- **Custo/risco:** overhead, sampling e collector sem valor.
- **Alternativa:** correlation ID e logs estruturados se suficientes.
- **Contraindicação:** distribuição de dependências exige localização de espera. **Validar:** identificar incidente/pergunta resolvida e custo/span.

## Exporter como dependência crítica

- **Contexto/sinal:** request espera por backend de telemetria ou erro de exporter quebra fluxo.
- **Custo/risco:** falha correlacionada entre serviço monitorado e mecanismo de monitoração.
- **Alternativa:** timeout, async bounded, drop reportado, fallback quando seguro.
- **Contraindicação:** persistência/auditoria síncrona pode ser requisito explícito e exige arquitetura própria. **Validar:** outage e timeout injetados.

## Fila de telemetria ilimitada

- **Contexto/sinal:** exporter lento produz crescimento de memória.
- **Custo/risco:** OOM e perda da aplicação que seria monitorada.
- **Alternativa:** limite, backpressure ou descarte medido.
- **Contraindicação:** fila persistente planejada pode ser necessária; ainda deve ter limite/quota. **Validar:** simular outage maior que o buffer.

## Health check que reinicia em cascata

- **Contexto/sinal:** liveness verifica dependência compartilhada; todas as réplicas reiniciam quando dependência cai.
- **Custo/risco:** remove capacidade no pior momento.
- **Alternativa:** liveness local; readiness/dependency health e degradação separadas.
- **Contraindicação:** processo travado pode precisar de reinício. **Validar:** simular dependência indisponível e acompanhar tráfego/restarts.

## Só CPU e memória

- **Contexto/sinal:** infraestrutura parece normal enquanto usuário/jobs falham.
- **Custo/risco:** não detecta correctness, fila, integração, freshness ou resultado final.
- **Alternativa:** outcome de processo crítico, errors/duração e sinais de fila/dependência.
- **Contraindicação:** uma tarefa interna puramente computacional pode depender de recursos. **Validar:** injetar falha de negócio mantendo recursos constantes.

## Métrica sem unidade e sem denominador

- **Contexto/sinal:** métrica chamada `duration` ou `success` sem unidade/população.
- **Custo/risco:** alerta e comparação incorretos.
- **Alternativa:** nome/metadata com unidade, definição de evento, janela e base.
- **Contraindicação:** formato define metadata fora do nome, mas consumidor precisa conhecê-la. **Validar:** duas equipes calculam mesmo valor.

## Média de percentis

- **Contexto/sinal:** agregam p95 de instâncias por média.
- **Custo/risco:** estatística não representa o p95 combinado.
- **Alternativa:** histograma/buckets compatíveis, ou dados brutos adequados.
- **Contraindicação:** quantile summary foi pré-agregado sem buckets, pode não haver agregação exata; declare limite. **Validar:** compare com dados mesclados em fixture.

## Retenção ilimitada

- **Contexto/sinal:** logs/traces acumulam indefinidamente sem obrigação ou pergunta.
- **Custo/risco:** storage, risco de exposição e custo de recuperação.
- **Alternativa:** retenção por classe e descarte automatizado.
- **Contraindicação:** obrigação de auditoria/legal hold deve ser preservada separadamente. **Validar:** simular política, backup e exclusão.

## Duplicar capacidade da hospedagem

- **Contexto/sinal:** outro dashboard/aggregator quando provedor já mostra métricas/logs adequados.
- **Custo/risco:** custo, divergência e credencial.
- **Alternativa:** usar fonte atual ou exportar somente lacuna específica.
- **Contraindicação:** retenção/exportação/consulta comprovadamente insuficiente. **Validar:** matriz pergunta→capacidade→lacuna.

## Anomalia sem baseline

- **Contexto/sinal:** detecção automática antes de volume/comportamento estável.
- **Custo/risco:** alertas de sazonalidade, mudança de produto e ruído.
- **Alternativa:** threshold simples com janela, segmentação ou coleta de baseline sem pager.
- **Contraindicação:** padrões com sinal estável e custo de falso negativo alto podem justificar avaliação controlada. **Validar:** replay histórico, precisão/recall e explicabilidade.
