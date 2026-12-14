# Skills para agentes

Minha coleção pessoal de skills para agentes de IA. As pastas reúnem instruções reutilizáveis para engenharia de software, segurança, documentação, dados e operações. Cada skill tem um `SKILL.md` como ponto de entrada e pode incluir referências, scripts, modelos e avaliações.

## Autoria e uso

As skills deste repositório têm origens e termos documentados. Estas têm proveniência de terceiros ou conteúdo com licença distinta:

- **`technical-seo`** é uma adaptação baseada no plugin [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) e não foi criada por mim. Os detalhes de origem e licença estão em [`technical-seo/NOTICE.md`](technical-seo/NOTICE.md) e [`technical-seo/LICENSE`](technical-seo/LICENSE).
- **`security-audit`** foi criada pela [Cloudflare](https://github.com/cloudflare/security-audit-skill). Consulte o repositório original para os créditos e termos correspondentes.
- **`vector-design`** combina conteúdo original com código adaptado de [logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) e preserva um acervo local de estudo com 1.432 logos. Os SVGs não estão sob MIT; veja [`vector-design/SOURCES.md`](vector-design/SOURCES.md) e o aviso upstream na própria skill.
- **`iconography-design`** é uma skill independente para semântica, sistemas de ícones, símbolos de jogos e emojis. Inclui acervos locais com licenças individuais, ferramentas adaptadas de `vector-design` e três famílias originais. Consulte [`iconography-design/SOURCES.md`](iconography-design/SOURCES.md) antes de reutilizar materiais de referência.
- **`motion-graphics`** é uma competência independente para fundamentos, produção audiovisual, perfis de movimento, render determinístico, ferramentas locais e QA em três gates. Preserva/adapta conhecimento de [`99phx/documentary-collage-motion`](https://github.com/99phx/documentary-collage-motion), sob MIT, sem tornar sua estética ou stack uma regra universal. Consulte [`motion-graphics/NOTICE.md`](skills/motion-graphics/NOTICE.md) e [`motion-graphics/SOURCES.md`](skills/motion-graphics/SOURCES.md).

## Skills incluídas

| Skill | Descrição |
| --- | --- |
| [ci-cd-engineering](skills/ci-cd-engineering/SKILL.md) | Engenharia de CI/CD com análise local, segurança, otimização e gate rígido de 2.000 minutos mensais. |
| [api-security-practices](api-security-practices/SKILL.md) | Práticas de segurança, versionamento e contratos para APIs. |
| [application-security](skills/application-security/SKILL.md) | Engenharia de segurança de aplicações com requisitos rastreáveis, threat modeling, ferramentas locais e gates baseados em evidências. |
| [best-practices-rls](best-practices-rls/SKILL.md) | Políticas de Row-Level Security no PostgreSQL e isolamento de dados. |
| [database-performance](database-performance/SKILL.md) | Projeto, diagnóstico e otimização de bancos SQL, especialmente PostgreSQL. |
| [distributed-systems](distributed-systems/SKILL.md) | Projeto, diagnóstico e validação de sistemas distribuídos, com fundamentos, ferramentas locais e avaliação de falhas. |
| [documentation-expert](documentation-expert/SKILL.md) | Auditar, criar, validar e manter documentação técnica de software. |
| [domain-boundaries](domain-boundaries/SKILL.md) | Mapear e preservar limites entre domínios e camadas do sistema. |
| [iconography-design](iconography-design/SKILL.md) | Criar sistemas iconográficos, símbolos para jogos, ícones e emojis com foco em semântica e reconhecimento. |
| [modern-web-development](modern-web-development/SKILL.md) | Desenvolvimento, revisão e modernização de aplicações web. |
| [modular-and-scalable-infrastructure](modular-and-scalable-infrastructure/SKILL.md) | Orientação para arquitetura modular e infraestrutura simples de evoluir. |
| [motion-design](skills/motion-design/SKILL.md) | Design visual e engenharia de movimento para interfaces, marcas, jogos, audiovisual e composição procedural, com ferramentas locais e avaliação contextual. |
| [motion-graphics](skills/motion-graphics/SKILL.md) | Produção, análise, renderização e QA de motion graphics e peças audiovisuais, com perfis especializados e ferramentas locais. |
| [naming-conventions](naming-conventions/SKILL.md) | Consistência na nomenclatura de código, arquivos, APIs e conceitos. |
| [pragmatic-engineering](pragmatic-engineering/SKILL.md) | Decisões de engenharia guiadas por evidências e requisitos reais. |
| [prisma-best-practices](prisma-best-practices/SKILL.md) | Projeto, auditoria e manutenção segura de bancos com Prisma e PostgreSQL. |
| [security-audit](security-audit/SKILL.md) | Revisão defensiva de código em busca de vulnerabilidades — criada pela Cloudflare. |
| [software-performance](software-performance/SKILL.md) | Investigar, medir, explicar e otimizar desempenho de software com evidências. |
| [software-observability](software-observability/SKILL.md) | Projetar, avaliar e usar observabilidade proporcional para diagnosticar comportamento, falhas e confiabilidade de software. |
| [squarecloud-operations](squarecloud-operations/SKILL.md) | Operação, implantação e diagnóstico de recursos na Square Cloud. |
| [technical-seo](technical-seo/SKILL.md) | Auditoria e implementação de SEO técnico — adaptação de um plugin existente. |
| [testing-and-quality](testing-and-quality/SKILL.md) | Estratégia, implementação e análise de testes e critérios de qualidade. |
| [vector-design](vector-design/SKILL.md) | Design vetorial abrangente, engenharia SVG, famílias de assets e biblioteca local pesquisável de referência. |

## Plugins e skills recomendados

- **[Notion](https://openai.com/business/plugins/notion/)** — pode servir como base compartilhada de conhecimento e memória para agentes conectados ao workspace. Veja também o [plugin no GitHub](https://github.com/openai/plugins/tree/main/plugins/notion) e o projeto oficial para [sincronizar skills do Notion com um marketplace GitHub](https://github.com/makenotion/notion-skills-github-sync).
- **[GitHub](https://openai.com/business/plugins/github/)** — para consultar repositórios, issues e branches, acompanhar e revisar pull requests. Código do [plugin no GitHub](https://github.com/openai/plugins/tree/main/plugins/github).
- **[Impeccable](https://github.com/pbakaus/impeccable)** — skill para desenhar, criticar e refinar interfaces frontend. No Claude Code, instale pelo marketplace com `/plugin marketplace add pbakaus/impeccable` e `/plugin install impeccable@impeccable`.
- **[Ponytail](https://github.com/DietrichGebert/ponytail)** — ajuda o agente a reduzir código e complexidade desnecessários e evitar bloat.
- **[Logo Design Skill](https://github.com/kaankiziltug/logo-design-skill)** — conduz o agente na criação e refinamento de logos em SVG. No Claude Code, use `/plugin marketplace add kaankiziltug/logo-design-skill` e `/plugin install logo-design@logo-design-skill`.

## Como usar

Clone o repositório e escolha a pasta da skill desejada:

```bash
git clone git@github.com:SatoshoiDaemon/agent-skills.git
cd agent-skills
```

Ou baixe o .zip

Configure o agente para carregar a pasta selecionada conforme o mecanismo de skills que ele suporta. Copie a pasta completa para manter disponíveis os arquivos de referência e os recursos usados pela skill. Consulte o `SKILL.md` e o `README.md` de cada pasta quando existirem; eles descrevem o uso e os requisitos específicos.
