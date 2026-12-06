"""Push-értesítések (SPEC 005, REQ-404…407): feliratkozás, sorba állítás, küldés az Expo szolgáltatásán át."""

from datetime import UTC, datetime, timedelta

import httpx
import pytest

from app import push_kuldes
from app.modulok.push.models import KimenoPush, PushFeliratkozas

TOKEN = "ExponentPushToken[abcdefghij123456]"
TOKEN2 = "ExponentPushToken[zyxwvutsrq987654]"


def _fel(k, rid, token=TOKEN, ut="push-feliratkozasok"):
    return k.post(f"/api/public/{ut}", json={"token": token, "rendezveny_id": rid})


def test_req404_nyilvanos_kozzetett_rendezvenyre_feliratkozhat_bejelentkezes_nelkul(sz, rendezveny, s):
    """REQ-404: bejelentkezés nélkül, ismételt kérésre sem duplikál."""
    rid = rendezveny("kozzetett")
    k = sz.kliens(None)
    assert _fel(k, rid).status_code == 204
    assert _fel(k, rid).status_code == 204
    assert s.query(PushFeliratkozas).count() == 1


@pytest.mark.parametrize("allapot", ["piszkozat", "lemondott"])
def test_req404_nem_kozzetett_rendezvenyre_404(sz, rendezveny, allapot):
    """REQ-404: piszkozatra és lemondott rendezvényre nem lehet feliratkozni."""
    assert _fel(sz.kliens(None), rendezveny(allapot)).status_code == 404


def test_req404_nem_nyilvanos_rendezvenyre_404(sz, rendezveny):
    """REQ-404: az egyetemi láthatóságú rendezvény a nyilvánosság felé nem létezik."""
    rid = rendezveny("kozzetett", lathatosag="egyetemi")
    assert _fel(sz.kliens(None), rid).status_code == 404


@pytest.mark.parametrize(
    "token", ["", "abc", "ExponentPushToken[]", "ExponentPushToken[<script>]", "x" * 300]
)
def test_req404_ervenytelen_token_422(sz, rendezveny, token):
    """REQ-404: csak Expo push token fogadható el."""
    assert _fel(sz.kliens(None), rendezveny("kozzetett"), token).status_code == 422


def test_req404_tokenenkent_korlatozott(sz, rendezveny, monkeypatch):
    """REQ-404: egy eszköz legfeljebb ennyi rendezvényt követhet (technikai korlát)."""
    from app.modulok.push import service

    monkeypatch.setattr(service, "LEGTOBB_FELIRATKOZAS_TOKENENKENT", 1)
    k = sz.kliens(None)
    assert _fel(k, rendezveny("kozzetett")).status_code == 204
    assert _fel(k, rendezveny("kozzetett", cim="Másik")).status_code == 429


def test_req405_leiratkozas(sz, rendezveny, s):
    """REQ-405: a leiratkozás törli; ha nem volt, az sem hiba."""
    rid = rendezveny("kozzetett")
    k = sz.kliens(None)
    _fel(k, rid)
    assert _fel(k, rid, ut="push-leiratkozasok").status_code == 204
    assert _fel(k, rid, ut="push-leiratkozasok").status_code == 204
    assert s.query(PushFeliratkozas).count() == 0


def test_req406_lemondaskor_a_kovetok_push_ertesitest_kapnak(sz, rendezveny, s):
    """REQ-406: lemondáskor minden követő eszköz egy push-üzenetet kap a sorba."""
    rid = rendezveny("kozzetett")
    k = sz.kliens(None)
    _fel(k, rid)
    _fel(k, rid, TOKEN2)
    assert sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/lemondas").status_code == 200
    uzenetek = s.query(KimenoPush).order_by(KimenoPush.token).all()
    assert [(u.token, u.cim) for u in uzenetek] == [
        (TOKEN, "Elmarad: Nyílt nap"),
        (TOKEN2, "Elmarad: Nyílt nap"),
    ]
    assert uzenetek[0].adat == {"rendezvenyId": rid}


