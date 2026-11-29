# Gerador das imagens do README

Gera os SVGs em `assets/`: o cabeçalho e o card com o buraco negro em ASCII,
cada um nas versões clara e escura, com a fonte JetBrains Mono embutida.

## Como usar

```sh
python3 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/gen.py
```

Rode a partir da raiz do repositório. O script:

1. apaga os SVGs antigos de `assets/`;
2. gera os novos com um hash do conteúdo no nome (ex.: `card-dark-87cf97ee.svg`),
   para que o cache do GitHub nunca mostre uma versão antiga;
3. atualiza os nomes dos arquivos no `README.md`.

Depois é só fazer commit de `README.md` e `assets/`.

## Onde mudar cada coisa

| O quê | Onde |
|---|---|
| Nome, etiqueta e subtítulo do cabeçalho | `TAG`, `NAME`, `SUB` em `gen.py` |
| Campos do card | lista `CARD` em `gen.py` (`W` = largura em caracteres) |
| Cores dos temas | `THEMES` em `gen.py` |
| Tamanho, velocidade e nº de quadros do buraco negro | `ART` em `gen.py` |
| Forma do buraco negro (sombra, disco, brilho) | `blackhole.py` |

## Fonte

JetBrains Mono, © JetBrains, licenciada sob a SIL Open Font License 1.1
(veja `fonts/OFL.txt`).
