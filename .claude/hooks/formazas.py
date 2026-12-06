#!/usr/bin/env python3
"""PostToolUse-hook (Edit|Write|MultiEdit): ellenőrzés és formázás minden szerkesztés után (5. fejezet).

- A Claude Code beállítási fájljai (.claude/**/*.json, .mcp.json) szigorú JSON-ok: ha a szerkesztés
  után nem olvashatók, a hook 2-es kóddal jelzi a hibát, és az üzenetet a Claude látja – így még
  ugyanabban a körben javítja, mielőtt a hibás beállítás miatt egy hook vagy egy szerver csendben kiesne.
- Python-fájlt a ruff format, a felület fájljait a Prettier formáz, ha az eszköz elérhető
  (a ruff a 9., a Prettier a 11. fejezettől kerül a projektbe). Ha nincs eszköz, a hook nem tesz semmit.

A PostToolUse-hook semmit nem von vissza: a szerkesztés már megtörtént, a hook csak javít vagy jelez.
Bemenet: a Claude Code JSON-ja a szabványos bemeneten. Kilépési kód: 0, vagy 2 hibás JSON esetén.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath

GYOKER = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
WEB_KITERJESZTESEK = {".ts", ".tsx", ".js", ".jsx", ".css", ".html"}


def relativ(fajl: str) -> str:
    ut = Path(fajl)
    try:
        return ut.resolve().relative_to(GYOKER.resolve()).as_posix()
    except ValueError:
        return PurePosixPath(fajl.replace("\\", "/")).as_posix()


def beallitasi_json(rel: str) -> bool:
    return rel == ".mcp.json" or (rel.startswith(".claude/") and rel.endswith(".json"))


def futtat(parancs: list[str], hol: Path) -> None:
    # a formázó hibája nem állíthatja meg a munkát: a „kész” hook és a CI úgyis ellenőriz
    subprocess.run(parancs, cwd=hol, capture_output=True, text=True, timeout=60, check=False)  # noqa: S603


def main() -> int:
    try:
        adat = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    fajl = str((adat.get("tool_input") or {}).get("file_path", ""))
    if not fajl:
        return 0
    rel = relativ(fajl)
    ut = GYOKER / rel

    if beallitasi_json(rel) and ut.exists():
        try:
            json.loads(ut.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(
                f"Formázás: a(z) {rel} nem érvényes JSON ({e.msg}, {e.lineno}. sor). "
                "A Claude Code beállítási fájljaiban nem lehet megjegyzés és záró vessző; javítsd most.",
                file=sys.stderr,
            )
            return 2
        return 0

    if rel.endswith(".py") and shutil.which("ruff"):
        futtat(["ruff", "format", str(ut)], GYOKER)
    elif PurePosixPath(rel).suffix in WEB_KITERJESZTESEK and rel.startswith("web/"):
        prettier = GYOKER / "web" / "node_modules" / ".bin" / "prettier"
        if prettier.exists():
            futtat([str(prettier), "--write", "--ignore-unknown", str(ut)], GYOKER / "web")
    return 0


if __name__ == "__main__":
    sys.exit(main())
