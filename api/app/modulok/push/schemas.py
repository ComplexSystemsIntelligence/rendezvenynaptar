from pydantic import Field

from app.sema import Sema

# Expo push token: ExponentPushToken[…] (régebbi alak: ExpoPushToken[…])
TOKEN_MINTA = r"^Expo(nent)?PushToken\[[A-Za-z0-9_-]{10,120}\]$"  # noqa: S105 – formátumminta, nem titok


class PushFeliratkozasBe(Sema):
    token: str = Field(pattern=TOKEN_MINTA, max_length=200)
    rendezveny_id: int
