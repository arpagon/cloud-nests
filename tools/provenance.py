"""Offline source inventory. Review licenses before updating pins or adding assets."""

import hashlib
import json
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "spec/provenance.json"
TREES = {
    ".github",
    "LICENSES",
    "assets",
    "docs",
    "film",
    "fonts",
    "locales",
    "media",
    "production",
    "reports",
    "spec",
    "src",
    "tests",
    "tools",
}
EXCLUDE = {"__pycache__", "node_modules", "build", "dist"}
OMIT = {".pyc", ".pyo", ".pdf", ".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v"}
# Top-level package terms, not the complete license sets of platform wheels.
PYTHON = {
    "charset-normalizer": ("3.5.3", "MIT", "Ahmed R. Tahri"),
    "numpy": ("2.3.5", "BSD-3-Clause", "NumPy Developers"),
    "pillow": ("13.0.0", "MIT-CMU", "Pillow contributors"),
    "pymupdf": (
        "1.27.2.2",
        "Dual Licensed - GNU AFFERO GPL 3.0 or Artifex Commercial License",
        "Artifex",
    ),
    "reportlab": ("4.4.10", "BSD-3-Clause", "ReportLab Inc."),
    "ruff": ("0.15.7", "MIT", "Astral and contributors"),
    "uv_build": ("0.9.25", "MIT OR Apache-2.0", "Astral and contributors"),
}
# Isolated build dependencies do not appear in uv.lock. Source: PyPI release metadata.
BUILD_HASH = "0683591211daf8d60c95da01536f7afb8324f8382e9d14b1580d33d9bee40cf4"
# The HyperFrames tarball contains vendor files not listed as npm dependencies.
VENDOR = {
    "package": "hyperframes@0.9.13",
    "path": "dist/vendor/npm/gsap@3.15.0/dist",
    "author": "GreenSock",
    "license": "https://gsap.com/standard-license/",
    "sha256": {
        "CustomEase.min.js": "466e426a5c60c21c94b15a30a3dffacac9bb39ce8f4e07d071d7d4bb1be43390",
        "MotionPathPlugin.min.js": "ace44a07c6c179f5347d9b46a152d468e4c9f272ee0d68bf0354e00d60000693",
        "gsap.min.js": "92bb9a96476f983d212a2bc4f54c889039c1696dd4461d40a736860938570fbb",
    },
}


def sources(directory):
    """Only project paths, including new files before staging. No Git or install needed."""
    for path in directory.iterdir():
        if directory == ROOT:
            if path.name not in TREES | {
                ".gitignore",
                ".python-version",
                "pyproject.toml",
                "uv.lock",
                "NOTICE",
            }:
                if not path.match("README*.md"):
                    continue
        elif path.name.startswith(".") or path.name in EXCLUDE or path.name.endswith(".egg-info"):
            continue
        if path.is_symlink():
            raise ValueError(path.relative_to(ROOT))
        if path.is_dir():
            yield from sources(path)
        elif path != OUTPUT and path.suffix.lower() not in OMIT:
            yield path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def python_packages(config):
    lock = tomllib.loads((ROOT / "uv.lock").read_text("utf-8"))
    packages = {}
    for p in lock["package"]:
        if p["source"] == {"editable": "."}:
            continue
        if p["source"] != {"registry": "https://pypi.org/simple"} or p["name"] in packages:
            raise ValueError(p["name"])
        packages[p["name"]] = p
    packages["uv_build"] = {
        "version": PYTHON["uv_build"][0],
        "sdist": {"hash": "sha256:" + BUILD_HASH},
    }
    if packages.keys() != PYTHON.keys():
        raise ValueError("Review Python dependency licenses")
    scopes = {}
    for scope, pins in (
        ("runtime", config["project"]["dependencies"]),
        ("dev", config["dependency-groups"]["dev"]),
        ("build", config["build-system"]["requires"]),
    ):
        for pin in pins:
            name, version = pin.split("==")
            if PYTHON[name][0] != version:
                raise ValueError(pin)
            scopes[name] = scope
    if scopes.get("uv_build") != "build":
        raise ValueError("uv_build")
    result = {}
    for name, package in packages.items():
        version, license_name, author = PYTHON[name]
        if version != package["version"]:
            raise ValueError(name)
        result[name] = {
            "version": version,
            "scope": scopes.get(name, "transitive"),
            "license": license_name,
            "author": author,
            "source": f"https://pypi.org/project/{name}/{version}/",
            "sdist": package["sdist"]["hash"],
        }
    return result


