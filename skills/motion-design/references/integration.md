# Integração com skills do repositório

`motion-design` permanece executável de forma independente. Não importa módulos de outras skills e não exige que elas estejam instaladas. Se disponíveis, consulte-as para áreas específicas:

| Skill | Complemento | Limite de integração |
| --- | --- | --- |
| `vector-design` | Construção e auditoria vetorial; preparação SVG | Este skill não copia seus scripts nem biblioteca de logos. SVGs de referência não são automaticamente licenciados para motion. |
| `iconography-design` | Semântica, família de ícones e SVG para UI/jogos | Reutilize conceitos de família e legibilidade; confira avisos/licença dos assets e ferramentas. |
| `modern-web-development` | APIs de navegador, rendering web, compatibilidade e reduced motion | Use a referência de APIs; não importe código ou snapshots upstream sem licença/NOTICE correspondente. |
| `software-performance` | Profiling, amostragem, análise e comparação | Use sua metodologia; scripts da skill têm proveniência própria e não são dependência desta CLI. |
| `software-observability` | Telemetria para comportamento em execução | A skill de motion registra medidas de frame/render localmente; tracing de aplicação é outro domínio. |
| `testing-and-quality` | Estratégia e desenho de testes | Use como orientação, sem redistribuir código cuja licença não foi declarada. |
| `pragmatic-engineering` | Proporcionalidade, custo e decisão técnica | Aplique os princípios; não acople a implementação nem copie templates sem licença. |

## Projeto `documentary-collage-motion`

O repositório [99phx/documentary-collage-motion](https://github.com/99phx/documentary-collage-motion) foi auditado em 2026-12-14. O upstream declara MIT para seu próprio código e copyright Paul Dantas, 2026. Esta skill não redistribui código ou assets dele. Técnicas generalizáveis registradas em `editorial-motion/workflow.md`: planejar beats, recortes e planos, gerar provas antes de render caro, construir pranchas em sequência, observar bordas/alpha e relacionar achados a timestamps. As configurações estéticas e limiares do plugin permanecem específicas do projeto.

Se algum código upstream for adaptado depois, preserve aviso de copyright e texto MIT no arquivo/NOTICE, indique alterações e valide licenças dos assets e dependências individualmente. Licença do repositório não sublicencia automaticamente mídia de terceiros incluída. Reuso de código de outras skills também requer verificar licença por arquivo; vários diretórios não declaram licença.
