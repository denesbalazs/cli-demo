"""
Konfigurációs modul a környezeti változók és a projekt konstansainak kezelésére.

Ez a fájl felelős a .env fájlból történő változók betöltéséért,
az elérési útvonalak definiálásáért és a projektben használt
fontosabb konstansok (pl. API URL, modellnév) központi tárolásáért.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# .env fájl betöltése a környezeti változók közé
# A script a projekt gyökeréből fut, így a .env fájlt ott keresi.
dotenv_path = Path('.') / '.env'
load_dotenv(dotenv_path=dotenv_path)

# --- Projekt szintű konstansok ---

# Google Generative Language API kulcs beolvasása
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    print("Figyelem: A GOOGLE_API_KEY környezeti változó nincs beállítva.")
    # A program leállítása helyett futhat tovább, de az API hívások sikertelenek lesznek.
    # A demo futtatásához mindenképp szükséges a kulcs.

# Feldolgozandó sorok száma (minta)
# Ha nincs megadva, alapértelmezett értéke 20 lesz.
try:
    SAMPLE_N = int(os.getenv("SAMPLE_N", "20"))
except (ValueError, TypeError):
    print("Figyelem: A SAMPLE_N értéke nem valid egész szám. Alapértelmezett érték (20) használata.")
    SAMPLE_N = 20

# Gemini API beállítások
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent"
GEMINI_MODEL = "gemini-2.5-flash-lite"
MAX_RETRIES = 3  # Maximális újrapróbálkozások száma API hiba esetén
RETRY_DELAY = 1  # Kezdeti várakozási idő másodpercben (exponenciálisan nő)

# --- Elérési útvonalak ---

# Projekt gyökérkönyvtár meghatározása (a config.py fájlhoz képest)
PROJECT_ROOT = Path(__file__).parent.parent

# Adatkönyvtárak és fájlok
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT
INPUT_CSV_PATH = DATA_DIR / "betegadatok.csv"
SAMPLE_CSV_PATH = OUTPUT_DIR / "demo_input_sample.csv"
FINAL_REPORT_PATH = OUTPUT_DIR / "jelentesek.csv"

# Figyelmeztetés, ha a bemeneti CSV nem létezik
if not INPUT_CSV_PATH.exists():
    print(f"Figyelem: A bemeneti CSV fájl nem található a következő helyen: {INPUT_CSV_PATH}")
    print("Kérjük, helyezze a 'betegadatok.csv' fájlt a 'data' könyvtárba.")