def film_packages(hashes):
    lock = "media/package-lock.json"
    if lock not in hashes:
        if "media/package.json" in hashes:
            raise ValueError(lock)
        return {}
    # Re-audit the lock, including bundled GSAP, before accepting dependency changes.
    if hashes[lock] != "d83c36168c390528e3a259a9703ab8b9b9e7b0b9968b10dad37d215ffcf54f12":
        raise ValueError("Review film dependency licenses")
    packages = json.loads((ROOT / lock).read_bytes())["packages"]
    if (
        packages.pop("")["dependencies"]
        != json.loads((ROOT / "media/package.json").read_bytes())["dependencies"]
    ):
        raise ValueError(lock)
    return {
        "source": lock,
        "scope": "optional; registry sources and integrity by lock path, including platform variants",
        "packages": {
            key: {k: pkg[k] for k in ("version", "license", "integrity")}
            for key, pkg in packages.items()
        },
        "bundled_in_tool": VENDOR,
    }


def inventory():
    hashes = {p.relative_to(ROOT).as_posix(): digest(p) for p in sources(ROOT)}
    config = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))
    # The Lato release and reserved-name notice apply to these exact three files.
    if (
        hashes["fonts/SHA256SUMS"]
        != "b9d299a6124f12e8d21dd73a9a173dfa0b2afb502c433bb390e682644434ee33"
    ):
        raise ValueError("Review font provenance")
    font_list = (ROOT / "fonts/SHA256SUMS").read_text("utf-8").splitlines()
    fonts = {name: sha for sha, name in (line.split() for line in font_list)}
    if fonts != {k: v for k, v in hashes.items() if k.startswith("fonts/") and k.endswith(".ttf")}:
        raise ValueError("fonts/SHA256SUMS")
    if json.loads((ROOT / "spec/art.json").read_bytes())["approved"]:
        raise ValueError("Review imported art before distribution")
    return {
        "schema": 1,
        "project": {
            "version": config["project"]["version"],
            "author": "Sebastian Rojo (arpagon)",
            "year": 2026,
            "status": "licensed as specified in NOTICE",
            "scope": "NOTICE",
            "software": "MIT",
            "creative_expression": "CC-BY-4.0",
            "art": "Project drawing code and game data; no imported illustrations",
            "media": "Project production sources only; no rights to third-party media",
        },
        "separate_trailer": {
            "release": "trailer-v1",
            "file": "the-second-knock.mp4",
            "sha256": "d1d1bbcb9b15a88a7e928b33da6820d9163a31bb267ddb49f034608f4fab9e5f",
            "scope": "Separate release asset; outside the project license grants. See NOTICE.",
            "production": "MiniMax H3 picture, Qwen synthetic voices, ACE-Step music, original effects",
        },
        "fonts": {
            "files": sorted(fonts),
            "author": "Łukasz Dziedzic (tyPoland)",
            "source": "https://www.latofonts.com/",
            "package": "fonts-lato 2.015-1build1",
            "version": "2.015",
            "license": "OFL-1.1",
            "reserved_name": "Lato",
            "distribution": "Unmodified; include copyright and OFL; embedding allowed",
        },
        "external": {
            "distribution": "Installed separately, not modified or redistributed here",
            "python": {
                "version": config["project"]["requires-python"],
                "author": "Python Software Foundation and contributors",
                "license": "PSF-2.0",
                "source": "https://docs.python.org/3/license.html",
            },
            "pypi": python_packages(config),
            "scope": "Package-level licenses; see upstream notices for bundled components",
            "npm": film_packages(hashes),
        },
        "sha256": hashes,
    }


if __name__ == "__main__":
    data = (json.dumps(inventory(), ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    if sys.argv[1:] == ["--check"]:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != data:
            raise SystemExit("spec/provenance.json: SHA-256 / metadata mismatch")
    elif len(sys.argv) == 1:
        OUTPUT.write_bytes(data)
    else:
        raise SystemExit("python tools/provenance.py [--check]")
