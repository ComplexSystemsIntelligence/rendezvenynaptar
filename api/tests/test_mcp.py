"""SPEC 002, REQ-120…121: csak olvasó MCP-szerver a nyilvános rendezvényekhez."""

import asyncio
import json

from app.mcp_szerver import szerver


def _hiv(nev, **arg):
    eredmeny = asyncio.run(szerver.call_tool(nev, arg))
    return eredmeny.structured_content, json.dumps(eredmeny.model_dump(mode="json"), ensure_ascii=False)


def test_req120_eszkozok_csak_olvasok():
    eszkozok = asyncio.run(szerver.list_tools())
    nevek = {e.name: e for e in eszkozok}
    assert set(nevek) == {"rendezvenyek_keresese", "rendezveny_reszletei"}
    assert all(e.annotations.read_only_hint for e in eszkozok)


def test_ac121a_kereses_szemelyes_adat_nelkul(sz, rendezveny):
    rendezveny(
        "jovahagyott",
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
        "jovahagyott",
        lathatosag="egyetemi",
        kezdes="2027-01-10T10:00:00+01:00",
        befejezes="2027-01-10T12:00:00+01:00",
    )
    rendezveny(kezdes="2027-01-11T10:00:00+01:00", befejezes="2027-01-11T12:00:00+01:00")
    adat, _ = _hiv("rendezvenyek_keresese", napok=366)
    assert adat["result"] == []


def test_reszletek_es_ismeretlen_azonosito(sz, rendezveny):
    rid = rendezveny("jovahagyott", kezdes="2027-01-10T10:00:00+01:00", befejezes="2027-01-10T12:00:00+01:00")
    adat, _ = _hiv("rendezveny_reszletei", rendezveny_id=rid)
    assert adat["result"]["id"] == rid
    adat, _ = _hiv("rendezveny_reszletei", rendezveny_id=9999)
    assert adat["result"] is None
