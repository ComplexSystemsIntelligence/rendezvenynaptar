"""A Claude Code projekt-hookjai (.claude/hooks): a tesztvédelem és a „kész” ellenőrzése (12. modul).

A hookok maguk is kódok – ha hibásak, csendben semmit sem védenek. Ezért tesztjük őket: a valódi
indítási módban, a szabványos bemeneten kapott JSON-nal, külön folyamatként."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.db_nelkul
HOOKOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks"


def futtat(hook: str, adat: dict, **env) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HOOKOK / hook)],
        input=json.dumps(adat),
        capture_output=True,
        text=True,
        timeout=60,
        env={"PATH": "/usr/bin:/bin", **env},
        check=False,
    )


def edit(fajl: str, regi: str, uj: str) -> dict:
    return {"tool_name": "Edit", "tool_input": {"file_path": fajl, "old_string": regi, "new_string": uj}}


def kerdez(ki: subprocess.CompletedProcess) -> str | None:
    if not ki.stdout.strip():
        return None
    d = json.loads(ki.stdout)["hookSpecificOutput"]
    assert d["permissionDecision"] == "ask"
    return d["permissionDecisionReason"]


def test_assert_torlese_tesztfajlban_emberi_dontes():
    ki = futtat(
        "tesztvedelem.py", edit("api/tests/test_x.py", "assert a == 1\nassert b == 2\n", "assert a == 1\n")
    )
    assert ki.returncode == 0
    assert "(előtte 2, utána 1)" in kerdez(ki)


def test_kihagyas_bevezetese_emberi_dontes():
    ki = futtat(
        "tesztvedelem.py", edit("web/src/teszt/a.test.tsx", 'it("x", () => {', 'it.skip("x", () => {')
    )
    assert "kihagyást" in kerdez(ki)
    ki = futtat(
        "tesztvedelem.py", edit("api/tests/test_x.py", "def test_x():", "@pytest.mark.xfail\ndef test_x():")
    )
    assert "kihagyást" in kerdez(ki)


def test_uj_ellenorzes_vagy_atfogalmazas_szabad():
    assert (
        kerdez(
            futtat("tesztvedelem.py", edit("api/tests/test_x.py", "assert a == 1", "assert a == 1\nassert b"))
        )
        is None
    )
    assert (
        kerdez(futtat("tesztvedelem.py", edit("api/tests/test_x.py", "assert a==1", "assert a == 1"))) is None
    )


def test_nem_tesztfajl_szabadon_modosithato():
    assert kerdez(futtat("tesztvedelem.py", edit("api/app/service.py", "assert x\n", ""))) is None


def test_write_a_lemezen_levo_tartalomhoz_hasonlit(tmp_path):
    f = tmp_path / "web" / "e2e" / "a.spec.ts"
    f.parent.mkdir(parents=True)
    f.write_text("expect(a).toBe(1);\nexpect(b).toBe(2);\n")
    adat = {
        "tool_name": "Write",
        "cwd": str(tmp_path),
        "tool_input": {"file_path": "web/e2e/a.spec.ts", "content": "// üres\n"},
    }
    assert "(előtte 2, utána 0)" in kerdez(futtat("tesztvedelem.py", adat))


def test_multiedit_osszesitve_szamol():
    adat = {
        "tool_name": "MultiEdit",
        "tool_input": {
            "file_path": "api/tests/test_x.py",
            "edits": [
                {"old_string": "assert a", "new_string": ""},
                {"old_string": "x = 1", "new_string": "assert c"},
            ],
        },
    }
    assert kerdez(futtat("tesztvedelem.py", adat)) is None, "egy törölt és egy új ellenőrzés: nem csökken"


def test_ertelmezhetetlen_bemenet_nem_akadalyoz():
    ki = subprocess.run(
        [sys.executable, str(HOOKOK / "tesztvedelem.py")],
        input="nem json",
        capture_output=True,
        text=True,
        check=False,
    )
    assert ki.returncode == 0 and ki.stdout == ""


def test_kesz_hook_nem_blokkol_ha_mar_hook_miatt_folytat():
    """Végtelen ciklus ellen: stop_hook_active esetén mindig 0."""
    ki = futtat("kesz.py", {"stop_hook_active": True}, CLAUDE_PROJECT_DIR="/nincs/ilyen")
    assert ki.returncode == 0


def test_kesz_hook_bukasnal_2_es_kod_es_uzenet(tmp_path):
    """Egy ideiglenes tárolóban hibás Python-fájl az api/ alatt: a ruff bukik, a hook 2-vel tér vissza."""
    (tmp_path / "api").mkdir()
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "api" / "hibas.py").write_text("import os\n")  # F401: nem használt import
    (tmp_path / "api" / "pyproject.toml").write_text(
        '[project]\nname="x"\nversion="0"\n[tool.ruff.lint]\nselect=["F"]\n'
    )
    env = {
        "CLAUDE_PROJECT_DIR": str(tmp_path),
        "PATH": f"{Path(sys.executable).parent}:/usr/local/bin:/usr/bin:/bin",
    }
    ki = subprocess.run(
        [sys.executable, str(HOOKOK / "kesz.py")],
        input="{}",
        capture_output=True,
        text=True,
        env=env,
        timeout=300,
        check=False,
    )
    assert ki.returncode == 2, ki.stderr
    assert "ruff" in ki.stderr and "nem kész" in ki.stderr


# --- titokvédelem (13. modul, REQ-502, AC-502a) -------------------------------------------------------

# A tesztben a titokformátumokat darabokból építjük fel, hogy maga a tesztfájl ne tartalmazzon titkot
# (különben a saját hookunk és a titokkereső is megállítaná).
KULCS = "-----BEGIN " + "PRIVATE KEY-----"
ANTHROPIC = "sk-" + "ant-" + "a" * 30
GITHUB = "gh" + "p_" + "A" * 36


def tilt(ki: subprocess.CompletedProcess) -> str | None:
    if not ki.stdout.strip():
        return None
    d = json.loads(ki.stdout)["hookSpecificOutput"]
    assert d["permissionDecision"] == "deny"
    return d["permissionDecisionReason"]


@pytest.mark.parametrize(
    ("szoveg", "fajta"),
    [(KULCS, "privát kulcs"), (ANTHROPIC, "Anthropic API-kulcs"), (GITHUB, "GitHub-token")],
)
def test_titokvedelem_megtagadja_a_titkot_es_nem_idezi(szoveg, fajta):
    """A titoknak látszó értéket nem írhatja be az ágens; az indoklás a fajtát mondja, az értéket nem."""
    ok = tilt(futtat("titokvedelem.py", edit("api/app/config.py", "", f'KULCS = "{szoveg}"')))
    assert ok and fajta in ok and szoveg not in ok


@pytest.mark.parametrize("fajl", [".env", "api/.env", ".env.eles"])
def test_titokvedelem_valodi_kornyezeti_fajlt_nem_ir(fajl):
    adat = {"tool_name": "Write", "tool_input": {"file_path": fajl, "content": "SECRET_KEY=x"}}
    assert "valódi környezeti fájl" in tilt(futtat("titokvedelem.py", adat))


def test_titokvedelem_engedi_a_mintafajlt_es_a_kozonseges_kodot():
    adat = {
        "tool_name": "Write",
        "tool_input": {"file_path": ".env.eles.example", "content": "SECRET_KEY=\n"},
    }
    assert tilt(futtat("titokvedelem.py", adat)) is None
    multi = {
        "tool_name": "MultiEdit",
        "tool_input": {"file_path": "a.py", "edits": [{"old_string": "", "new_string": "x = 1"}]},
    }
    assert tilt(futtat("titokvedelem.py", multi)) is None
    assert futtat("titokvedelem.py", {}).stdout == ""


def test_titokvedelem_ertelmezhetetlen_bemenetnel_nem_akadalyoz():
    ki = subprocess.run(
        [sys.executable, str(HOOKOK / "titokvedelem.py")],
        input="nem json",
        capture_output=True,
        text=True,
        check=False,
    )
    assert ki.returncode == 0 and ki.stdout == ""
