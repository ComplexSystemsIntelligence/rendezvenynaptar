#!/usr/bin/env python3
"""PreToolUse-hook (Edit|Write|MultiEdit): titok nem kerülhet a tárolóba (13. modul, docs/biztonsag.md).

Ha a beírt szöveg ismert titokformátumot tartalmaz (privát kulcs, felhőszolgáltatói vagy API-kulcs,
GitHub-token), vagy a fájl egy valódi környezeti fájl (.env, .env.eles), a hook megtagadja a műveletet.
A minta (.env.example, .env.eles.example) írható, ha nincs benne titok. A titkot nem idézi vissza az
indoklásban – csak a fajtáját nevezi meg –, hogy a napló se tartalmazza.

Bemenet: a Claude Code JSON-ja a szabványos bemeneten. Kimenet: semmi (engedi) vagy
{"hookSpecificOutput": {"permissionDecision": "deny", ...}}.
"""

import json
import re
import sys
from pathlib import PurePosixPath

MINTAK = {
    "privát kulcs": re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"),
    "AWS-hozzáférési kulcs": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "Anthropic API-kulcs": re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
    "GitHub-token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})"),
    "Slack-token": re.compile(r"\bxox[abpors]-[A-Za-z0-9-]{10,}"),
    "Google API-kulcs": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
}
KORNYEZETI_FAJL = re.compile(r"(^|/)\.env(\.[^/]*)?$")
MINTA_FAJL = re.compile(r"\.example$")


def szovegek(eszkoz: str, bemenet: dict) -> list[str]:
    if eszkoz == "Write":
        return [bemenet.get("content", "")]
    if eszkoz == "Edit":
        return [bemenet.get("new_string", "")]
    if eszkoz == "MultiEdit":
        return [e.get("new_string", "") for e in bemenet.get("edits", [])]
    return []


def dontes(adat: dict) -> str | None:
    bemenet = adat.get("tool_input") or {}
    fajl = str(PurePosixPath(bemenet.get("file_path", "").replace("\\", "/")))
    if KORNYEZETI_FAJL.search(fajl) and not MINTA_FAJL.search(fajl):
        return (
            f"Titokvédelem: a(z) {fajl} valódi környezeti fájl, az ágens nem írja. "
            "A titkokat ember viszi fel (helyben a .env-be, élesben a gép .env.eles fájljába); "
            "a mintafájlba csak a változó neve kerül."
        )
    talalt = sorted(
        {
            nev
            for szoveg in szovegek(adat.get("tool_name", ""), bemenet)
            for nev, m in MINTAK.items()
            if m.search(szoveg or "")
        }
    )
    if talalt:
        return (
            f"Titokvédelem: a(z) {fajl} módosítása titoknak látszó értéket tartalmaz ({', '.join(talalt)}). "
            "Titok nem kerülhet a tárolóba: környezeti változóból olvasd, a mintafájlba csak a nevét írd. "
            "Ha ez tesztadat, építsd fel futás közben (például darabokból), ne szó szerint."
        )
    return None


def main() -> int:
    try:
        adat = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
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
