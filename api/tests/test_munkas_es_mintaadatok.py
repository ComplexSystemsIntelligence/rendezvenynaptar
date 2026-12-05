"""A háttérfolyamat és a mintaadatok (REQ-090); a kódlefedettség mérése hívta fel rájuk a figyelmet."""

import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import db, mintaadatok, munkas
from app.modellek import KimenoErtesites, Rendezveny


def test_req090_smtp_kuldo_szabvanyos_levelet_ad_at(monkeypatch):
    elkuldott = []

    class HamisSmtp:
        def __init__(self, gazda, port, timeout):
            assert (gazda, port) == ("posta.pelda.hu", 25) and timeout > 0

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def send_message(self, uzenet):
            elkuldott.append(uzenet)

    monkeypatch.setattr(munkas.smtplib, "SMTP", HamisSmtp)
    munkas.SmtpKuldo("posta.pelda.hu", 25, "naptar@pelda.hu").kuld(
        ["a@pelda.hu", "b@pelda.hu"], "Elmarad: X", "szöveg"
    )
    [u] = elkuldott
    assert u["To"] == "a@pelda.hu, b@pelda.hu" and u["Subject"] == "Elmarad: X"
    assert u.get_content().strip() == "szöveg"


def test_req090_smtp_nelkul_naploba_ir_cimzett_nelkul(s, monkeypatch, caplog):
    """A munkás egy kört fut: a függő értesítést a naplózó küldő „küldi el”, címzett nélkül (REQ-091)."""
    from app import config

    monkeypatch.setenv("SMTP_GAZDA", "")
    config.beallitasok.cache_clear()
    s.add(KimenoErtesites(cimzettek=["titkos@pelda.hu"], targy="Elmarad: Próba", szoveg="…"))
    s.commit()
    with caplog.at_level(logging.INFO):
        munkas.fut(egyszer=True)
    config.beallitasok.cache_clear()
    assert "Elmarad: Próba" in caplog.text and "titkos@pelda.hu" not in caplog.text
    s.expire_all()
    assert s.scalar(select(KimenoErtesites.elkuldve)) is not None


def test_mintaadatok_ures_adatbazisba_betoltodnek_es_masodszor_nem(capsys):
    """A mintaadatok egyszer már elromlottak (hiányzó import) – azóta teszt őrzi őket."""
    with Session(db.motor()) as s:
        mintaadatok.betolt(s)
        assert s.scalar(select(func.count()).select_from(Rendezveny)) == 5
        mintaadatok.betolt(s)
        assert s.scalar(select(func.count()).select_from(Rendezveny)) == 5
    assert "nem töltődnek be" in capsys.readouterr().out
