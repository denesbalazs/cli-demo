# Konzisztens Konferencia - Kontextusmérnökség Demo

Ez a projekt egy komplett, futtatható VS Code környezetet biztosít, amely a **kontextusmérnökség (Context Engineering)** orvosi alkalmazását demonstálja. A rendszer fiktív betegadatokat tartalmazó CSV fájlt dolgoz fel, és a Google Gemini API segítségével generál betegbarát összefoglalókat és adminisztratív vázlatokat.

## Előfeltételek

- **VS Code**: A projekt futtatásához ajánlott.
- **Python 3.11+**: Telepítve kell lennie a gépen.
- **Google API Kulcs**: Szükséges egy érvényes Google Generative Language API kulcs.

## Telepítés és Futtatás (VS Code)

1.  **Klónozza a projektet**:
    ```bash
    git clone <repository_url>
    cd context-engineering-demo
    ```

2.  **Hozza létre a virtuális környezetet**:
    A projekt tartalmaz egy `run_fresh_env.sh` scriptet, ami automatikusan létrehozza a virtuális környezetet (`.venv`) és telepíti a szükséges csomagokat.
    ```bash
    bash scripts/run_fresh_env.sh
    ```
    Ez a script törli a meglévő `.venv` könyvtárat, ha létezik, és újratelepít mindent.

3.  **Állítsa be az API kulcsot**:
    - Hozzon létre egy `.env` fájlt a projekt gyökerében a `.env.example` alapján.
    - Másolja bele a `GOOGLE_API_KEY` változót, és adja meg az érvényes API kulcsát.
    - Opcionálisan beállíthatja a `SAMPLE_N` változót a feldolgozandó sorok számának korlátozására (alapértelmezett: 20).

    **.env fájl tartalma:**
    ```
    GOOGLE_API_KEY=AIzaSy...
    SAMPLE_N=20
    ```

4.  **Futtassa a demo pipeline-t**:
    A `run_demo.sh` script elvégzi a teljes folyamatot:
    - Betölti a környezeti változókat a `.env` fájlból.
    - Futtatja az adat-előkészítést (`prepare_sample.py`), ami létrehozza a `demo_input_sample.csv` fájlt.
    - Futtatja a Gemini API hívásokat és a jelentésgenerálást (`run_generation.py`).
    - Az eredményt a `jelentesek.csv` fájlba írja.
    - Kiírja a generált jelentés első néhány sorát.

    ```bash
    bash scripts/run_demo.sh
    ```

## Hibaelhárítás

- **Rate Limit (Túl sok kérés)**: Ha `429 Too Many Requests` hibát kap a Gemini API-tól, várjon pár percet, vagy csökkentse a `SAMPLE_N` értékét az `.env` fájlban. A kliens automatikus újrapróbálkozással (exponential backoff) kezeli az átmeneti hibákat.
- **Hálózati problémák**: Győződjön meg róla, hogy stabil internetkapcsolattal rendelkezik. A script jelzi, ha nem sikerül elérni a Google API-t.
- **Python verzió**: Ellenőrizze, hogy a `python3` parancs a 3.11-es vagy újabb verzióra mutat-e (`python3 --version`).

## Etikai megjegyzés

Ez a projekt kizárólag demonstrációs célokat szolgál, és **fiktív, generált adatokat** használ. Valódi páciensadatok (PHI - Protected Health Information) kezelése szigorú adatvédelmi szabályokhoz (pl. GDPR, HIPAA) kötött. A generált szövegek tájékoztató jellegűek, nem minősülnek orvosi diagnózisnak vagy terápiás javaslatnak.
