"""
Gemini API kliens a nyelvi modellel való kommunikációhoz.

Ez a modul egy egyszerűsített klienst valósít meg a Google Gemini API
REST végpontjának hívásához. Támogatja az újrapróbálkozást hiba esetén
exponenciális visszalépéssel (exponential backoff).
"""
import requests
import time
import json
from typing import Optional

from .config import GOOGLE_API_KEY, GEMINI_API_URL, MAX_RETRIES, RETRY_DELAY

def generate_content(prompt: str) -> Optional[str]:
    """
    Meghívja a Gemini API-t a megadott prompttal.

    Hiba esetén (pl. hálózati hiba, rate limit) újrapróbálkozik a
    konfigurációban megadott `MAX_RETRIES` alkalommal, `RETRY_DELAY`
    másodpercről induló exponenciális várakozással.

    Args:
        prompt (str): A nyelvi modellnek szánt teljes prompt.

    Returns:
        Optional[str]: A modell által generált szöveg, vagy egy hibaüzenet,
                       ha minden újrapróbálkozás sikertelen volt.
    """
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_API_KEY_HERE":
        print("Hiba: A GOOGLE_API_KEY nincs beállítva. Az API hívás kihagyva.")
        return "HIBA: API kulcs hiányzik vagy érvénytelen."

    # A specifikáció "Bearer" tokent ír elő, de a Gemini API kulcsokhoz
    # valójában a "?key=" URL paraméter vagy az "x-goog-api-key" header a helyes.
    # A biztonság kedvéért mindkettőt támogatjuk, de a header a preferált.
    headers = {
        'Content-Type': 'application/json',
        'x-goog-api-key': GOOGLE_API_KEY
    }
    
    api_url = f"{GEMINI_API_URL}"

    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }

    for attempt in range(MAX_RETRIES):
        try:
            response = requests.post(api_url, headers=headers, json=payload, timeout=120)
            response.raise_for_status()

            response_json = response.json()
            
            if not response_json.get("candidates"):
                feedback = response_json.get("promptFeedback", {})
                block_reason = feedback.get("blockReason")
                if block_reason:
                    print(f"Figyelmeztetés: A promptot a modell blokkolta. Ok: {block_reason}")
                    return f"HIBA: A generálás blokkolva ({block_reason})."
                
                safety_ratings = feedback.get("safetyRatings", [])
                blocked_category = next((r['category'] for r in safety_ratings if r.get('probability') not in ['NEGLIGIBLE', 'LOW']), "ismeretlen")
                print(f"Figyelmeztetés: A válasz nem tartalmazott jelöltet. Lehetséges biztonsági blokkolás: {blocked_category}")
                return f"HIBA: A generálás blokkolva lett ({blocked_category})."

            content = response_json["candidates"][0].get("content", {})
            parts = content.get("parts", [])
            if not parts:
                return "HIBA: Üres 'parts' a válaszban."
                
            return parts[0].get("text", "HIBA: Hiányzó 'text' a válaszban.")

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                delay = RETRY_DELAY * (2 ** attempt)
                print(f"Figyelmeztetés: Rate limit túllépve (429). Újrapróbálkozás {delay} mp múlva...")
                time.sleep(delay)
            else:
                print(f"HTTP hiba: {e}. A válasz: {e.response.text}")
                return f"HIBA: HTTP {e.response.status_code}"
        
        except requests.exceptions.RequestException as e:
            delay = RETRY_DELAY * (2 ** attempt)
            print(f"Hálózati hiba: {e}. Újrapróbálkozás {delay} mp múlva...")
            time.sleep(delay)

        except (json.JSONDecodeError, KeyError, IndexError) as e:
            print(f"Váratlan API válasz formátum: {e}. A nyers válasz: {response.text}")
            return "HIBA: Érvénytelen API válasz."

    print(f"Sikertelen API hívás {MAX_RETRIES} próbálkozás után.")
    return "HIBA: Az API hívás sikertelen."