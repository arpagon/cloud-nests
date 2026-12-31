[Cloud Nests](../../README.md) · **English** · [Español](../es/development.md) · [Português (Brasil)](../pt/development.md)

# Build the game

To play, use the [two downloads](../../README.md). To edit the game, install **uv** and run these commands from the repository root. The project pins Python 3.14.4. Initial setup may need network access.

```sh
uv sync --frozen
uv run python -m coop --lang en build
uv run python -m coop --lang en check
uv run python -m unittest
uv run ruff check src tests
```

Look in `dist/` for `cloud-nests-en-manual-letter.pdf` and `cloud-nests-en-components-a4.pdf`. Repeat **both** build and check with `--lang es` and `--lang pt`. The [films](films.md) are separate; they are not needed to build or play the game.

## Where to edit

- [Rules](../../src/coop/engine.py) and [missions](../../spec/garden.json): check ownership, stock, stars, bridges, pruning and the Snowflake balance rule. Keep IDs stable.
- [Printing](../../spec/manufacturing.json): sheet order, stock, cuts and slots. Measurements are millimeters from the top left. Keep cards separate from board panels.
- [Language files](../../locales/): match keys and placeholders across `en`, `es` (es-419) and `pt` (pt-BR). Do not rely on fallback text. Edit complete phrases, not PDF output.

Review every changed page at print size. Check line breaks, symbols, clipping, seams and contrast. A digital check is not a [physical workshop](workshop.md). [Contribution guide](contributing.md).
