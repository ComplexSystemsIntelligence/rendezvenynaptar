"""Fájltár a háttérdokumentumokhoz. Helyben egy könyvtár (DOKUMENTUM_TAR); élesben objektumtár
(15. modul) – ugyanezzel a kis felülettel. A fájl neve a tárban véletlen kulcs, nem a felhasználó által
adott név, így útvonal-manipulációra (../) nincs lehetőség."""

import secrets
from pathlib import Path
from typing import Protocol

from app.config import beallitasok


class Tar(Protocol):
    def ment(self, tartalom: bytes) -> str: ...
    def olvas(self, kulcs: str) -> bytes: ...
    def torol(self, kulcs: str) -> None: ...


class KonyvtarTar:
    def __init__(self, gyoker: Path):
        self.gyoker = gyoker
        self.gyoker.mkdir(parents=True, exist_ok=True)

    def _ut(self, kulcs: str) -> Path:
        if not kulcs.isalnum():
            raise ValueError("érvénytelen tárkulcs")
        return self.gyoker / kulcs

    def ment(self, tartalom: bytes) -> str:
        kulcs = secrets.token_hex(16)
        self._ut(kulcs).write_bytes(tartalom)
        return kulcs

    def olvas(self, kulcs: str) -> bytes:
        return self._ut(kulcs).read_bytes()

    def torol(self, kulcs: str) -> None:
        self._ut(kulcs).unlink(missing_ok=True)


def tar() -> Tar:
    """FastAPI-függőség; a tesztek ideiglenes könyvtárra cserélik."""
    return KonyvtarTar(Path(beallitasok().dokumentum_tar))
