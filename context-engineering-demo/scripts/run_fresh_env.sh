#!/bin/bash
#
# Ez a script új, tiszta Python virtuális környezetet hoz létre,
# törli a meglévőt, ha létezik, és telepíti a szükséges csomagokat.
#

# A script a projekt gyökeréből fusson
cd "$(dirname "$0")/.."

# Változók
VENV_DIR=".venv"
REQUIREMENTS_FILE="requirements.txt"
PYTHON_CMD="python3"

echo "--- Tiszta virtuális környezet előkészítése ---"

# 1. Meglévő virtuális környezet törlése
if [ -d "$VENV_DIR" ]; then
    echo "Meglévő '$VENV_DIR' könyvtár törlése..."
    rm -rf "$VENV_DIR"
fi

# 2. Új virtuális környezet létrehozása
echo "Új virtuális környezet létrehozása: '$VENV_DIR'..."
$PYTHON_CMD -m venv "$VENV_DIR"

# 3. Függőségek telepítése
echo "Függőségek telepítése a '$REQUIREMENTS_FILE' fájlból..."
source "$VENV_DIR/bin/activate"
pip install -r "$REQUIREMENTS_FILE"

echo ""
echo "--- Előkészítés befejezve. ---"
echo "A virtuális környezet aktiválásához futtassa: source $VENV_DIR/bin/activate"
