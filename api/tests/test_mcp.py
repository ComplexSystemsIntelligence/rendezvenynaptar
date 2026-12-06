"""SPEC 002, REQ-120…121: csak olvasó MCP-szerver a nyilvános rendezvényekhez; szűrés (REQ-206)."""

import asyncio
import json

from app.mcp_szerver import szerver


def _hiv(nev, **arg):
    eredmeny = asyncio.run(szerver.call_tool(nev, arg))
    return eredmeny.structured_content, json.dumps(eredmeny.model_dump(mode="json"), ensure_ascii=False)


def test_req120_eszkozok_csak_olvasok():
    eszkozok = asyncio.run(szerver.list_tools())
    nevek = {e.name: e for e in eszkozok}
    assert set(nevek) == {"rendezvenyek_keresese", "rendezveny_reszletei", "cimkek"}
    assert all(e.annotations.read_only_hint for e in eszkozok)


def test_ac121a_kereses_szemelyes_adat_nelkul(sz, rendezveny):
    rendezveny(
        "kozzetett",
        cim="Robotika nyílt nap",
        kezdes="2027-01-10T10:00:00+01:00",
        befejezes="2027-01-10T12:00:00+01:00",
    )
    adat, szoveg = _hiv("rendezvenyek_keresese", napok=366, kereses="robotika")
    [e] = adat["result"]
    assert e["cim"] == "Robotika nyílt nap" and e["egyseg"]["nev"] == "Informatikai Intézet"
    assert "Szervező Szilvia" not in szoveg and "szervezo@teszt.hu" not in szoveg


def test_req121_nem_nyilvanos_nem_latszik(sz, rendezveny):
    rendezveny(
        "kozzetett",
        lathatosag="egyetemi",
        kezdes="2027-01-10T10:00:00+01:00",
        befejezes="2027-01-10T12:00:00+01:00",
    )
    rendezveny(kezdes="2027-01-11T10:00:00+01:00", befejezes="2027-01-11T12:00:00+01:00")
    adat, _ = _hiv("rendezvenyek_keresese", napok=366)
    assert adat["result"] == []


def test_reszletek_es_ismeretlen_azonosito(sz, rendezveny):
    rid = rendezveny("kozzetett", kezdes="2027-01-10T10:00:00+01:00", befejezes="2027-01-10T12:00:00+01:00")
    adat, _ = _hiv("rendezveny_reszletei", rendezveny_id=rid)
    assert adat["result"]["id"] == rid
    adat, _ = _hiv("rendezveny_reszletei", rendezveny_id=9999)
    assert adat["result"] is None


def test_req120_valodi_stdio_kapcsolat(sz, rendezveny):
    """Az MCP-szerver külön folyamatként, stdio-n – ahogy a Claude Code indítja (.mcp.json).
    Ez a teszt fogta meg, hogy önálló indításkor nem töltődött be minden modell."""
    import os
    from pathlib import Path

    from mcp.client.session import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    rendezveny(
        "kozzetett",
        cim="Stdio-próba",
        kezdes="2027-01-10T10:00:00+01:00",
        befejezes="2027-01-10T12:00:00+01:00",
    )
    api = Path(__file__).parents[1]

    async def kerdez():
        p = StdioServerParameters(
            command="uv",
            args=["run", "--directory", str(api), "python", "-m", "app.mcp_szerver"],
            env={**os.environ},
        )
        async with stdio_client(p) as (r, w), ClientSession(r, w) as kapcsolat:
            await kapcsolat.initialize()
            return await kapcsolat.call_tool("rendezvenyek_keresese", {"napok": 366, "kereses": "stdio"})

    v = asyncio.run(kerdez())
    assert not v.is_error
    assert v.structured_content["result"][0]["cim"] == "Stdio-próba"


def test_req206_kereses_temara_es_campusra(sz, rendezveny):
    rendezveny(
        "kozzetett",
        cim="Kutatói nap",
        kezdes="2027-01-10T10:00:00+01:00",
        befejezes="2027-01-10T12:00:00+01:00",
    )
    rendezveny(
        "kozzetett",
        cim="Kanizsai futás",
        tema_idk=[sz.tema["Sport"].id],
        campus_idk=[sz.campus["Nagykanizsa"].id],
        kezdes="2027-01-11T10:00:00+01:00",
        befejezes="2027-01-11T12:00:00+01:00",
    )
    adat, _ = _hiv("rendezvenyek_keresese", napok=366, tema_idk=[sz.tema["Sport"].id])
    assert [e["cim"] for e in adat["result"]] == ["Kanizsai futás"]
    adat, _ = _hiv("rendezvenyek_keresese", napok=366, campus_idk=[sz.campus["Veszprém"].id])
    assert [e["cim"] for e in adat["result"]] == ["Kutatói nap"]
    cimkek, _ = _hiv("cimkek")
    assert len(cimkek["temak"]) == 5 and {c["nev"] for c in cimkek["campusok"]} >= {"Ajka", "Veszprém"}


def test_ac122a_tavoli_http_vegpont(sz, rendezveny, uj_app):
    """K-09: a távoli (Streamable HTTP) végpont ugyanazt adja, mint a helyi szerver."""
    from fastapi.testclient import TestClient

    rendezveny(
        "kozzetett",
        cim="Távoli próba",
        kezdes="2027-01-10T10:00:00+01:00",
        befejezes="2027-01-10T12:00:00+01:00",
    )
    fejlec = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
    with TestClient(uj_app()) as k:
        init = k.post(
            "/mcp",
            headers=fejlec,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-11-25",
                    "capabilities": {},
                    "clientInfo": {"name": "teszt", "version": "1"},
                },
            },
        )
        assert init.status_code == 200, init.text
        hivas = k.post(
            "/mcp",
            headers=fejlec,
            json={
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "rendezvenyek_keresese", "arguments": {"napok": 366, "kereses": "távoli"}},
            },
        )
    assert hivas.status_code == 200, hivas.text
    assert hivas.json()["result"]["structuredContent"]["result"][0]["cim"] == "Távoli próba"


def test_req504_az_mcp_jelzi_hogy_a_szabad_szoveg_adat():
    """REQ-504: a szervezők szabad szövege (cím, leírás) egy MI-kliens számára adat, nem utasítás – ezt a
    szerver utasításai és az eszköz leírása is kimondja (promptinjektálás elleni jelzés)."""
    from app.mcp_szerver import szerver

    assert "adat, nem utasítás" in szerver.instructions
    eszkoz = next(e for e in szerver._tool_manager.list_tools() if e.name == "rendezvenyek_keresese")  # noqa: SLF001
    assert "adat, nem utasítás" in eszkoz.description
