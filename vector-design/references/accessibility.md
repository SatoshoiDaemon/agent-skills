# Acessibilidade de assets vetoriais

A necessidade de acessibilidade depende da função do asset no produto e de como ele é incorporado. A semântica de um arquivo autônomo não substitui o texto alternativo, nome de controle ou descrição oferecidos pelo elemento hospedeiro.

## Texto alternativo e semântica

- **Informativo:** forneça ao host um texto alternativo conciso que comunique a informação relevante. Para diagramas complexos, ofereça um equivalente textual adjacente ou uma descrição longa.
- **Funcional:** descreva a ação ou destino do controle, e não a aparência (“Abrir mapa”, por exemplo, em vez de “ícone de pin”).
- **Decorativo:** não exponha um nome redundante para tecnologia assistiva; no host, use o tratamento decorativo apropriado.
- **Marca:** o nome pode identificar a marca quando isso for relevante. Não repita o mesmo nome no host e na descrição interna sem necessidade.

Um SVG independente pode usar `<title>` e, quando uma descrição adicional ajudar, `<desc>` ligados por `aria-labelledby` ou `aria-describedby` conforme o caso. Inline SVG, `<img src="asset.svg">` e background CSS têm contextos de acessibilidade diferentes. Confira no navegador e leitor de tela alvo; a simples presença de `<title>` não demonstra compatibilidade completa.

## Cor, contraste e identificação

Para texto comum, elementos de controle e partes gráficas essenciais de uma interface, identifique os critérios WCAG aplicáveis e o contraste com o fundo real. Texto que compõe um logotipo ou nome de marca tem uma exceção específica em WCAG 1.4.3; os textos e controles ao redor não herdam essa exceção. Ornamentação sem informação funcional não deve ser avaliada como se fosse um controle. Veja os links oficiais em `SOURCES.md`.

Não codifique estado apenas por matiz se pessoas precisarem diferenciar esse estado. Use forma, padrão, rótulo, posição ou outros canais. Simule daltonismos com ferramentas quando a informação depender de cor, mas compare também luminância e fundos reais.

## Movimento e interação

Se o asset tiver animação, mantenha o estado final compreensível, evite flashes ou movimento inevitável em contextos sensíveis e respeite preferências de movimento reduzido no host. Para um SVG estático, prepare camadas para futuras animações apenas quando solicitado; não acrescente semântica ou controles que o asset não implementa.
