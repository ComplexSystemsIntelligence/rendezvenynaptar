#!/usr/bin/env python3
"""PreToolUse-hook (Edit|Write|MultiEdit): a tesztek gyengítését emberi döntéshez köti (13. modul).

Ha egy tesztfájl módosítása kevesebb ellenőrzést hagyna (assert, expect), vagy kihagyást vezetne be
(skip, xfail, .only, .todo), a hook nem tilt, hanem rákérdez: a döntés az emberé. Indoklás: a bukó teszt
vagy hibát jelez a kódban, vagy hibás teszt – a kettő közül nem az ágens választ csendben.

Bemenet: a Claude Code JSON-ja a szabványos bemeneten. Kimenet: semmi (engedi) vagy
{"hookSpecificOutput": {"permissionDecision": "ask", ...}}.
"""

import json
import re
import sys
from pathlib import Path

TESZTFAJL = re.compile(
    r"(^|/)(api/tests/|web/src/teszt/|web/e2e/)|\.(test|spec)\.[jt]sx?$|(^|/)test_[^/]*\.py$"
)
ELLENORZES = re.compile(r"\bassert\b|\bexpect\(|\bpytest\.raises\(")
KIHAGYAS = re.compile(
    r"pytest\.mark\.(skip|skipif|xfail)|pytest\.(skip|xfail)\(|\b(it|test|describe)\.(skip|only|todo)\(|\bx(it|test)\("
)


def szamol(minta: re.Pattern, szoveg: str) -> int:
    return len(minta.findall(szoveg or ""))


def valtozasok(eszkoz: str, bemenet: dict, gyoker: Path) -> list[tuple[str, str]]:
    """(régi, új) szövegpárok a módosítás érintett részeire."""
    if eszkoz == "Edit":
        return [(bemenet.get("old_string", ""), bemenet.get("new_string", ""))]
    if eszkoz == "MultiEdit":
        return [(e.get("old_string", ""), e.get("new_string", "")) for e in bemenet.get("edits", [])]
    if eszkoz == "Write":
        ut = Path(bemenet.get("file_path", ""))
        ut = ut if ut.is_absolute() else gyoker / ut
        regi = ut.read_text(encoding="utf-8") if ut.exists() else ""
        return [(regi, bemenet.get("content", ""))]
    return []


def dontes(adat: dict) -> str | None:
    """A rákérdezés oka, vagy None, ha a módosítás nem gyengíti a teszteket."""
    bemenet = adat.get("tool_input") or {}
    fajl = bemenet.get("file_path", "")
    if not TESZTFAJL.search(fajl.replace("\\", "/")):
        return None
    parok = valtozasok(adat.get("tool_name", ""), bemenet, Path(adat.get("cwd") or "."))
    regi = sum(szamol(ELLENORZES, r) for r, _ in parok)
    uj = sum(szamol(ELLENORZES, u) for _, u in parok)
    okok = []
    if uj < regi:
        okok.append(f"csökkentené az ellenőrzések számát (előtte {regi}, utána {uj})")
    if sum(szamol(KIHAGYAS, u) for _, u in parok) > sum(szamol(KIHAGYAS, r) for r, _ in parok):
        okok.append("tesztkihagyást (skip, xfail, only, todo) vezetne be")
    if not okok:
        return None
    return (
        f"Tesztvédelem: a(z) {fajl} módosítása " + " és ".join(okok) + ". "
        "Bukó tesztnél előbb döntsd el: hibás a kód, vagy hibás a teszt? A teszt gyengítéséhez emberi "
        "jóváhagyás kell; ha a követelmény változott, előbb a SPEC módosuljon."
    )


def main() -> int:
    try:
        adat = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # érthetetlen bemenetnél nem akadályozunk (a hook nem válhat a munka akadályává)
    ok = dontes(adat)
    if ok:
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": ok,
                }
            },
            sys.stdout,
            ensure_ascii=False,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
