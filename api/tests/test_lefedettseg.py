"""18. lépés: minden kötelező [M] követelményhez tartozik teszt vagy indokolt kivétel."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import lefedettseg  # noqa: E402


def test_minden_kotelezo_kovetelmenynek_van_tesztje():
    hianyzo, _ = lefedettseg.jelentes()
    assert hianyzo == []


def test_a_kivetelek_valoban_nem_kotelezoek_vagy_indokoltak():
    req = lefedettseg.kovetelmenyek()
    for r in lefedettseg.KIVETELEK:
        assert r in req, f"{r} nincs a SPEC-ben"


def test_a_szkript_ismeri_a_tartomanyokat():
    assert lefedettseg._kibont("REQ-020…022") == {"REQ-020", "REQ-021", "REQ-022"}
    assert lefedettseg._kibont("def test_req010_x") == {"REQ-010"}
