#!/usr/bin/env python3
"""Stop-hook: a „kész” állítás futtatható ellenőrzéshez kötése (4. fejezet).

Amikor az ágens befejezné a körét, és a munkakönyvtárban változás van, lefuttatja a megváltozott
részhez tartozó gyors ellenőrzéseket. Ha valami bukik, 2-es kóddal tér vissza: a Claude Code ilyenkor
nem engedi megállni, és a hibaüzenetet visszaadja az ágensnek, amely folytatja a munkát.

A 4. fejezet végén még nincs alkalmazáskód, ezért egyetlen lépés van: ha a .claude/ mappa vagy a
.mcp.json változott, érvényesek-e a beállítási fájlok, és zöldek-e a hookok saját tesztjei.
A későbbi fejezetek ugyanide veszik fel a saját gyors körüket (9.: api/, 10.: web/, 13.: részletesen).

Végtelen ciklus ellen: ha a Claude Code már egy Stop-hook miatt folytatja (stop_hook_active), nem blokkol.
Kikapcsolás egy munkamenetre: KESZ_HOOK=ki.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

GYOKER = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
PY = sys.executable or "python3"

# Melyik változás milyen gyors ellenőrzést kíván: (útvonal-előtag, [(név, parancs, munkakönyvtár)]).
LEPESEK = [
    (
        (".claude/", ".mcp.json"),
        [
            ("beállítási fájlok", [PY, "-m", "json.tool", ".claude/settings.json"], "."),
            ("hookok tesztjei", [PY, "-m", "unittest", "discover", "-s", ".claude/hooks", "-p", "test_*.py"], "."),
        ],
    ),
]


def valtozott_utvonalak() -> list[str]:
    ki = subprocess.run(  # noqa: S603 – rögzített parancs, felhasználói bemenet nélkül
        ["git", "status", "--porcelain", "--untracked-files=all"],  # noqa: S607
        cwd=GYOKER,
        capture_output=True,
        text=True,
        check=False,
    )
    return [sor[3:].strip().strip('"') for sor in ki.stdout.splitlines() if len(sor) > 3]


def esedekes_lepesek(utvonalak: list[str]) -> list[tuple[str, list[str], str]]:
    lepesek = []
    for elotagok, csoport in LEPESEK:
        if any(u.startswith(elotagok) for u in utvonalak):
            lepesek.extend(csoport)
    return lepesek


def main() -> int:
    try:
        adat = json.load(sys.stdin)
    except json.JSONDecodeError:
        adat = {}
    if adat.get("stop_hook_active") or os.environ.get("KESZ_HOOK") == "ki":
        return 0
    hibak = []
    for nev, parancs, hol in esedekes_lepesek(valtozott_utvonalak()):
        try:
            ki = subprocess.run(  # noqa: S603 – a LEPESEK rögzített parancsai
                parancs, cwd=GYOKER / hol, capture_output=True, text=True, timeout=300, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as e:
            hibak.append(f"{nev}: nem futott le ({type(e).__name__})")
            continue
        if ki.returncode != 0:
            vege = "\n".join((ki.stdout + ki.stderr).strip().splitlines()[-25:])
            hibak.append(f"{nev} ({' '.join(parancs[1:])}) bukott:\n{vege}")
    if not hibak:
        return 0
    print(
        "A munka még nem kész – a gyors ellenőrzések nem zöldek. "
        "Javítsd a hibát; a teszteket ne gyengítsd.\n\n" + "\n\n".join(hibak),
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
