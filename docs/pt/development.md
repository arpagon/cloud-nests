[Ninhos de Nuvem](../../README.pt.md) · [English](../en/development.md) · [Español](../es/development.md) · **Português (Brasil)**

# Gerar o jogo

Para jogar, baixem os [dois arquivos](../../README.pt.md). Para editar o jogo, instalem o **uv** e executem estes comandos na raiz do repositório. O projeto usa Python 3.14.4. A configuração inicial pode precisar de acesso à internet.

```sh
uv sync --frozen
uv run python -m coop --lang pt build
uv run python -m coop --lang pt check
uv run python -m unittest
uv run ruff check src tests
```

Em `dist/`, procurem `cloud-nests-pt-manual-letter.pdf` e `cloud-nests-pt-components-a4.pdf`. Repitam **tanto** a geração quanto a verificação com `--lang en` e `--lang es`. Os [vídeos](films.md) são separados. Não são necessários para gerar o jogo nem para jogar.

## Onde editar

- [Regras](../../src/coop/engine.py) e [missões](../../spec/garden.json): confiram quem pode agir, as reservas, as estrelas, as pontes, a poda e a regra de equilíbrio de Floco de neve. Mantenham os identificadores.
- [Impressão](../../spec/manufacturing.json): ordem das folhas, bases, cortes e posições. As medidas estão em milímetros a partir do canto superior esquerdo. Mantenham as cartas separadas dos painéis.
- [Arquivos de idioma](../../locales/): usem as mesmas chaves e os mesmos marcadores de substituição em `en`, `es` (es-419) e `pt` (pt-BR). Não recorram a outro idioma para cobrir textos ausentes. Editem frases inteiras, não os PDFs.

Revisem cada página alterada em tamanho real. Confiram quebras de linha, símbolos, cortes, emendas e contraste. Uma verificação digital não substitui a [oficina presencial](workshop.md). [Guia de colaboração](contributing.md).
