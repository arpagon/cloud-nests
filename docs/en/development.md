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

## Verify a release

Run `uv run python -m coop audit` to regenerate the game data in isolation. Before a release, run `uv run python tools/edition.py` with a fresh, empty `dist/` directory. It builds each language twice, checks the grayscale proofs in temporary storage and writes six PDFs, notes and `SHA256SUMS`. Verify the downloads from their directory with `sha256sum -c SHA256SUMS` after downloading all listed files. Players only need the two PDFs in their language.

Review changes in sources and credits before refreshing the [inventory](../../spec/provenance.json) with `uv run python tools/provenance.py`. Inspect its diff and run the command again with `--check`. Do not just accept a changed font or dependency.

The read-only workflow checks the game. The separate draft workflow requires a reviewed tag on main, a protected `release` environment with reviewer approval, and its `RIGHTS_OK` variable set to the approved commit ID. It stages a draft only. Never replace an existing release: issue a patch version with a list of affected sheets.
