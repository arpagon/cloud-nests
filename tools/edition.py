"""Build the print-only release in a clean directory; keep gray proofs temporary."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import re

from coop.preflight import check
from coop.render import LANGUAGES, render


def edition(out):
    if not __debug__:
        raise RuntimeError("verification needs assertions")
    if out.exists() and any(out.iterdir()):
        raise ValueError(f"choose a clean output directory: {out}")
    notes = []
    digests = {}
    for lang in LANGUAGES:
        files = render(out, lang)
        expected, seam = check(out, lang)
        with TemporaryDirectory() as tmp:
            for i, repeat in enumerate(render(tmp, lang)):
                assert files[i].read_bytes() == repeat.read_bytes(), repeat.name
                digests[files[i].name] = expected[i]
            render(tmp, lang, gray=True)
            gray, gray_seam = check(tmp, lang, gray=True)
        print(lang, expected, gray, seam, gray_seam)
        raw = Path("docs", lang, "release.md").read_text(encoding="utf-8")

        # GitHub release bodies are not relative to docs/<lang>/.
        def resolve(match):
            base = Path("docs", lang, match[1]).resolve().relative_to(Path.cwd())
            return f"](https://github.com/arpagon/cloud-nests/blob/main/{base.as_posix()})"

        notes.append(re.sub(r"\]\((?!https?://|#)([^)]+)\)", resolve, raw).strip())
    assert len(digests) == 6
    note = out / "NOTES.md"
    note.write_text("\n\n---\n\n".join(notes) + "\n", encoding="utf-8")
    digests[note.name] = sha256(note.read_bytes()).hexdigest()
    (out / "SHA256SUMS").write_text("".join(f"{digests[k]}  {k}\n" for k in sorted(digests)))


if __name__ == "__main__":
    edition(Path("dist"))
