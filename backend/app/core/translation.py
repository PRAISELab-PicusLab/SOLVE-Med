"""Thin wrapper over Azure Translator."""
import requests
from ..config import settings

def translate(text: str, direction: str) -> str:
    if direction not in ("en-it", "it-en"):
        raise ValueError("direction must be 'en-it' or 'it-en'")

    from_lang, to_lang = direction.split("-")
    url = (
        f"https://api.cognitive.microsofttranslator.com/translate"
        f"?api-version={settings.azure_api_version}"
        f"&from={from_lang}&to={to_lang}"
    )
    headers = {
        "Ocp-Apim-Subscription-Key": settings.azure_key,
        "Ocp-Apim-Subscription-Region": settings.azure_region,
        "Content-Type": "application/json",
    }
    resp = requests.post(url, headers=headers, json=[{"Text": text}])
    resp.raise_for_status()
    return resp.json()[0]["translations"][0]["text"]
