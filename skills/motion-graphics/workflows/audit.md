# Workflow: audit

## Carregue

`references/quality-assurance/three-gates.md`, perfil relevante e apenas os módulos chamados pelo problema. Não aplique auditoria de cinema a UI nem regras de UI a uma peça de cinema sem motivo.

## Processo

1. Identifique se há source project, timeline, assets e master render; registre ferramentas, versões, hash e expectativa de entrega.
2. Escolha gates necessários. Se material já foi renderizado, o Gate 3 continua importante mesmo com composição aparentemente correta.
3. Automatize metadata, decoder, resolução/duração/FPS, frames/cadence, black/freeze candidates, áudio e checks de schema.
4. Extraia frames e intervalos; inspecione composição em movimento, leitura, timing, seams, oclusão, qualidade de matte, contraste e relação áudio/vídeo.
5. Classifique cada finding por severidade, evidência, timestamp/frame ou asset, confiança, causa provável e correção. Diferencie fato, heurística e julgamento.
6. Gere JSON conforme `../schemas/audit-report-v1.schema.json`, além de contact sheet/samples quando útil. Marque limites, ferramentas não disponíveis e ações aceitas.

## Intensidade

Uma microinteração usa states/frames do componente e preferência de movimento; sequência curta usa amostras de beats e cuts; entrega longa/multiformato usa os três gates, inspeção integral e prova de export. Não declare inspeção se não abriu os frames/áudio.
