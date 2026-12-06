"""Push-értesítések: feliratkozás a nyilvános felületről, sorba állítás a változás tranzakciójában."""

from zoneinfo import ZoneInfo

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.hibak import Problema
from app.modulok.push.models import KimenoPush, PushFeliratkozas
from app.modulok.rendezvenyek.models import Allapot, Lathatosag, Rendezveny

BUDAPEST = ZoneInfo("Europe/Budapest")
LEGTOBB_FELIRATKOZAS_TOKENENKENT = 200  # technikai korlát a visszaélés ellen
VALTOZAST_JELZO_MEZOK = {"kezdes", "befejezes", "helyszin"}


def feliratkozik(s: Session, token: str, rendezveny_id: int) -> None:
    """REQ-404: csak nyilvános, közzétett rendezvényre; ismételt kérésre nem duplikál."""
    r = s.get(Rendezveny, rendezveny_id)
    if r is None or r.allapot != Allapot.kozzetett or r.lathatosag != Lathatosag.nyilvanos:
        raise Problema(404, "Nincs ilyen nyilvános rendezvény.")
    if s.scalar(
        select(PushFeliratkozas.id).where(
            PushFeliratkozas.token == token, PushFeliratkozas.rendezveny_id == r.id
        )
    ):
        return
    if (
        s.scalar(select(func.count()).where(PushFeliratkozas.token == token))
        >= LEGTOBB_FELIRATKOZAS_TOKENENKENT
    ):
        raise Problema(429, "Ez az eszköz túl sok rendezvényt követ.")
    s.add(PushFeliratkozas(token=token, rendezveny_id=r.id))


def leiratkozik(s: Session, token: str, rendezveny_id: int) -> None:
    """REQ-405: a feliratkozás törlődik; ha nem volt, az sem hiba."""
    s.execute(
        delete(PushFeliratkozas).where(
            PushFeliratkozas.token == token, PushFeliratkozas.rendezveny_id == rendezveny_id
        )
    )


def sorba(s: Session, r: Rendezveny, cim: str, szoveg: str) -> int:
    """A rendezvény követőinek egy-egy push-értesítés a kimenő sorba (a hívó tranzakciójában)."""
    tokenek = s.scalars(select(PushFeliratkozas.token).where(PushFeliratkozas.rendezveny_id == r.id)).all()
    s.add_all(
        KimenoPush(token=t, cim=cim[:200], szoveg=szoveg[:500], adat={"rendezvenyId": r.id}) for t in tokenek
    )
    return len(tokenek)


def lemondaskor(s: Session, r: Rendezveny) -> int:
    """REQ-406: lemondáskor a követőknek."""
    return sorba(s, r, f"Elmarad: {r.cim}", "A rendezvényt lemondták.")


def modositaskor(s: Session, r: Rendezveny, mezok: list[str]) -> int:
    """REQ-406: közzétett rendezvény időpontjának vagy helyszínének változásakor a követőknek."""
    if r.allapot != Allapot.kozzetett or not VALTOZAST_JELZO_MEZOK & set(mezok):
        return 0
    kezdes = r.kezdes.astimezone(BUDAPEST)
    return sorba(s, r, f"Változás: {r.cim}", f"{kezdes:%Y.%m.%d. %H:%M} · {r.helyszin}")
