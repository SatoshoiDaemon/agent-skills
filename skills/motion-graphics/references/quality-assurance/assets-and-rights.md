# Assets, fontes, modelos e proveniência

## Fontes e preparação

Asset de arquivo, foto, vídeo, mapa, fonte, música, SFX, textura, dataset e modelo têm licenças distintas. Disponibilidade pública, item hospedado em archive.org, imagem generativa ou modelo gratuito não provam permissão para todo uso. Registre dono/criador, URL, item/arquivo exato, checksum, licença, restrições territoriais/uso comercial/atribuição e data de captura.

Archive Fetcher consulta metadados para descoberta e verificação de integridade; nunca supõe domínio público. Inspecione página do item e termos de cada asset antes de download/uso. Não remova atribuição nem transforme licenças não compatíveis em licença única do pacote.

## Recortes, alpha e 2.5D

Gate de asset verifica resolução, aspect ratio, perfil de cor, premultiplicação/straight alpha, bounding box, transparência, matte, borda, halo, qualidade após escala e fundo reconstruído. Inpainting usa pixels ao redor para estimar uma área oculta; não pode recuperar informação que não foi capturada. Óptico flow para suavização temporal pode criar ghosting em cuts, desoclusão e limbs cruzados.

Ao gerar layers 2.5D, registre ordem de profundidade e partes segmentadas, máscara, camada preenchida, sobreposição possível, shadow e zona não observada. Não invente uma imagem reconstruída como se fosse fonte documental.

## Modelos opcionais

RemBG/ONNX, BiRefNet/U²-Net, optical-flow, segmentação, remoção de fundo e geração de imagem podem possuir termos próprios e baixar pesos. Esta skill não baixa/instala modelos por padrão. Ao chamar `--allow-model-download`, a ação é explícita e pode acessar rede; registre modelo/versão/hash/licença e providencie cache local para offline. Escolha CPU/GPU conforme capacidade real, não como regra de OS.

## Assets procedurais locais

Texturas e superfícies sem fonte externa são geradas com seed. Guarde seed, parâmetros, dimensões e versão do gerador. Superfícies de jornal geradas são decorativas e são rotuladas “procedural / not historical source”; nunca são evidência histórica. Contact sheets indicam cobertura de alpha em píxeis, mas não validam qualidade de recorte.
