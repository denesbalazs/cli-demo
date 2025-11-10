"""
I/O segédfüggvények a CSV fájlok beolvasásához és mentéséhez.

Ez a modul tartalmazza a CSV fájlok automatikus szeparátor-felismeréssel
történő beolvasásáért, valamint a DataFrame-ek CSV formátumba történő
biztonságos mentéséért felelős logikát.
"""
import pandas as pd
from typing import Optional, List

def read_csv_auto_separator(file_path: str, min_cols: int = 8) -> Optional[pd.DataFrame]:
    """
    Beolvas egy CSV fájlt, automatikusan megpróbálva felismerni a szeparátort.

    Támogatott szeparátorok: ',', ';', '\t'. A helyes szeparátort az alapján
    dönti el, hogy a beolvasott DataFrame-nek van-e legalább `min_cols` oszlopa.

    Args:
        file_path (str): A beolvasandó CSV fájl elérési útja.
        min_cols (int): Az elvárt minimális oszlopszám.

    Returns:
        Optional[pd.DataFrame]: A beolvasott adatokat tartalmazó DataFrame,
                                vagy None, ha a fájl nem található vagy
                                egyik szeparátorral sem sikerült beolvasni.
    """
    separators: List[str] = [',', ';', '\t']
    
    try:
        for sep in separators:
            try:
                df = pd.read_csv(file_path, sep=sep, engine='python')
                # Ellenőrizzük, hogy az oszlopszám eléri-e a minimumot
                if df.shape[1] >= min_cols:
                    print(f"Sikeres beolvasás '{sep}' szeparátorral.")
                    # Tisztítjuk az oszlopneveket a felesleges szóközöktől
                    df.columns = df.columns.str.strip()
                    return df
            except Exception:
                # Ha egy adott szeparátorral hiba történik, folytatjuk a következővel
                continue
        
        print(f"Hiba: A fájl beolvasása egyik támogatott szeparátorral sem sikerült ('{', '.join(separators)}').")
        print(f"Ellenőrizze, hogy a fájl legalább {min_cols} oszlopot tartalmaz-e.")
        return None
    except FileNotFoundError:
        print(f"Hiba: A megadott fájl nem található: {file_path}")
        return None

def save_df_to_csv(df: pd.DataFrame, file_path: str) -> None:
    """
    Elment egy pandas DataFrame-et CSV fájlba.

    A függvény biztosítja, hogy a mentés során az index nem kerül a fájlba,
    és az UTF-8 kódolás megmarad.

    Args:
        df (pd.DataFrame): A menteni kívánt DataFrame.
        file_path (str): A cél CSV fájl elérési útja.
    """
    try:
        df.to_csv(file_path, index=False, encoding='utf-8-sig')
        print(f"A DataFrame sikeresen elmentve a következő helyre: {file_path}")
    except Exception as e:
        print(f"Hiba történt a CSV fájl mentése közben: {e}")

def safe_to_int(value: any, default: Optional[int] = None) -> Optional[int]:
    """
    Biztonságosan egész számmá konvertál egy értéket.

    Ha a konverzió sikertelen, a megadott alapértelmezett értéket (vagy None-t) adja vissza.
    Különösen hasznos, ha egy oszlopban keverednek numerikus és nem numerikus értékek.

    Args:
        value (any): A konvertálandó érték.
        default (Optional[int]): Az érték, amit hiba esetén vissza kell adni.

    Returns:
        Optional[int]: Az egész számmá alakított érték vagy a `default` érték.
    """
    try:
        return int(value)
    except (ValueError, TypeError):
        return default
