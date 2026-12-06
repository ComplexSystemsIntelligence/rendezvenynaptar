"""iCalendar-előfizetés (RFC 5545) a nyilvános rendezvényekről (SPEC 002, REQ-101…103).

Kézzel írt, kicsi generátor: a formátum egyszerű, és így minden szabálya látható és tesztelhető
(sortörés 75 oktettnél, speciális karakterek kiírása, UTC-időpontok, lemondott esemény)."""

from datetime import UTC, datetime

from app.modulok.kozzetetel.schemas import NyilvanosRendezveny

PRODID = "-//Pannon Egyetem//Rendezvenynaptar//HU"


def _szoveg(s: str) -> str:
    """RFC 5545 3.3.11: a \\, ; , és az újsor kiírása."""
    return (
        s.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace("\r", "\\n")  # magányos CR is sortörés lenne (Hypothesis találta, 13. modul)
    )


def _hajtogat(sor: str) -> str:
    """RFC 5545 3.1: legfeljebb 75 oktettes sorok, a folytatósor szóközzel kezdődik.
    UTF-8 karaktert nem vág ketté."""
    ki, aktualis, hossz = [], "", 0
    for k in sor:
        b = len(k.encode("utf-8"))
        if hossz + b > 75:
            ki.append(aktualis)
            aktualis, hossz = " ", 1
        aktualis += k
        hossz += b
    ki.append(aktualis)
    return "\r\n".join(ki)


def _ido(dt: datetime) -> str:
    return dt.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")


def naptar(esemenyek: list[NyilvanosRendezveny], domain: str, most: datetime | None = None) -> str:
    most = most or datetime.now(UTC)
    sorok = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:{PRODID}",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:Pannon Egyetem – rendezvények",
        "X-WR-TIMEZONE:Europe/Budapest",
    ]
    for e in esemenyek:
        sorok += [
            "BEGIN:VEVENT",
            f"UID:rendezveny-{e.id}@{domain}",  # állandó azonosító: a naptárprogram frissíti, nem duplikálja
            f"DTSTAMP:{_ido(most)}",
            f"DTSTART:{_ido(e.kezdes)}",
            f"DTEND:{_ido(e.befejezes)}",
            f"SUMMARY:{_szoveg(e.cim)}",
            f"LOCATION:{_szoveg(e.helyszin)}",
            f"ORGANIZER;CN={_szoveg(e.egyseg.nev)}:mailto:rendezvenynaptar@{domain}",
            *([f"DESCRIPTION:{_szoveg(e.leiras)}"] if e.leiras else []),
            *(
                [f"CATEGORIES:{','.join(_szoveg(c.nev) for c in [*e.temak, *e.campusok])}"]
                if e.temak or e.campusok
                else []
            ),
            f"STATUS:{'CANCELLED' if e.elmarad else 'CONFIRMED'}",
            "END:VEVENT",
        ]
    sorok.append("END:VCALENDAR")
    return "\r\n".join(_hajtogat(s) for s in sorok) + "\r\n"
