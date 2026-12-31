"""Offline command line. Run from the checkout; no system language negotiation."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .render import LANGUAGES, render, strings


def main(args=None):
    args = list(sys.argv[1:] if args is None else args)
    lang = "en"
    if "--lang" in args:
        index = args.index("--lang")
        if args[index + 1 : index + 2] and args[index + 1] in LANGUAGES:
            lang = args[index + 1]
            del args[index : index + 2]
    copy = strings("cli", lang)
    if not args or args in (["--help"], ["-h"]):
        print("python -m coop [--lang en|es|pt] build|check|audit")
        print(copy["help"])
        return 0
    if len(args) != 1 or args[0] not in ("build", "check", "audit"):
        print(copy["invalid"], file=sys.stderr)
        return 2
    try:
        if args[0] == "build":
            print(*render(lang=lang), sep="\n")
        elif not __debug__:
            raise RuntimeError("verification needs assertions")
        elif args[0] == "check":
            from .preflight import check

            hashes, _ = check(lang=lang)
            with TemporaryDirectory() as tmp:
                render(Path(tmp), lang, gray=True)
                check(Path(tmp), lang, gray=True)
            print(copy["verified"], *hashes, sep="\n")
        else:
            from .audit import audit

            print(copy["verified"], json.dumps(audit(), sort_keys=True))
    except (AssertionError, ValueError, RuntimeError, ImportError, OSError, KeyError) as exc:
        print(copy["failed"], type(exc).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
