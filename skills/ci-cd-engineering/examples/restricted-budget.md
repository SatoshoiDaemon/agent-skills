# Pipeline com orçamento restrito

**Contexto.** Limite padrão rígido de 2.000 minutos faturáveis por mês; histórico curto e checks de segurança/qualidade essenciais.

**Fluxo.** Modelo de custo por evento/job/matriz/multiplicador; projeta cenários baixo, central, alto, retries, cancelamentos e reserva. Elimina build duplicado via promoção de digest; filtra testes por dependência demonstrada; agenda auditoria custosa com cobertura/freshness e preserva checks essenciais por mudança; aplica concurrency apenas em execuções substituíveis.

**Trade-off.** Otimizações são condicionais e verificadas. Uma proposta que ultrapassa o teto é reprovada/reformulada; não se removem gates automaticamente para alcançar o número. Self-hosted entra no custo total operacional.

**Gate.** Quality gate não-zero se total projetado exceder o orçamento explicitamente autorizado. `unknown` em volume, multiplicador ou custos de runner deve aparecer como faixa/insuficiência e não virar valor zero.

**Validação.** Reestime após período observado e revise previsão vs cobrança real; mantenha margem para pico e preço/multiplicador atualizado pelo provedor.
