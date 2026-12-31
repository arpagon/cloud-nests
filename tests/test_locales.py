"""The three languages describe the same game; there is no source-language fallback."""

from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import re
from string import Formatter
import unittest
from urllib.parse import urlsplit

from coop.__main__ import main
from coop.render import LANGUAGES, filenames, strings

INDEX = json.loads(Path("spec/content.json").read_text("utf-8"))
BASE = "https://github.com/arpagon/cloud-nests/releases/download/v0.1.0/"
TRAILER = (
    "https://github.com/arpagon/cloud-nests/releases/download/trailer-v1/the-second-knock.mp4"
)
SHARED = {
    "Sol",
    "Gota",
    "Flor",
    "Carta",
    "Cartas",
    "Verificado",
    "Perfil",
    "Flor   /   5 cartas",
    "Créditos",
    "{world}   /   {kind}",
}


def leaves(node, path=()):
    if isinstance(node, dict):
        for key, item in node.items():
            yield from leaves(item, path + (key,))
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from leaves(item, path + (i,))
    else:
        yield path, node


def fields(string):
    return sorted(
        (name, fmt, conversion)
        for _, name, fmt, conversion in Formatter().parse(string)
        if name is not None
    )


class Parity(unittest.TestCase):
    def test_copy(self):
        self.assertEqual(tuple(INDEX["languages"]), LANGUAGES)
        for lang in LANGUAGES:
            self.assertEqual(
                {p.stem for p in Path("locales", lang).glob("*.json")}, set(INDEX["resources"])
            )
            labels = strings("print", lang)
            movie = strings("film", lang)
            book = strings("manual", lang)
            self.assertEqual(labels["locale"], INDEX["languages"][lang])
            self.assertEqual(movie["name"], labels["title"])
            self.assertEqual(book["name"], labels["title"])
            self.assertEqual(book["powers"], movie["roles"])
            if lang == "pt":
                for value in (book["first"], movie["tutorial"]["description"]):
                    self.assertIn("rã", value.casefold())
            self.assertEqual(labels["worlds"], movie["worlds"])
        for module in INDEX["resources"]:
            a, b, c = [dict(leaves(strings(module, lang))) for lang in LANGUAGES]
            self.assertEqual(a.keys(), b.keys())
            self.assertEqual(a.keys(), c.keys())
            for key in a:
                with self.subTest(module=module, key=key):
                    translations = [a[key], b[key], c[key]]
                    for sentence in translations:
                        self.assertIsInstance(sentence, str)
                        self.assertTrue(sentence.strip())
                        self.assertEqual(fields(sentence), fields(a[key]))
                    if len(set(translations)) != 3:
                        for value in translations:
                            if translations.count(value) > 1:
                                self.assertIn(value, SHARED)
                    for sentence in (a[key], c[key]):
                        self.assertNotRegex(
                            sentence,
                            r"(?i)[¿¡]|\b(?:Viento|Hoja|Hongo|Copo|Luna|semillas?|tablero|jardín|Nidos)\b",
                        )

    def test_cli(self):
        for lang in LANGUAGES:
            copy = strings("cli", lang)
            with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
                self.assertEqual(main(["--lang", lang, "--help"]), 0)
                self.assertIn(copy["help"], out.getvalue())
                self.assertEqual(main(["--lang", lang, "invalid"]), 2)
                self.assertIn(copy["invalid"], err.getvalue())

    def test_navigation(self):
        for lang in LANGUAGES:
            home = Path(f"README.{lang}.md" if lang != "en" else "README.md")
            docs = Path("docs", lang)
            self.assertEqual({p.stem for p in docs.glob("*.md")}, set(INDEX["pages"]))
            self.assertTrue(Path(".github/ISSUE_TEMPLATE", lang + ".md").is_file())
            for file in (home, *docs.glob("*.md")):
                with self.subTest(path=file):
                    body = file.read_text("utf-8")
                    self.assertGreater(len(body), 100)
                    if file in (home, docs / "films.md"):
                        self.assertIn(f"]({TRAILER})", body)
                    if file == home:
                        for target in filenames(lang):
                            self.assertIn(BASE + target, body)
                        self.assertIn(f"docs/{lang}/films.md#first-move", body)
                        self.assertIn(f"docs/{lang}/play.md#first-move", body)
                    for url in re.findall(r"\]\(([^)]+)\)", body):
                        link = urlsplit(url)
                        if link.scheme:
                            self.assertEqual(link.scheme, "https")
                            if "/releases/download/" in url:
                                self.assertIn(
                                    url, [TRAILER, *(BASE + name for name in filenames(lang))]
                                )
                            continue
                        dest = (file.parent / link.path if link.path else file).resolve()
                        self.assertTrue(dest.is_relative_to(Path.cwd()) and dest.exists(), url)
                        if link.fragment:
                            self.assertRegex(
                                dest.read_text("utf-8"),
                                r'(?:id|name)="' + re.escape(link.fragment) + '"',
                            )
