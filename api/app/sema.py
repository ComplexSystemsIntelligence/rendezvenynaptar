"""Közös sématípusok: időpontok Europe/Budapest zónában (REQ-004)."""

from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AwareDatetime, ConfigDict, Field, PlainSerializer
from pydantic import BaseModel as _Base

BUDAPEST = ZoneInfo("Europe/Budapest")


def budapesti(dt: datetime) -> str:
    return dt.astimezone(BUDAPEST).isoformat()


# Bemenet: csak időzónás időpont fogadható el; kimenet: Europe/Budapest eltolással.
Idopont = Annotated[AwareDatetime, PlainSerializer(budapesti, return_type=str, when_used="json")]
KimenoIdopont = Annotated[datetime, PlainSerializer(budapesti, return_type=str, when_used="json")]


class Sema(_Base):
    model_config = ConfigDict(from_attributes=True, extra="forbid")


# Opcionális szöveg, amely üres értéknél kimarad a válaszból: a szerződés (openapi.yaml) ezeknél
# a mezőknél `string` típust ír elő, nem `null`-t – ezt a szerződésteszt találta meg (17. lépés).
def elhagyhato():
    return Field(default=None, exclude_if=lambda v: v is None)
