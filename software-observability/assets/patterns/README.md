# Padrões de observabilidade

Considere o padrão quando o contexto justificar; valide resultados no sistema, não por conformidade. “Mecanismo” inclui instrumentação e procedimento, não só produto.

## Log estruturado semântico

- **Contexto/mecanismo:** logs são consumidos por máquina e texto livre impede agrupamento; emita evento JSON estável com timestamp, nível, operação e resultado.
- **Benefício/custo:** facilita busca/correlação; exige schema, serialização e migração compatível.
- **Contraindicação/modo de falha:** script local com uma mensagem basta; schema livre e payload sensível criam risco.
- **Exemplo/validação:** agrupe `payment.declined` por classe de erro; execute caso de falha e verifique contexto sem PII.

## Contexto de correlação

- **Contexto/mecanismo:** operação atravessa handlers ou jobs; propague request/correlation/job ID em contexto de execução.
- **Benefício/custo:** reconstrói sequência sem tracing completo; requires lifecycle/cleanup em pool e metadata em fila.
- **Contraindicação/modo de falha:** fluxo único local; ID redefinido ou reutilizado mistura requisições.
- **Exemplo/validação:** log do request e worker compartilha job ID; teste concorrência e ausência de vazamento de contexto.

## Instrumentação semântica

- **Contexto/mecanismo:** métricas/span genéricos não explicam negócio; nomeie operações, unidade e estados terminais.
- **Benefício/custo:** permite consulta orientada a operação; requer contrato estável e manutenção.
- **Contraindicação/modo de falha:** instrumentar cada função gera volume e duplicidade.
- **Exemplo/validação:** contagem de reconciliação concluída/falha; confira denominador com saída da reconciliação.

## RED e USE seletivos

- **Contexto/mecanismo:** serviço ou recurso está sob suspeita; organize taxa/erro/duração e utilização/saturação/erro.
- **Benefício/custo:** triagem padronizada; não mede completude ou correção de negócio automaticamente.
- **Contraindicação/modo de falha:** domínio sem requisições ou fila; escolher um sinal inadequado mascara problema.
- **Exemplo/validação:** use idade da fila e throughput para worker; injete backlog e confirme saturação/resolução.

## Budget de erro e burn rate

- **Contexto/mecanismo:** SLO confiável orienta prioridade e janela; calcule erro permitido e consumo relativo.
- **Benefício/custo:** conecta confiabilidade a decisão; depende de população e resultado válidos.
- **Contraindicação/modo de falha:** tráfego baixo sem eventos suficientes ou time sem decisão associada.
- **Exemplo/validação:** simule falhas em janela curta/longa; compare alerta com impacto de usuário e reset do budget.

## Sampling adaptativo ou consciente de erro

- **Contexto/mecanismo:** volume de traces/logs é alto e orçamento limitado; preserve população representativa e eventos raros úteis.
- **Benefício/custo:** reduz ingestão; introduz viés, configuração, coordenação e risco de erro perdido.
- **Contraindicação/modo de falha:** auditoria completa ou volume baixo; porcentagem uniforme pode apagar erro raro.
- **Exemplo/validação:** retenha trace de erro e amostra de sucesso; replay de fixture com erro raro e meça preservação/volume.

## Fila de telemetria limitada e exporter degradável

- **Contexto/mecanismo:** rede/backend pode cair; timeout, fila com limite, política de drop e contador de drop.
- **Benefício/custo:** evita bloqueio/uso ilimitado; pode perder telemetria e requer observabilidade da pipeline.
- **Contraindicação/modo de falha:** auditoria que exige persistência não pode ser descartada pelo mesmo caminho best-effort.
- **Exemplo/validação:** derrube endpoint de staging e confirme latência da aplicação, limite de memória e perda reportada.

## Anotação de deploy

- **Contexto/mecanismo:** regressões seguem mudança; associe versão e hora do deploy à visão histórica.
- **Benefício/custo:** reduz tempo de correlação; anotação atrasada ou horário errado engana.
- **Contraindicação/modo de falha:** processo local sem dashboard temporal.
- **Exemplo/validação:** compare mesma rota por versão e confirme que evento de deploy vem do sistema de release.

## Alerta acionável com hysteresis

- **Contexto/mecanismo:** condição exige ação; threshold/janela e condição de recuperação distinta.
- **Benefício/custo:** menos oscilação e notificação duplicada; atraso/hysteresis pode esconder mudança rápida.
- **Contraindicação/modo de falha:** alerta sem responsável/runbook.
- **Exemplo/validação:** replay de série com ruído em torno do threshold e meça notificação, latência e falsos positivos.

## Timeline com fontes explícitas

- **Contexto/mecanismo:** incidente possui logs, deploys, métricas e notas; ordene preservando origem e horário original.
- **Benefício/custo:** torna lacunas visíveis; normalização não corrige skew de relógio.
- **Contraindicação/modo de falha:** não use timestamp aproximado para provar causalidade.
- **Exemplo/validação:** monte timeline a partir de logs e release; revise eventos sem horário e cadeia causal separadamente.

## Retenção diferenciada

- **Contexto/mecanismo:** valor e risco variam por classe de telemetria; retenha evento crítico/auditável e amostras operacionais por políticas diferentes.
- **Benefício/custo:** controla armazenamento e minimização; políticas e legal hold exigem manutenção.
- **Contraindicação/modo de falha:** retenção uniforme infinita ou remover evento de auditoria sob política de debug.
- **Exemplo/validação:** simule expiração, backup e exclusão; confirme que períodos e acessos correspondem ao objetivo.
