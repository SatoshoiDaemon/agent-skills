# Scripts, CLI e ferramentas locais

Use mensagens de erro que indiquem ação segura, contexto não sensível, código de saída estável e duração quando útil. Stack trace completo é adequado para modo diagnóstico ou arquivo local controlado, nem sempre para terminal público. Evite instalar backend só para um processo local. Em CI, preserve stdout/stderr e duração, esconda secrets, retenha logs conforme necessidade e use exit code como resultado primário.

Se houver tarefa longa, emita progresso em intervalos úteis ou heartbeat; não crie um sistema de métricas remoto automaticamente. Logs em memória são voláteis e não devem ser a única evidência de job crítico.
