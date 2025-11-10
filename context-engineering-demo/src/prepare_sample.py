"""
Adat-előkészítő script a bemeneti CSV feldolgozására és mintavételezésére.

Ez a script felelős a teljes 'betegadatok.csv' beolvasásáért,
az adatok tisztításáért, származtatott mezők (pl. BMI, életkor) és
minőségi jelzők hozzáadásáért, valamint a klinikai jegyzet generálásáért.
A feldolgozott adatokból egy `SAMPLE_N` méretű mintát vesz, és elmenti
a 'demo_input_sample.csv' fájlba, amely a következő lépés bemenete lesz.
"""
import pandas as pd
from datetime import datetime

from .config import INPUT_CSV_PATH, SAMPLE_CSV_PATH, SAMPLE_N
from .io_utils import read_csv_auto_separator, save_df_to_csv
from .quality import parse_bp, bmi, bmi_cat, quick_quality_flags
from .note_builder import build_clinical_note

def get_age(birth_year: int) -> int:
    """Kiszámolja az életkort a születési év alapján."""
    try:
        return datetime.now().year - int(birth_year)
    except (ValueError, TypeError):
        return 0

def main():
    """A fő adat-előkészítő és mintavételező folyamat."""
    print("--- Adat-előkészítés és mintavételezés megkezdése ---")

    # 1. Bemeneti CSV beolvasása
    df = read_csv_auto_separator(str(INPUT_CSV_PATH))
    if df is None:
        print("Az adat-előkészítés nem folytatható. Kilépés.")
        return

    print(f"Beolvasva {df.shape[0]} sor a(z) '{INPUT_CSV_PATH.name}' fájlból.")

    # 2. Adatok gazdagítása és tisztítása
    print("Adatok gazdagítása: életkor, vérnyomás, BMI és minőségi jelzők számítása...")

    # Életkor
    df['Életkor'] = df['Születési év'].apply(lambda x: get_age(x) if pd.notna(x) else None)

    # Vérnyomás feldolgozása
    bp_data = df['Vérnyomás'].apply(parse_bp).apply(pd.Series)
    bp_data.columns = ['Vérnyomás_szisztolés', 'Vérnyomás_diasztolés', 'bp_flag']
    
    df = pd.concat([df, bp_data], axis=1)

    # BMI és BMI kategória
    df['BMI'] = df.apply(
        lambda row: bmi(
            pd.to_numeric(row.get('Testsúly (kg)'), errors='coerce'),
            pd.to_numeric(row.get('Testmagasság (cm)'), errors='coerce')
        ),
        axis=1
    )
    df['BMI_kategória'] = df['BMI'].apply(bmi_cat)

    # Minőségi jelzők
    base_flags = df.apply(quick_quality_flags, axis=1)
    # BP-fordított jelző hozzáadása
    combined_flags = base_flags.str.cat(df['bp_flag'].fillna(''), sep=', ').str.strip(', ')
    df['quality_issues'] = combined_flags.str.replace(r'(, )+', ', ', regex=True).str.strip(', ')
    
    df = df.drop(columns=['bp_flag']) # A segédoszlop eltávolítása

    print("Klinikai jegyzetek generálása...")
    # 3. Klinikai jegyzet generálása
    df['klinikai_jegyzet'] = df.apply(build_clinical_note, axis=1)
    
    # 4. Mintavételezés
    if len(df) > SAMPLE_N:
        print(f"Mintavételezés: {SAMPLE_N} véletlenszerű sor kiválasztása...")
        sample_df = df.sample(n=SAMPLE_N, random_state=42) # A reprodukálhatóságért
    else:
        print("A teljes adathalmaz használata (kevesebb sor, mint a mintaméret).")
        sample_df = df

    # 5. Minta mentése
    save_df_to_csv(sample_df, str(SAMPLE_CSV_PATH))
    
    print("--- Adat-előkészítés befejezve. ---")
    print(f"A kimeneti minta a '{SAMPLE_CSV_PATH.name}' fájlban található.")

if __name__ == "__main__":
    main()
