"""A specifikáció-jóváhagyás hookja (.claude/hooks/jovahagyas.py, 17. modul).

Ugyanúgy teszteljük, mint a 13. modul hookjait: külön folyamatként, a Claude Code által küldött JSON-nal."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.db_nelkul
HOOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "jovahagyas.py"
SPEC = "specs/007-pelda/SPEC.md"


def futtat(adat: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(adat),
        capture_output=True,
        text=True,
        timeout=60,
        env={"PATH": "/usr/bin:/bin"},
        check=False,
    )


def edit(fajl: str, regi: str, uj: str) -> dict:
    return {"tool_name": "Edit", "tool_input": {"file_path": fajl, "old_string": regi, "new_string": uj}}


def kerdez(ki: subprocess.CompletedProcess) -> str | None:
    assert ki.returncode == 0
    if not ki.stdout.strip():
        return None
    d = json.loads(ki.stdout)["hookSpecificOutput"]
    assert d["hookEventName"] == "PreToolUse"
    assert d["permissionDecision"] == "ask"
    return d["permissionDecisionReason"]


def test_jovahagyott_allapot_beallitasa_rakerdez():
    ok = kerdez(futtat(edit(SPEC, "Állapot: **tervezet**", "Állapot: **jóváhagyva (J1)** · Jóváhagyta: …")))
    assert ok is not None
    assert "csak ember" in ok


def test_teljes_fajl_irasa_jovahagyott_allapottal_rakerdez(tmp_path):
    spec = tmp_path / "specs" / "007-pelda" / "SPEC.md"
    spec.parent.mkdir(parents=True)
    spec.write_text("# SPEC 007\n\nÁllapot: **tervezet**\n", encoding="utf-8")
    adat = {
        "tool_name": "Write",
        "cwd": str(tmp_path),
        "tool_input": {"file_path": str(spec), "content": "# SPEC 007\n\nÁllapot: **jóváhagyva**\n"},
    }
    assert kerdez(futtat(adat)) is not None


def test_jovahagyott_spec_tartalmi_modositasa_nem_kerdez():
    regi = "Állapot: **jóváhagyva (J1)**\n- REQ-701 [M] A rendszer …"
    uj = "Állapot: **jóváhagyva (J1)**\n- REQ-701 [M] A rendszer … (pontosítva)"
    assert kerdez(futtat(edit(SPEC, regi, uj))) is None


def test_mas_fajl_nem_erintett():
    assert kerdez(futtat(edit("docs/adr/0010-pelda.md", "Állapot: javasolt", "Állapot: jóváhagyva"))) is None


def test_ertelmezhetetlen_bemenet_nem_akadalyoz():
    ki = subprocess.run(
        [sys.executable, str(HOOK)], input="nem json", capture_output=True, text=True, timeout=60, check=False
    )
    assert ki.returncode == 0
    assert ki.stdout == ""
