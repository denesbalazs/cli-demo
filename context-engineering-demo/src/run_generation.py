"""
Jelentésgeneráló script a Gemini API hívások futtatásához.

Ez a script beolvassa az előkészített 'demo_input_sample.csv' fájlt,
majd minden egyes sorhoz (pácienshez) meghívja a Gemini API-t a két
megadott sablon (betegbarát összefoglaló, adminisztratív vázlat) alapján.

Az API-tól kapott válaszokat új oszlopokba menti, és a végső, teljes
eredményt a 'jelentesek.csv' fájlba írja.
"""
import pandas as pd
from tqdm import tqdm
from tqdm import tqdm

from .config import SAMPLE_CSV_PATH, FINAL_REPORT_PATH
from .io_utils import read_csv_auto_separator, save_df_to_csv
from .templates import PATIENT_SUMMARY_TEMPLATE, ADMIN_OUTLINE_TEMPLATE
from .gemini_client import generate_content

def main():
    """A fő jelentésgeneráló folyamat."""
    print("--- Jelentésgenerálás megkezdése a Gemini API segítségével ---")

    # 1. Bemeneti minta beolvasása
    df = read_csv_auto_separator(str(SAMPLE_CSV_PATH))
    if df is None:
        print("A jelentésgenerálás nem folytatható. Futtassa először a 'prepare_sample.py'-t!")
        return

    print(f"Beolvasva {df.shape[0]} sor a(z) '{SAMPLE_CSV_PATH.name}' fájlból.")
    
    # Tárhely előkészítése az eredményeknek
    beteg_osszefoglalok = []
    admin_vazlatok = []

    # A tqdm a folyamatjelző sáv megjelenítéséért felel
    print("API hívások indítása (ez több percig is eltarthat)...")
    for _, row in tqdm(df.iterrows(), total=df.shape[0], desc="Sorok feldolgozása"):
        klinikai_jegyzet = row['klinikai_jegyzet']

        # Feladat A: Betegbarát összefoglaló
        prompt_a = PATIENT_SUMMARY_TEMPLATE.format(klinikai_jegyzet=klinikai_jegyzet)
        beteg_osszefoglalo = generate_content(prompt_a)
        beteg_osszefoglalok.append(beteg_osszefoglalo)

        # Feladat B: Adminisztratív vázlat
        prompt_b = ADMIN_OUTLINE_TEMPLATE.format(klinikai_jegyzet=klinikai_jegyzet)
        admin_vazlat = generate_content(prompt_b)
        admin_vazlatok.append(admin_vazlat)

    # Új oszlopok hozzáadása a DataFrame-hez
    df['beteg_osszefoglalo'] = beteg_osszefoglalok
    df['admin_vazlat'] = admin_vazlatok

    # Eredeti oszlopok + új oszlopok mentése a specifikáció szerint
    # A specifikáció az eredeti oszlopokat kéri, plusz a generáltakat.
    # A `prepare_sample` már hozzáadta a származtatott oszlopokat, így a df már
    # tartalmazza azokat. A `jelentesek.csv` a `demo_input_sample.csv` összes
    # oszlopát és a két új, generált oszlopot fogja tartalmazni.
    save_df_to_csv(df, str(FINAL_REPORT_PATH))

    print("--- Jelentésgenerálás befejezve. ---")
    print(f"A végső jelentés a '{FINAL_REPORT_PATH.name}' fájlban található.")

if __name__ == "__main__":
    main()