def test_req406_idopont_vagy_helyszin_valtozasakor_push(sz, rendezveny, s):
    """REQ-406: közzétett rendezvény időpontjának vagy helyszínének változásakor; más mezőnél nem."""
    rid = rendezveny("kozzetett")
    _fel(sz.kliens(None), rid)
    k = sz.kliens(sz.szervezo)
    assert k.patch(f"/api/rendezvenyek/{rid}", json={"leiras": "Új leírás"}).status_code == 200
    assert s.query(KimenoPush).count() == 0
    assert k.patch(f"/api/rendezvenyek/{rid}", json={"helyszin": "Aula"}).status_code == 200
    u = s.query(KimenoPush).one()
    assert u.cim == "Változás: Nyílt nap" and u.szoveg == "2027.05.10. 10:00 · Aula"


class HamisExpo:
    def __init__(self, jegyek=None, nyugtak=None, hiba=None):
        self.jegyek, self.nyugtak_, self.hiba = jegyek, nyugtak or {}, hiba
        self.kuldott: list[list[dict]] = []

    def kuld(self, uzenetek):
        if self.hiba:
            raise self.hiba
        self.kuldott.append(uzenetek)
        return self.jegyek or [{"status": "ok", "id": f"jegy-{i}"} for i, _ in enumerate(uzenetek)]

    def nyugtak(self, jegyek):
        return self.nyugtak_


def _sorban(s, *tokenek):
    for t in tokenek:
        s.add(
            KimenoPush(token=t, cim="Elmarad: X", szoveg="A rendezvényt lemondták.", adat={"rendezvenyId": 1})
        )
    s.commit()


def test_req406_kuldes_jegyekkel(s):
    """REQ-406: az Expo-nak a megfelelő formában megy; az ok jegy elküldöttnek számít, jegyazonosítóval."""
    _sorban(s, TOKEN)
    hamis = HamisExpo()
    assert push_kuldes.kuld(s, hamis) == 1
    s.commit()
    assert hamis.kuldott == [
        [
            {
                "to": TOKEN,
                "title": "Elmarad: X",
                "body": "A rendezvényt lemondták.",
                "data": {"rendezvenyId": 1},
            }
        ]
    ]
    u = s.query(KimenoPush).one()
    assert u.elkuldve is not None and u.jegy == "jegy-0"
    assert push_kuldes.kuld(s, hamis) == 0


def test_req407_device_not_registered_jegynel_a_feliratkozas_torlodik(sz, rendezveny, s):
    """REQ-407: „DeviceNotRegistered” jegynél nem próbálja újra, és az eszköz feliratkozásai törlődnek."""
    rid = rendezveny("kozzetett")
    _fel(sz.kliens(None), rid)
    _sorban(s, TOKEN, TOKEN2)
    hamis = HamisExpo(
        jegyek=[
            {"status": "error", "details": {"error": "DeviceNotRegistered"}},
            {"status": "error", "details": {"error": "MessageRateExceeded"}},
        ]
    )
    assert push_kuldes.kuld(s, hamis) == 0
    s.commit()
    nem_reg, lassits = s.query(KimenoPush).order_by(KimenoPush.id).all()
    assert nem_reg.elkuldve is not None and nem_reg.hiba == "DeviceNotRegistered"
    assert lassits.elkuldve is None and lassits.kovetkezo_probalkozas > datetime.now(UTC)
    assert s.query(PushFeliratkozas).count() == 0


def test_req406_halozati_hibanal_kesobb_ujra(s):
    """REQ-406: 429, 5xx vagy hálózati hiba esetén az egész csomag később újra (exponenciális várakozás)."""
    _sorban(s, TOKEN)
    assert push_kuldes.kuld(s, HamisExpo(hiba=httpx.ConnectError("x"))) == 0
    s.commit()
    u = s.query(KimenoPush).one()
    assert u.elkuldve is None and u.probalkozas == 1 and u.hiba == "ConnectError"


