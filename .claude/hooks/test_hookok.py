"""A projekt hookjainak tesztjei (4. fejezet).

A hookot úgy indítjuk, ahogy a Claude Code: külön folyamatként, JSON-nal a szabványos bemenetén,
és a kilépési kódot meg a kimenetet vizsgáljuk. Futtatás a tároló gyökeréből:
    python3 -m unittest discover -s .claude/hooks -p "test_*.py"
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKOK = Path(__file__).resolve().parent


def futtat(hook: str, adat, kornyezet: dict | None = None) -> subprocess.CompletedProcess:
    bemenet = adat if isinstance(adat, str) else json.dumps(adat)
    env = dict(os.environ, **(kornyezet or {}))
    return subprocess.run(
        [sys.executable, str(HOOKOK / hook)], input=bemenet, capture_output=True, text=True, env=env, check=False
    )


def szerkesztes(fajl: str, eszkoz: str = "Edit") -> dict:
    return {"hook_event_name": "PreToolUse", "tool_name": eszkoz,
            "tool_input": {"file_path": fajl, "old_string": "a", "new_string": "b"}}


class Titokvedelem(unittest.TestCase):
    def test_env_fajl_tiltott(self):
        for fajl in (".env", "/workspaces/rendezvenynaptar/.env", ".env.eles", "C:\\projekt\\.env"):
            ki = futtat("titokvedelem.py", szerkesztes(fajl, "Write"))
            self.assertEqual(ki.returncode, 0, fajl)
            dontes = json.loads(ki.stdout)["hookSpecificOutput"]
            self.assertEqual(dontes["permissionDecision"], "deny", fajl)
            self.assertIn("Titokvédelem", dontes["permissionDecisionReason"])

    def test_mintafajl_es_mas_fajl_engedett(self):
        for fajl in (".env.example", "docs/alapelvek.md", "README.md", "kornyezet.md"):
            ki = futtat("titokvedelem.py", szerkesztes(fajl))
            self.assertEqual((ki.returncode, ki.stdout), (0, ""), fajl)

    def test_ertelmetlen_bemenet_nem_akadalyoz(self):
        ki = futtat("titokvedelem.py", "nem JSON")
        self.assertEqual((ki.returncode, ki.stdout), (0, ""))


class Formazas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.gyoker = Path(self.tmp.name)
        (self.gyoker / ".claude").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def futtat_itt(self, rel: str, tartalom: str) -> subprocess.CompletedProcess:
        ut = self.gyoker / rel
        ut.write_text(tartalom, encoding="utf-8")
        adat = {"hook_event_name": "PostToolUse", "tool_name": "Write", "tool_input": {"file_path": str(ut)}}
        return futtat("formazas.py", adat, {"CLAUDE_PROJECT_DIR": str(self.gyoker)})

    def test_hibas_beallitas_2_es_koddal_jelez(self):
        ki = self.futtat_itt(".claude/settings.json", '{"permissions": {"allow": [],}}')
        self.assertEqual(ki.returncode, 2)
        self.assertIn("nem érvényes JSON", ki.stderr)

    def test_ervenyes_beallitas_rendben(self):
        ki = self.futtat_itt(".mcp.json", '{"mcpServers": {}}')
        self.assertEqual(ki.returncode, 0)

    def test_mas_fajl_nem_akadalyoz(self):
        ki = self.futtat_itt("jegyzet.md", "# Jegyzet\n")
        self.assertEqual(ki.returncode, 0)


class Kesz(unittest.TestCase):
    def test_folytatas_kozben_nem_blokkol(self):
        ki = futtat("kesz.py", {"hook_event_name": "Stop", "stop_hook_active": True})
        self.assertEqual(ki.returncode, 0)

    def test_kikapcsolhato(self):
        ki = futtat("kesz.py", {"hook_event_name": "Stop"}, {"KESZ_HOOK": "ki"})
        self.assertEqual(ki.returncode, 0)

    def test_valtozatlan_munkakonyvtarban_nem_blokkol(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            ki = futtat("kesz.py", {"hook_event_name": "Stop"}, {"CLAUDE_PROJECT_DIR": tmp})
            self.assertEqual(ki.returncode, 0)

    def test_hibas_beallitasnal_blokkol(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            (Path(tmp) / ".claude").mkdir()
            (Path(tmp) / ".claude" / "settings.json").write_text("{ hibás", encoding="utf-8")
            ki = futtat("kesz.py", {"hook_event_name": "Stop"}, {"CLAUDE_PROJECT_DIR": tmp})
            self.assertEqual(ki.returncode, 2)
            self.assertIn("beállítási fájlok", ki.stderr)


if __name__ == "__main__":
    unittest.main()
