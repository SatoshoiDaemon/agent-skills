# Transições: catálogo e Speed-Blur Seam Law

O catálogo JSON guarda 18 IDs estáveis com parâmetros, intenção, contextos, compatibilidade e critérios de validação. Esta referência resume famílias. Consulte `python3 scripts/mg.py catalog search --category transition` para recuperar apenas as entradas necessárias.

## Dezoito receitas preservadas

1. **Rack-Focus Punch-In** — mudar escala e foco para um detalhe; requer destino e enquadramento motivados.
2. **Rack-Focus Blur Bridge** — desfocar saída e recuperar foco na entrada; o blur pode mascarar uma mudança espacial ruim.
3. **Whip-Pan** — pan acelerado com blur direcional; combine vetor e velocidade entre planos.
4. **Continuous Diagonal Desk Pan** — percorrer um campo maior sem corte; exige overscan.
5. **Camera Z-Rotation Sweep** — roll com pan/escala; teste corners e alinhamento.
6. **Match Zoom-Out** — imagem sai de fullscreen e se revela em moldura/tela; registre a correspondência.
7. **Exponential Zoom Dive** — entrar em detalhe por aceleração de escala; escolha ponto de corte com cuidado.
8. **Crumpled Paper Toss** — estados discretos de dobra/amasso mais trajetória e oclusão num receptáculo.
9. **Torn-Paper Expansion** — matte irregular abre uma superfície; bordas e alpha precisam de resolução adequada.
10. **Burnt-Edge Reveal** — abertura com borda carbonizada estilizada; não representa combustão ou arquivo real.
11. **Brush-Stroke Reveal** — matte acompanha direção de pincelada; veja clipping e velocidade de leitura.
12. **3D Book Page Flip** — eixo de dobra, verso, sombra e perspectiva precisam concordar.
13. **Stop-Motion Surface Swap** — troca discreta de material sob foreground suave; cadência é escolha estética.
14. **Match-Position Cross-Dissolve** — alinhar sujeito por âncora e dissolver; tolerância depende da resolução.
15. **Anchor-Locked Montage** — manter sujeito estável em mudanças de contexto; confirme que fundo não vira estrobo.
16. **Match Object Transfer** — persistir objeto reconhecível em novo espaço; preserve sua identidade.
17. **Halftone Print-In** — resolver retícula para imagem; a frequência precisa sobreviver a escala e compressão.
18. **Hard Beat Cut + Blank Breath** — corte e pausa em superfície vazia; a pausa deve servir ao argumento.

## Speed-Blur Seam Law

No projeto upstream, muitas saídas aceleram e desfocam e as entradas recuperam foco no mesmo vetor. Preserve isso como assinatura possível do perfil documental. Em outras linguagens, cortes secos, match-on-action, dissolve, fade, continuidade sonora ou corte por movimento podem ser mais adequados. Não aplique blur em toda emenda.

Para construir uma seam pareada, declare eixo/direção, ponto de corte, velocidade de saída/entrada, âncora, escala, campo de visão, curva e janela de áudio. Compare ao menos quatro frames renderizados atravessando o corte. Uma percepção de continuidade exige teste visual; parâmetros semelhantes não provam continuidade de pixels.

## Transições ópticas, gráficas, físicas e editoriais

Use transição óptica quando foco/lente/blur motivarem a passagem; gráfica quando formas e máscaras conectarem; física quando um material ou objeto causar a mudança; editorial quando o corte e a relação temporal forem a mensagem. A transição deve preservar orientação, leitura e localização quando são necessárias à compreensão.