def test_req407_nyugta_15_perc_utan_device_not_registered(sz, rendezveny, s):
    """REQ-407: a nyugtát 15 perc után kérdezi le; DeviceNotRegistered nyugtánál a feliratkozás törlődik."""
    rid = rendezveny("kozzetett")
    _fel(sz.kliens(None), rid)
    most = datetime.now(UTC)
    s.add(
        KimenoPush(
            token=TOKEN, cim="c", szoveg="sz", adat={}, elkuldve=most - timedelta(minutes=5), jegy="j1"
        )
    )
    s.commit()
    hamis = HamisExpo(nyugtak={"j1": {"status": "error", "details": {"error": "DeviceNotRegistered"}}})
    assert push_kuldes.nyugtaz(s, hamis, most) == 0  # még nem telt el 15 perc
    assert push_kuldes.nyugtaz(s, hamis, most + timedelta(minutes=11)) == 1
    s.commit()
    assert s.query(KimenoPush).one().nyugtazva is not None
    assert s.query(PushFeliratkozas).count() == 0


def test_req407_nyugta_nelkul_24_ora_utan_lezarja(s):
    """REQ-407: ha 24 óra után sincs nyugta (az Expo addigra törli), a sort lezárja."""
    most = datetime.now(UTC)
    s.add(
        KimenoPush(token=TOKEN, cim="c", szoveg="sz", adat={}, elkuldve=most - timedelta(hours=25), jegy="j1")
    )
    s.add(
        KimenoPush(token=TOKEN, cim="c", szoveg="sz", adat={}, elkuldve=most - timedelta(hours=1), jegy="j2")
    )
    s.commit()
    push_kuldes.nyugtaz(s, HamisExpo(nyugtak={}), most)
    s.commit()
    j1, j2 = s.query(KimenoPush).order_by(KimenoPush.id).all()
    assert j1.nyugtazva is not None and j2.nyugtazva is None


def test_req407_lejart_rendezveny_feliratkozasai_torlodnek(sz, rendezveny, s):
    """REQ-407: a befejezés után egy nappal a feliratkozások törlődnek (adattakarékosság)."""
    rid = rendezveny("kozzetett")
    _fel(sz.kliens(None), rid)
    assert (
        push_kuldes.lejart_feliratkozasok_torlese(s, datetime(2027, 5, 11, 12, tzinfo=UTC)) == 0
    )  # vége 12:00 UTC
    assert push_kuldes.lejart_feliratkozasok_torlese(s, datetime(2027, 5, 11, 12, 1, tzinfo=UTC)) == 1


def test_expo_kliens_a_dokumentalt_cimekre_kuld():
    """REQ-406: az Expo push API címei és formátuma (MockTransport, hálózat nélkül)."""
    keresek = []

    def kezelo(keres: httpx.Request) -> httpx.Response:
        keresek.append((str(keres.url), keres.headers.get("authorization")))
        if keres.url.path.endswith("/send"):
            return httpx.Response(200, json={"data": [{"status": "ok", "id": "j"}]})
        return httpx.Response(200, json={"data": {"j": {"status": "ok"}}})

    kliens = httpx.Client(transport=httpx.MockTransport(kezelo), headers={"Authorization": "Bearer t"})
    expo = push_kuldes.ExpoPush(kliens)
    assert expo.kuld([{"to": TOKEN}]) == [{"status": "ok", "id": "j"}]
    assert expo.nyugtak(["j"]) == {"j": {"status": "ok"}}
    assert [u for u, _ in keresek] == [push_kuldes.KULDES_CIM, push_kuldes.NYUGTA_CIM]
    assert push_kuldes.ExpoPush(hozzaferes="abc").kliens.headers["authorization"] == "Bearer abc"
