# Runners hospedados e próprios

**Contexto.** Parte do workload exige hardware, rede ou localização particular; PR pode conter código não confiável.

**Fluxo.** Runners hospedados lidam com PR e checks gerais; pool efêmero self-hosted restrito executa builds confiáveis que precisam de recurso dedicado. Pool de publicação é separado por trust zone e recebe credenciais temporárias. Dispatch valida labels/escopo e encerra máquina após job.

**Trade-off.** Runners próprios podem reduzir cobrança do provedor, mas entram custo de máquina, idle, disco, patching, imagem, escala, egress, suporte e capacidade. Não chamar esse custo de zero.

**Validação.** Meça minutos faturáveis do provedor, compute-minutes próprios, utilização, fila, custo operacional e elapsed time. Teste persistência entre jobs, falha de teardown e isolamento de rede.
