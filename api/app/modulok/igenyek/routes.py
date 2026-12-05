from typing import Annotated

from fastapi import APIRouter, Body, status

from app.azonositas import Bejelentkezett
from app.db import DB
from app.modulok.igenyek import service
from app.modulok.igenyek.models import MediaigenyAllapot
from app.modulok.igenyek.schemas import Mediaigeny, MediaigenyAdatok, SzervezesiIgeny, SzervezesiIgenyAdatok
from app.modulok.munkafolyamat.schemas import Indoklas

router = APIRouter(prefix="/api", tags=["igények"])


@router.post(
    "/rendezvenyek/{rendezvenyId}/igenyek",
    response_model=SzervezesiIgeny,
    status_code=status.HTTP_201_CREATED,
    operation_id="szervezesiIgenyFelvetel",
)
def szervezesi_igeny_felvetel(rendezvenyId: int, adat: SzervezesiIgenyAdatok, f: Bejelentkezett, s: DB):  # noqa: N803
    return service.szervezesi_igeny(s, f, rendezvenyId, adat)


@router.post(
    "/rendezvenyek/{rendezvenyId}/mediaigenyek",
    response_model=Mediaigeny,
    status_code=status.HTTP_201_CREATED,
    operation_id="mediaigenyFelvetel",
)
def mediaigeny_felvetel(rendezvenyId: int, adat: MediaigenyAdatok, f: Bejelentkezett, s: DB):  # noqa: N803
    return service.mediaigeny(s, f, rendezvenyId, adat)


@router.get("/mediaigenyek", response_model=list[Mediaigeny], operation_id="mediaigenyekListaja")
def mediaigenyek_listaja(f: Bejelentkezett, s: DB, allapot: MediaigenyAllapot | None = None):
    return service.feladatlista(s, f, allapot)


@router.post(
    "/mediaigenyek/{mediaigenyId}/{muvelet}", response_model=Mediaigeny, operation_id="mediaigenyMuvelet"
)
def mediaigeny_muvelet(
    mediaigenyId: int,  # noqa: N803
    muvelet: service.MediaMuvelet,
    f: Bejelentkezett,
    s: DB,
    adat: Annotated[Indoklas | None, Body()] = None,
):
    return service.media_muvelet(s, f, mediaigenyId, muvelet, adat.indoklas if adat else None)
