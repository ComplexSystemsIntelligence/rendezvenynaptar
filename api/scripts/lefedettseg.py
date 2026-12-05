"""Követelmény–teszt lefedettség: mely REQ-azonosítókra hivatkozik legalább egy teszt (TASKS 18).

Használat:  uv run python scripts/lefedettseg.py [--markdown]
A tesztek nevében (test_req010_…) vagy docstringjében (REQ-010, AC-010a, REQ-020…022) keres.
Kilépési kód 1, ha egy [M] követelménynek nincs tesztje és nincs indokolt kivétele."""

import re
import sys
from collections import defaultdict
from pathlib import Path

API = Path(__file__).parents[1]
SPEC = API.parent / "specs" / "001-rendezvenyek" / "SPEC.md"

# Tudatos, indokolt kivételek – a PR-ban is ezek szerepelnek
KIVETELEK = {
    "REQ-026": "emlékeztető háttérfeladattal – 10. modul",
}
RESZLEGES = {
    "REQ-028": "a K-05 döntésére vár; addig a jóváhagyott rendezvény csak megjegyzésben módosítható",
    "REQ-050": "fejlesztői azonosítás tesztelve; az OpenID Connect-folyamat a 10. modulban",
    "REQ-043": "az egységszűrés API-része tesztelve; a lista- és havi nézet a 9. modulban",
    "REQ-021": "értesítés interfészen át tesztelve; valódi e-mail-küldés a 10. modulban",
}


def kovetelmenyek() -> dict[str, str]:
    """REQ-azonosító → MoSCoW-jel a SPEC-ből."""
    return dict(re.findall(r"^- (REQ-\d{3}) \[([MSCW])\]", SPEC.read_text(encoding="utf-8"), re.M))


def ac_lekepezes() -> dict[str, set[str]]:
    """AC-001a → {REQ-001, REQ-002} a SPEC elfogadási kritériumaiból."""
    terkep = {}
    for ac, reqs in re.findall(r"^- (AC-\d{3}[a-z]) \(([^)]*)\)", SPEC.read_text(encoding="utf-8"), re.M):
        terkep[ac] = set(re.findall(r"REQ-\d{3}", reqs))
    return terkep


def _kibont(szoveg: str) -> set[str]:
    talalt = set()
    for a, b in re.findall(r"REQ-(\d{3})\s*(?:…|\.\.\.)\s*(?:REQ-)?(\d{3})", szoveg):
        talalt |= {f"REQ-{i:03d}" for i in range(int(a), int(b) + 1)}
    talalt |= {f"REQ-{n}" for n in re.findall(r"(?i)(?<![a-z0-9])req[-_]?(\d{3})", szoveg)}
    return talalt


def hivatkozasok() -> dict[str, set[str]]:
    """REQ → a rá hivatkozó tesztfájlok."""
    ac = ac_lekepezes()
    eredmeny = defaultdict(set)
    for f in sorted((API / "tests").glob("test_*.py")):
        if f.name == "test_lefedettseg.py":  # a saját példaszövegei nem számítanak
            continue
        szoveg = f.read_text(encoding="utf-8")
        reqs = _kibont(szoveg)
        for a in re.findall(r"(?i)(?<![a-z0-9])ac[-_]?(\d{3}[a-z])", szoveg):
            reqs |= ac.get(f"AC-{a}", set())
        for r in reqs:
            eredmeny[r].add(f.name)
    return eredmeny


def jelentes(markdown: bool = False) -> tuple[list[str], list[tuple]]:
    req, hiv = kovetelmenyek(), hivatkozasok()
    sorok, hianyzo = [], []
    for r, jel in sorted(req.items()):
        tesztek = ", ".join(sorted(hiv.get(r, ())))
        if tesztek:
            allapot = "részleges" if r in RESZLEGES else "lefedve"
            megj = RESZLEGES.get(r, "")
        elif r in KIVETELEK:
            allapot, megj = "kivétel", KIVETELEK[r]
        else:
            allapot, megj = "HIÁNYZIK", ""
            if jel == "M":
                hianyzo.append(r)
        sorok.append((r, jel, allapot, tesztek, megj))
    return hianyzo, sorok


def main() -> int:
    md = "--markdown" in sys.argv
    hianyzo, sorok = jelentes(md)
    if md:
        print("| Követelmény | Prioritás | Állapot | Tesztfájlok | Megjegyzés |\n|---|---|---|---|---|")
        for s in sorok:
            print("| " + " | ".join(s) + " |")
    else:
        for r, jel, allapot, tesztek, megj in sorok:
            print(f"{r} [{jel}] {allapot:<10} {tesztek} {('– ' + megj) if megj else ''}")
    if hianyzo:
        print("\nTeszt nélküli kötelező követelmények: " + ", ".join(hianyzo), file=sys.stderr)
    return 1 if hianyzo else 0


if __name__ == "__main__":
    sys.exit(main())
