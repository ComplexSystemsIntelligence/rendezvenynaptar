#!/usr/bin/env python3
"""PreToolUse-hook (Edit|Write|MultiEdit): valódi környezeti fájlt az ágens nem írhat (4. fejezet).

A .env és a .env.* fájlokban titkok (jelszó, kulcs, token) élnek; ezeket ember viszi fel. A tiltó
szabály (Edit(./.env)) a pontos útvonalat védi; ez a hook a mintát is, kivétellel: a mintafájlok
(.env.example, .env.*.example) írhatók, mert csak a változók nevét tartalmazzák.
A 14. fejezet ugyanezt a hookot bővíti a beírt szövegben felismerhető titokformátumokkal.

Bemenet: a Claude Code JSON-ja a szabványos bemeneten.
Kimenet: semmi (nincs kifogás) vagy {"hookSpecificOutput": {"permissionDecision": "deny", ...}}.
"""

import json
import re
import sys

KORNYEZETI_FAJL = re.compile(r"(^|/)\.env(\.[^/]*)?$")
MINTA_FAJL = re.compile(r"\.example$")


def dontes(adat: dict) -> str | None:
    """A tiltás oka, vagy None, ha a hooknak nincs kifogása."""
    bemenet = adat.get("tool_input") or {}
    fajl = str(bemenet.get("file_path", "")).replace("\\", "/")
    if KORNYEZETI_FAJL.search(fajl) and not MINTA_FAJL.search(fajl):
        return (
            f"Titokvédelem: a(z) {fajl} valódi környezeti fájl, az ágens nem írja. "
            "A titkokat ember viszi fel; a mintafájlba (.env.example) csak a változó neve kerül."
        )
    return None


def main() -> int:
    try:
        adat = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # érthetetlen bemenetnél nem akadályozunk; a tiltó szabály ettől még véd
    ok = dontes(adat)
    if ok:
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": ok,
                }
            },
            sys.stdout,
            ensure_ascii=False,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
