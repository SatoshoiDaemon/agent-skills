# Workflow: design-motion-system

## Carregue

Perfil de marca/produto/mídia; `references/fundamentals/timing-cadence.md`; `references/art-direction/visual-storytelling.md`; `references/motion-physics/physical-motion.md`; `references/quality-assurance/accessibility.md` quando houver interação.

## Processo

1. Defina significado: quais estados, hierarquia, caráter, narrativa e feedback a linguagem precisa expressar.
2. Colete exemplos reais da identidade/sistema; descreva invariantes, sem transformar referência isolada em regra.
3. Especifique tokens: durações por classe de tarefa, curvas, distância/escala, spring/settle, staggering, câmera, parallax, transições, overlap, som e ritmo.
4. Separe comportamento repetido de assinatura estética e exceções. Categorize animáveis sem usar valores universais.
5. Crie recipes originais para entrada, saída, feedback, loading, erro, sucesso, mudanças de contexto e quiet/reduced motion quando aplicável.
6. Teste em extremos, reversão, interrupção, baixo desempenho, diversos aspect ratios e leitura sem cor/som. Para identidade, verifique reconhecimento sem excesso de repetição.
7. Entregue tokens em formato legível por máquinas, exemplos renderizados, instrução de implementação por tecnologia e critérios de auditoria.

## Saída

Motion system spec com conceitos, famílias e parâmetros, exemplos e limites — sem depender de um framework único.
