# Catálogo de ferramentas locais

Comandos de análise usam o contrato [`tool-result-v1`](../schemas/tool-result-v1.schema.json). A CLI evita dependências por padrão; comandos de mídia medem arquivos locais quando o executável/dependência está instalado.

| Comando | Tipo de resultado | Uso | Dependências/limites |
| --- | --- | --- | --- |
| `validate` | Determinístico | Valida ids, referências, ordem, valores e janela temporal da cena | Python stdlib; core subset do schema, não JSON Schema completo |
| `keyframes` | Determinístico | Relata contagem, gaps e velocidade média entre amostras | Easing afeta velocidade instantânea |
| `loop-check` | Determinístico | Compara endpoints declarados das tracks em loop | Não mede continuidade de derivada nem seam visual |
| `easing` | Determinístico | Gera pontos de curva e sinaliza overshoot | Não reproduz rasterizador/display |
| `spring` | Simulação | Integra massa-mola-amortecedor em Euler semi-implícito | Valores idealizados e passo explícito; não é renderer |
| `tokens` | Determinístico | Gera JSON ou CSS editável | Valores são pontos de partida, não padrão universal |
| `storyboard` | Determinístico | Gera SVG simplificado por amostra da cena | Sem fontes/imagens/máscaras/câmera/filtros ou render engine completo |
| `video-info` | Medido | Lê container, stream, duração, dimensões, fps e bytes | `ffprobe`; metadados não equivalem à inspeção visual |
| `extract-frames` | Medido | Extrai amostras em intervalos com saída PNG | `ffmpeg`; amostragem pode omitir eventos curtos |
| `contact-sheet` | Medido | Cria sheet JPEG ordenada a partir de amostras | `ffmpeg` + Pillow, ou filtro FFmpeg `tile`; JPEG é lossy |
| `compare-frames` | Medido | Compara MAE/fração de pixels acima do threshold ou PSNR | Pillow ou FFmpeg; sensível a alinhamento, cor e compressão |
| `video-audit` | Medido + heurística | Procura duplicações exatas e mudanças abruptas amostradas | `ffmpeg`/`ffprobe`; thresholds podem gerar falsos positivos/negativos |
| `transcode` | Medido | Converte/otimiza arquivo usando parâmetros explícitos | `ffmpeg`/`ffprobe`; saída requer revisão e licenças de codec por conta do usuário |
| `svg-audit` | Determinístico parcial | Inspeciona XML, script, handler, referência externa e SMIL | Não sanitiza nem prova segurança do renderer |
| `css-audit` | Heurístico | Procura propriedades animadas, layout, loops e reduced-motion | Regex; não é parser completo nem vê runtime JS |
| `accessibility-audit` | Heurístico | Localiza tracks espaciais/loops sem variant declarada | Metadados apenas; não certifica WCAG ou risco médico |
| `family` | Heurístico | Resume variação declarada de duração/easing por propósito | Não julga direção de arte |
| `estimate-size` | Estimativa | Calcula bytes teóricos por bitrate/duração e RGBA bruto | Não prevê VBR, mux, codec ou arquivo final |
| `tools` | Determinístico | Detecta programas opcionais no PATH | Não valida versão, codecs, performance ou licença do build |

Execute `python3 scripts/motionkit.py --help` e `python3 scripts/motionkit.py <command> --help` para a interface atual. Toda transformação externa usa argv sem shell e evita sobrescrever arquivos no comando `transcode`.
