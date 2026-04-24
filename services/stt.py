import aiohttp
import uuid
from config import SALUTE_CREDENTIALS

_token_cache: dict[str, str] = {}

AUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
STT_URL = "https://smartspeech.sber.ru/rest/v1/speech:recognize"


async def _get_token() -> str:
    if "access_token" in _token_cache:
        return _token_cache["access_token"]

    async with aiohttp.ClientSession() as session:
        resp = await session.post(
            AUTH_URL,
            headers={
                "Authorization": f"Basic {SALUTE_CREDENTIALS}",
                "RqUID": str(uuid.uuid4()),
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"scope": "SALUTE_SPEECH_PERS"},
            ssl=False,
        )
        data = await resp.json()
        _token_cache["access_token"] = data["access_token"]
        return data["access_token"]


async def recognize(audio_bytes: bytes) -> str | None:
    token = await _get_token()

    async with aiohttp.ClientSession() as session:
        resp = await session.post(
            STT_URL,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "audio/ogg;codecs=opus",
            },
            data=audio_bytes,
            ssl=False,
        )
        data = await resp.json()

    # SaluteSpeech возвращает список результатов
    results = data.get("result", [])
    if not results:
        return None
    item = results[0]
    if isinstance(item, str):
        return item
    return item.get("normalized_text") or item.get("text", "")
