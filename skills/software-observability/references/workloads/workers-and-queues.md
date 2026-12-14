# Workers e filas

Meça idade do item mais antigo, chegada/saída, profundidade, tentativas/retries, rejeição, resultado final e duração por tipo controlado. Heartbeat precisa indicar progresso da unidade de trabalho, não apenas processo vivo. Correlacione job com evento de origem sem registrar payload sensível. Detecte poison messages e backlog com política de limite e replay segura. Um worker lento pode ser dependência externa bloqueada; registre tempo de espera separado de computação quando possível.
