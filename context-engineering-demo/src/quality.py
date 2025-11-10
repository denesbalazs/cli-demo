"""
Adatminőségi és származtatott mezőket kezelő segédfüggvények.

Ez a modul tartalmazza a nyers adatokból (pl. vérnyomás, testmagasság)
származtatott mezők (pl. BMI, minőségi jelzők) előállításához szükséges
üzleti logikát.
"""
from typing import Tuple, Optional, List
import pandas as pd

def parse_bp(bp_str: Optional[str]) -> Tuple[Optional[int], Optional[int], Optional[str]]:
    """
    Vérnyomás sztringet dolgoz fel, kezeli a fordított értékeket.

    A "szisztolés/diasztolés" formátumú sztringet két egész számmá alakítja.
    Ha a diasztolés érték nagyobb, mint a szisztolés, megcseréli őket,
    és ezt egy jelzővel jelöli.

    Args:
        bp_str (Optional[str]): A feldolgozandó vérnyomás sztring.

    Returns:
        Tuple[Optional[int], Optional[int], Optional[str]]:
        A szisztolés és diasztolés érték, valamint egy "BP-fordított" jelző,
        ha a csere megtörtént. Ha a bemenet érvénytelen, (None, None, None).
    """
    if not bp_str or not isinstance(bp_str, str):
        return None, None, None

    try:
        parts = bp_str.replace(" ", "").split('/')
        if len(parts) != 2:
            return None, None, None
        
        sys = int(parts[0])
        dia = int(parts[1])
        
        flag = None
        if dia > sys:
            sys, dia = dia, sys  # Értékek megcserélése
            flag = "BP-fordított"
            
        return sys, dia, flag
    except (ValueError, TypeError):
        return None, None, None

def bmi(weight_kg: Optional[float], height_cm: Optional[float]) -> Optional[float]:
    """
    Kiszámítja a testtömegindexet (BMI) kg és cm adatokból.

    Args:
        weight_kg (Optional[float]): Testsúly kilogrammban.
        height_cm (Optional[float]): Testmagasság centiméterben.

    Returns:
        Optional[float]: A kiszámított BMI érték egy tizedesjegyre kerekítve,
                         vagy None, ha a bemeneti adatok érvénytelenek.
    """
    if weight_kg is None or height_cm is None or pd.isna(weight_kg) or pd.isna(height_cm) or height_cm == 0:
        return None
    
    try:
        height_m = float(height_cm) / 100
        bmi_val = float(weight_kg) / (height_m ** 2)
        return round(bmi_val, 1)
    except (ValueError, TypeError):
        return None

def bmi_cat(bmi_value: Optional[float]) -> Optional[str]:
    """
    Meghatározza a BMI kategóriát a BMI érték alapján.

    Args:
        bmi_value (Optional[float]): A BMI érték.

    Returns:
        Optional[str]: A BMI kategória ("alacsony", "normál", "túlsúly", "elhízás"),
                       vagy None, ha a bemenet érvénytelen.
    """
    if bmi_value is None or pd.isna(bmi_value):
        return None
    
    if bmi_value < 18.5:
        return "alacsony"
    elif 18.5 <= bmi_value < 25:
        return "normál"
    elif 25 <= bmi_value < 30:
        return "túlsúly"
    else:  # bmi_value >= 30
        return "elhízás"

def quick_quality_flags(row: pd.Series) -> str:
    """
    Adatminőségi jelzőket generál egy adatsor alapján.

    Ellenőrzi a magasság, súly, pulzus és vizsgálati időtartam szélsőséges
    értékeit. A vérnyomás-csere jelzőjét a hívó kódban kell hozzáadni.

    Args:
        row (pd.Series): Egy pandas DataFrame sora.

    Returns:
        str: A vesszővel elválasztott minőségi jelzők listája, vagy üres sztring.
    """
    flags: List[str] = []
    
    try:
        height = pd.to_numeric(row.get('Testmagasság (cm)'))
        if not 120 <= height <= 220:
            flags.append("magasság-szélső")
    except (ValueError, TypeError, AttributeError):
        pass

    try:
        weight = pd.to_numeric(row.get('Testsúly (kg)'))
        if not 35 <= weight <= 250:
            flags.append("tömeg-szélső")
    except (ValueError, TypeError, AttributeError):
        pass

    try:
        pulse = pd.to_numeric(row.get('Pulzus'))
        if not 40 <= pulse <= 200:
            flags.append("pulzus-szélső")
    except (ValueError, TypeError, AttributeError):
        pass

    try:
        duration = pd.to_numeric(row.get('Vizsgálat hossza (perc)'))
        if not 5 <= duration <= 180:
            flags.append("időtartam-szélső")
    except (ValueError, TypeError, AttributeError):
        pass
            
    return ", ".join(filter(None, flags))