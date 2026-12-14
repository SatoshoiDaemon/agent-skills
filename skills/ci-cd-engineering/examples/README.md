# Exemplos contextualizados

Esses exemplos são briefings de arquitetura independentes de provedor. Não são configurações prontas para copiar: adapte o grafo, os eventos, as permissões e o orçamento ao repositório. Os números de custo não foram medidos e não devem ser inferidos destes textos. Para um simulador, forneça durações e frequências observadas ou estimadas explicitamente.

| Cenário | Exemplo | Decisão principal |
| --- | --- | --- |
| Pequeno | [small-project.md](small-project.md) | Pipeline simples; evite matriz sem variedade de runtime comprovada. |
| Full-stack | [full-stack.md](full-stack.md) | Limites de frontend, API, migrações e preview. |
| Monorepo | [monorepo.md](monorepo.md) | Grafo de dependências e fallback seguro para paths desconhecidos. |
| Microsserviços | [microservices.md](microservices.md) | Contratos entre serviços e releases independentes. |
| Biblioteca OSS | [open-source-library.md](open-source-library.md) | PR não confiável sem segredos; release assinado separadamente. |
| Containers | [containerized-app.md](containerized-app.md) | Imagem imutável por digest e promoção entre ambientes. |
| Multilíngue | [polyglot.md](polyglot.md) | Toolchains isoladas onde necessário, checks comuns compartilhados. |
| IaC | [infrastructure-as-code.md](infrastructure-as-code.md) | Plan seguro sem credencial de apply em código não confiável. |
| Híbrido | [hybrid-runners.md](hybrid-runners.md) | Separar workload confiável/não confiável e contabilizar custo próprio. |
| Orçamento restrito | [restricted-budget.md](restricted-budget.md) | Gate de 2.000 minutos faturáveis, reserva e garantia preservada. |

O schema intermediário documentado em `assets/schemas/` é a forma executável preferida para ferramentas. Consulte os limites declarados por adaptador; estes exemplos não simulam suporte a outros provedores.
