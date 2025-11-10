"""
Klinikai jegyzetet összeállító segédfüggvény.

Ez a modul felelős azért, hogy egy DataFrame sorból (egy páciens
vizsgálati adatai) egy tömör, magyar nyelvű klinikai jegyzetet
állítson össze, amely a nyelvi modell kontextusaként szolgál.
"""
import pandas as pd
from datetime import datetime

def get_age(birth_year: int) -> int:
    """Kiszámolja az életkort a születési év alapján."""
    return datetime.now().year - birth_year

def build_clinical_note(row: pd.Series) -> str:
    """
    Összeállít egy magyar nyelvű klinikai jegyzetet egy DataFrame sorból.

    A jegyzet a megadott sablon alapján épül fel, és csak a rendelkezésre
    álló adatokat tartalmazza.

    Args:
        row (pd.Series): A feldolgozandó adatsor, amely egy páciens adatait tartalmazza.
                         Az oszlopneveknek meg kell egyezniük a specifikációban leírtakkal.

    Returns:
        str: Az összeállított, 2-5 mondatos klinikai jegyzet.
    """
    
    # Életkor számítása, ha még nem történt meg
    if 'Életkor' not in row or pd.isna(row['Életkor']):
        try:
            birth_year = int(row['Születési év'])
            age = get_age(birth_year)
        except (ValueError, TypeError):
            age = "ismeretlen"
    else:
        age = int(row['Életkor'])

    # Jegyzet elemeinek összeállítása
    parts = []
    
    # 1. Alapadatok
    parts.append(
        f"{row.get('Név', 'Ismeretlen')}, "
        f"{row.get('Nem', 'ismeretlen nemű')}, "
        f"{age} éves, "
        f"lakhely: {row.get('Lakhely', 'ismeretlen')}."
    )
    
    # 2. Vizsgálat adatai
    parts.append(
        f"Vizsgálat: {row.get('Vizsgálat típusa', 'n/a')} "
        f"({row.get('Vizsgálat dátuma', 'n/a')}), "
        f"időtartam: {row.get('Vizsgálat hossza (perc)', 'n/a')} perc, "
        f"eredmény: {row.get('Vizsgálat eredménye', 'n/a')}."
    )
    
    # 3. Életjelek (csak ha van szisztolés és diasztolés érték)
    sys = row.get('Vérnyomás_szisztolés')
    dia = row.get('Vérnyomás_diasztolés')
    pulse = row.get('Pulzus')
    if pd.notna(sys) and pd.notna(dia) and pd.notna(pulse):
        parts.append(
            f"Életjelek: Vérnyomás: {int(sys)}/{int(dia)} Hgmm, Pulzus: {int(pulse)}/min."
        )

    # 4. Testalkat (csak ha van BMI)
    bmi = row.get('BMI')
    bmi_cat = row.get('BMI_kategória')
    if pd.notna(bmi) and pd.notna(bmi_cat):
        parts.append(
            f"Testmagasság: {row.get('Testmagasság (cm)', 'n/a')} cm, "
            f"testsúly: {row.get('Testsúly (kg)', 'n/a')} kg, "
            f"BMI: {bmi} ({bmi_cat})."
        )
        
    # 5. Kórelőzmény és életmód
    parts.append(
        f"Krónikus állapot: {row.get('Krónikus betegség', 'nincs')}. "
        f"Kezelés típusa: {row.get('Kezelés típusa', 'nincs')}. "
        f"Életmód: dohányzás={row.get('Dohányzás', 'n/a')}, "
        f"alkohol={row.get('Alkoholfogyasztás', 'n/a')}, "
        f"aktivitás={row.get('Fizikai aktivitás', 'n/a')}."
    )
    
    return " ".join(parts)
