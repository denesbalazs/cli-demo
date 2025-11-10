#!/bin/bash
#
# Ez a script futtatja a teljes demo folyamatot:
# 1. Ellenőrzi a virtuális környezetet és a függőségeket.
# 2. Betölti a .env fájlban lévő környezeti változókat.
# 3. Futtatja az adat-előkészítést (prepare_sample.py).
# 4. Futtatja a jelentésgenerálást (run_generation.py).
# 5. Kiírja a végső jelentés első néhány sorát.
#

# A script a projekt gyökeréből fusson
cd "$(dirname "$0")/.."

# Változók
VENV_DIR=".venv"
ENV_FILE=".env"
PYTHON_CMD="$VENV_DIR/bin/python3"

echo "--- Demo Pipeline Indítása ---"

# 1. Virtuális környezet ellenőrzése
if [ ! -d "$VENV_DIR" ]; then
    echo "A virtuális környezet nem található. Futtatás: 'scripts/run_fresh_env.sh'..."
    bash scripts/run_fresh_env.sh
    # Ellenőrizzük, hogy a létrehozás sikeres volt-e
    if [ $? -ne 0 ]; then
        echo "Hiba: A virtuális környezet létrehozása sikertelen. Kilépés."
        exit 1
    fi
fi

# 2. .env fájl betöltése
if [ -f "$ENV_FILE" ]; then
    echo "Környezeti változók betöltése a(z) '$ENV_FILE' fájlból..."
    export $(grep -v '^#' $ENV_FILE | xargs)
else
    echo "Figyelmeztetés: '$ENV_FILE' nem található. A program a rendszer változóira támaszkodik."
fi

# API kulcs ellenőrzése
if [ -z "$GOOGLE_API_KEY" ] || [ "$GOOGLE_API_KEY" == "YOUR_API_KEY_HERE" ]; then
    echo "Hiba: A GOOGLE_API_KEY nincs beállítva a(z) '$ENV_FILE' fájlban."
    echo "Kérjük, adja meg az API kulcsot a futtatáshoz."
    exit 1
fi

# 3. Adat-előkészítés futtatása
echo ""
echo "1. LÉPÉS: Adat-előkészítés..."
$PYTHON_CMD -m src.prepare_sample

if [ $? -ne 0 ]; then
    echo "Hiba: Az adat-előkészítés ('prepare_sample.py') sikertelen. Kilépés."
    exit 1
fi

# 4. Jelentésgenerálás futtatása
echo ""
echo "2. LÉPÉS: Jelentésgenerálás..."
$PYTHON_CMD -m src.run_generation

if [ $? -ne 0 ]; then
    echo "Hiba: A jelentésgenerálás ('run_generation.py') sikertelen. Kilépés."
    exit 1
fi

# 5. Eredmény megjelenítése
echo ""
echo "3. LÉPÉS: A generált 'jelentesek.csv' első 10 sora:"
head -n 10 jelentesek.csv

echo ""
echo "--- Demo Pipeline Befejezve ---"
