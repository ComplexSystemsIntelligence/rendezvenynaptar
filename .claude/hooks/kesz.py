#!/usr/bin/env python3
"""Stop-hook: a „kész” állítás futtatható ellenőrzéshez kötése (13. modul).

Amikor az ágens befejezné a munkát, és a munkakönyvtárban változás van, lefuttatja a gyors ellenőrzéseket
(ruff és az adatbázis nélküli tesztek az api/ alatt; típusellenőrzés és Vitest a web/ alatt). Ha valami
bukik, 2-es kóddal tér vissza: a Claude Code ilyenkor nem áll meg, hanem a hibaüzenettel folytatja.
A teljes tesztkészlet (adatbázissal, végponttól végpontig) a CI dolga – a hook gyors maradjon.

Végtelen ciklus ellen: ha a Claude Code már egy Stop-hook miatt folytatja (stop_hook_active), nem blokkol.
Kikapcsolás egy munkamenetre: KESZ_HOOK=ki.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

GYOKER = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
LEPESEK = {
    "api/": [
        ("ruff", ["uv", "run", "ruff", "check", "."], "api"),
        ("adatbázis nélküli tesztek", ["uv", "run", "pytest", "-q", "-x", "-m", "db_nelkul"], "api"),
    ],
    "web/": [
        ("típusellenőrzés", ["pnpm", "exec", "tsc", "-b"], "web"),
        ("Vitest", ["pnpm", "exec", "vitest", "run"], "web"),
    ],
}


def valtozott_mappak() -> set[str]:
    # a ruff S603/S607 itt téves: rögzített parancslista, felhasználói bemenet nélkül
    ki = subprocess.run(  # noqa: S603
        ["git", "status", "--porcelain"],  # noqa: S607
        cwd=GYOKER,
        capture_output=True,
        text=True,
        check=False,
    )
    return {m for sor in ki.stdout.splitlines() for m in LEPESEK if sor[3:].startswith(m)}


def main() -> int:
    try:
        adat = json.load(sys.stdin)
    except json.JSONDecodeError:
        adat = {}
    if adat.get("stop_hook_active") or os.environ.get("KESZ_HOOK") == "ki":
        return 0
    hibak = []
    for mappa in sorted(valtozott_mappak()):
        for nev, parancs, hol in LEPESEK[mappa]:
            try:
                ki = subprocess.run(  # noqa: S603 – a LEPESEK rögzített parancsai
                    parancs, cwd=GYOKER / hol, capture_output=True, text=True, timeout=300, check=False
                )
            except (OSError, subprocess.TimeoutExpired) as e:
                hibak.append(f"{nev}: nem futott le ({type(e).__name__})")
                continue
            if ki.returncode != 0:
                vege = "\n".join((ki.stdout + ki.stderr).strip().splitlines()[-25:])
                hibak.append(f"{nev} ({' '.join(parancs)}) bukott:\n{vege}")
    if not hibak:
        return 0
    print(
        "A munka még nem kész – a gyors ellenőrzések nem zöldek. "
        "Javítsd a hibát, a teszteket ne gyengítsd.\n\n" + "\n\n".join(hibak),
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
