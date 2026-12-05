"""Munkanapok Magyarországon (SPEC 003 REQ-209, K-03b).

Munkaszüneti nap (Mt. 102. § (1), a 2026. évi LXXII. törvény óta december 24-gyel): január 1., március 15.,
nagypéntek, húsvéthétfő, május 1., pünkösdhétfő, augusztus 20., október 23., november 1., december 24–26.
(Húsvét- és pünkösdvasárnap vasárnapra esik, a munkanapok számításában nem számít.)

Az évenkénti munkarend-rendelet áthelyezéseit az ATHELYEZESEK tartalmazza. Forrás 2026-ra: 10/2025. (IV. 30.)
NGM rendelet, módosította a 4/2026. (XI. 13.) SZCSM rendelet (december 12. nem munkanap).
A 2027. évi rendelet még nem jelent meg (K-12): megjelenésekor ide kell felvenni.
"""

from datetime import date, timedelta

# dátum → True: munkanap (áthelyezett, például szombat), False: pihenőnap (áthelyezett hétköznap)
ATHELYEZESEK: dict[date, bool] = {
    date(2026, 1, 2): False,
    date(2026, 1, 10): True,
    date(2026, 8, 21): False,
    date(2026, 8, 8): True,
}
ISMERT_MUNKAREND = {2026}  # azok az évek, amelyek rendeletét feldolgoztuk


def husvetvasarnap(ev: int) -> date:
    """Gauss-féle (anonim gregorián) algoritmus."""
    a, b, c = ev % 19, ev // 100, ev % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741
    m = (a + 11 * h + 22 * l) // 451
    honap = (h + l - 7 * m + 114) // 31
    nap = (h + l - 7 * m + 114) % 31 + 1
    return date(ev, honap, nap)


def munkaszuneti_napok(ev: int) -> set[date]:
    h = husvetvasarnap(ev)
    napok = {
        date(ev, 1, 1),
        date(ev, 3, 15),
        h - timedelta(days=2),
        h + timedelta(days=1),
        date(ev, 5, 1),
        h + timedelta(days=50),
        date(ev, 8, 20),
        date(ev, 10, 23),
        date(ev, 11, 1),
        date(ev, 12, 25),
        date(ev, 12, 26),
    }
    if ev >= 2026:  # 2026. évi LXXII. törvény
        napok.add(date(ev, 12, 24))
    return napok


def munkanap(nap: date) -> bool:
    if nap in ATHELYEZESEK:
        return ATHELYEZESEK[nap]
    return nap.weekday() < 5 and nap not in munkaszuneti_napok(nap.year)


def munkanapok(tol: date, ig: date) -> int:
    """Munkanapok száma a (tol, ig] intervallumban."""
    n, nap = 0, tol
    while nap < ig:
        nap += timedelta(days=1)
        n += munkanap(nap)
    return n


def kovetkezo_munkanap(nap: date) -> date:
    nap += timedelta(days=1)
    while not munkanap(nap):
        nap += timedelta(days=1)
    return nap
