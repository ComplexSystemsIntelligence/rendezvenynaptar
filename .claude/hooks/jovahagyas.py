#!/usr/bin/env python3
"""PreToolUse-hook (Edit|Write|MultiEdit): a specifikáció jóváhagyását emberi döntéshez köti (16. modul).

A CLAUDE.md szabálya szerint egy SPEC.md jóváhagyott állapotát csak ember állíthatja be. A CLAUDE.md
azonban kérés, nem garancia; ez a hook kikényszeríti. Ha egy specs/*/SPEC.md módosítása után több
„jóváhagyva” állapotsor lenne, mint előtte, a hook nem tilt, hanem rákérdez: a jóváhagyó az ember,
aki a kérdésre igennel felel. Minden más módosítást (a SPEC tartalmát is) a szokásos engedélyezés kezel.

Bemenet: a Claude Code JSON-ja a szabványos bemeneten. Kimenet: semmi (engedi) vagy
{"hookSpecificOutput": {"permissionDecision": "ask", ...}}.
"""

import json
import re
import sys
from pathlib import Path

SPECFAJL = re.compile(r"(^|/)specs/[^/]+/SPEC\.md$")
JOVAHAGYVA = re.compile(r"^Állapot:.*jóváhagyva", re.M | re.I)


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
    """A rákérdezés oka, vagy None, ha a módosítás nem állít be jóváhagyott állapotot."""
    bemenet = adat.get("tool_input") or {}
    fajl = bemenet.get("file_path", "").replace("\\", "/")
    if not SPECFAJL.search(fajl):
        return None
    parok = valtozasok(adat.get("tool_name", ""), bemenet, Path(adat.get("cwd") or "."))
    elotte = sum(len(JOVAHAGYVA.findall(r or "")) for r, _ in parok)
    utana = sum(len(JOVAHAGYVA.findall(u or "")) for _, u in parok)
    if utana <= elotte:
        return None
    return (
        f"Jóváhagyás: a(z) {fajl} módosítása „jóváhagyva” állapotot állítana be. A specifikációt csak "
        "ember hagyhatja jóvá (CLAUDE.md). Ha te vagy a jóváhagyó, és a jóváhagyó nevét és a dátumot "
        "is tartalmazza a sor, engedélyezd; különben utasítsd el."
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
