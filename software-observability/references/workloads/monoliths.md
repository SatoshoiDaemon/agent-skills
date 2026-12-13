# Monólitos

Comece pelo request ID no limite de entrada, logs de evento estruturado e duração por operação relevante. Diferencie operação interna por nome estável e registre erro final com causa limitada. Instrumente fila/pool e transições importantes. Tracing dentro do mesmo processo raramente é primeiro passo se contexto nos logs permite montar timeline; adicione spans somente se caminho interno, chamadas bloqueantes ou espera entre módulos não puderem ser diagnosticados com instrumentos menores.
