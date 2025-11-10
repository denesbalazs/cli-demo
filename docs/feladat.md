You are a senior Python engineer and technical writer. Generate a complete, runnable VS Code project that demonstrates **Context Engineering** for medical use cases from a CSV of patient-like records. The project must be **free to run** using the **Google Generative Language API (Gemini, REST v1beta)** with an **environment variable `GOOGLE_API_KEY`**. Target environment: **macOS (Apple Silicon / M1)**, Python 3.11+. The user will run it in **VS Code terminal**.

## GOAL
Create a reproducible pipeline that:
1) reads a large CSV (≈5000 rows) with Hungarian headers (see schema),
2) cleans and normalizes fields (BP swap, BMI, plausibility flags),
3) builds a concise **Hungarian clinical note** per row as **model input context**,
4) applies **Context Engineering templates** (ROLE/GOAL/CONSTRAINTS/OUTPUT) for:
   - A) **Patient-friendly summary** (<=100 words, empathic),
   - B) **Administrative discharge outline** (structured, headings),
5) batches calls to Gemini REST with retry/backoff,
6) writes outputs to `jelentesek.csv`,
7) is easy to run live in a 45-min demo (sample 10–30 rows by default).

## INPUT CSV SCHEMA (Hungarian headers)
- Név, Nem, Születési év, Vizsgálat típusa, Vizsgálat dátuma, Vizsgálat hossza (perc),
  Testmagasság (cm), Testsúly (kg), Vérnyomás, Pulzus, Krónikus betegség, Kezelés típusa,
  Lakhely, Dohányzás, Alkoholfogyasztás, Fizikai aktivitás, Vizsgálat eredménye
Notes:
- Some values can be odd (e.g., "108/112" blood pressure = diastolic> systolic); fix by swapping.
- The file might be CSV, TSV, or semicolon-separated; auto-detect the separator.
- Build derived fields: age (year-based), BMI (and BMI category), quality flags.

## CONTEXT ENGINEERING (use exactly these Hungarian templates)
### Template A – Patient-friendly summary (≤100 words)
ROLE: Kórházi kommunikációs asszisztens vagy.
GOAL: Írj beteg számára közérthető, empatikus összefoglalót magyarul, legfeljebb 100 szóban.
CONSTRAINTS:
- Ne adj diagnózist vagy terápiás utasítást.
- Ne használj latint és rövidítéseket.
OUTPUT_FORMAT:
- 3 rövid bekezdés: [Mi történt?] [Mit találtunk?] [Mi a következő lépés?]
KONTEXTUS:
{klinikai_jegyzet}

### Template B – Administrative outline (structured)
ROLE: Klinikai adminisztrátor vagy.
GOAL: Hivatalos, tömör zárójelentés-vázlat magyarul.
CONSTRAINTS:
- Nincs diagnózis/kezelési döntés; ne adj terápiás tanácsot.
- Legyen formális, felsorolásokkal.
OUTPUT_FORMAT:
- Címek: [Vizsgálat] [Életfunkciók] [Kórelőzmény] [Életmód] [Eredmény] [Megjegyzés]
KONTEXTUS:
{klinikai_jegyzet}

## FUNCTIONAL REQUIREMENTS
- **Separator auto-detect**: try `\t`, `;`, `,` (pandas, engine='python'); require ≥8 columns.
- **BP parse**: "sys/dia" → tuple; if dia>sys swap; keep ints; accept whitespace.
- **BMI**: kg / (cm/100)^2, 1 decimal; category: alacsony <18.5; normál 18.5–24.9; túlsúly 25–29.9; elhízás ≥30.
- **Quality flags** (string, comma-separated): mark outliers:
  - height <120 or >220 (magasság-szélső)
  - weight <35 or >250 (tömeg-szélső)
  - pulse <40 or >200 (pulzus-szélső)
  - duration <5 or >180 (időtartam-szélső)
  - BP diastolic>sys originally (BP-fordított)
- **Clinical note builder (Hungarian)**: 2–5 mondat, az alábbi elemekből:
  - „{Név}, {Nem}, {életkor} éves, {Lakhely}.”
  - „Vizsgálat: {típus} ({dátum}), időtartam: {perc} perc, eredmény: {Vizsgálat eredménye}.”
  - „Életjelek: Vérnyomás: {sys}/{dia} Hgmm, Pulzus: {pulzus}/min.” (ha elérhető)
  - „Testmagasság: {cm} cm, testsúly: {kg} kg, BMI: {érték} ({kategória}).”
  - „Krónikus állapot: {Krónikus betegség}. Kezelés típusa: {Kezelés típusa}. Életmód: dohányzás={Dohányzás}, alkohol={Alkoholfogyasztás}, aktivitás={Fizikai aktivitás}.”
- **Sampling**: default `SAMPLE_N=20` rows from full dataset (seeded), configurable via env or CLI arg.
- **Gemini REST**: `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent`
  - Headers: Authorization: Bearer $GOOGLE_API_KEY, Content-Type: application/json
  - Payload: {"contents":[{"parts":[{"text": "<prompt>"}]}]}
  - Parse: `candidates[0].content.parts[0].text`
  - Retries with exponential backoff (1s, 2s, 3s), graceful errors.
- **Outputs**:
  - `demo_input_sample.csv` (sample + derived columns)
  - `jelentesek.csv` (original columns + klinikai_jegyzet + beteg_osszefoglalo + admin_vazlat + quality_issues)
- **No PHI**: add clear warnings; assume demo/fictitious data.
- **Performance**: synchronous batching fine for 10–30 rows; keep code simple but robust.

## PROJECT STRUCTURE (generate exactly these files, with code blocks)

context-engineering-demo/
├─ README.md
├─ requirements.txt
├─ .env.example
├─ src/
│  ├─ config.py
│  ├─ io_utils.py
│  ├─ quality.py
│  ├─ note_builder.py
│  ├─ templates.py
│  ├─ gemini_client.py
│  ├─ prepare_sample.py
│  └─ run_generation.py
├─ scripts/
│  ├─ run_demo.sh
│  └─ run_fresh_env.sh
└─ data/
└─ (place your CSV here) betegadatok.csv

### File details (must include full content for each):
- **README.md**: Hungarian quickstart (VS Code), .env usage, commands, troubleshooting (rate limit, network), ethics note.
- **requirements.txt**: `pandas`, `python-dotenv`, `requests`.
- **.env.example**: `GOOGLE_API_KEY=`, `SAMPLE_N=20`.
- **src/config.py**: env loading, constants (API URL, model, sample_n), project paths.
- **src/io_utils.py**: auto-sep CSV reader; safe int; save CSV.
- **src/quality.py**: parse_bp, bmi, bmi_cat, quick_quality_flags.
- **src/note_builder.py**: build_clinical_note(row) → str (Hungarian).
- **src/templates.py**: the two exact templates (A/B) above.
- **src/gemini_client.py**: post prompt, retries/backoff, parse response; error strings on failure.
- **src/prepare_sample.py**: read full CSV, add `quality_issues` + `klinikai_jegyzet`, sample N rows → `demo_input_sample.csv`.
- **src/run_generation.py**: load sample, call template A and B per row, add columns `beteg_osszefoglalo`, `admin_vazlat`, write `jelentesek.csv`.
- **scripts/run_demo.sh**: end-to-end: create venv (if missing), install reqs, load `.env`, run prepare + generation, print head of output. Check Mac (bash).
- **scripts/run_fresh_env.sh**: convenience script to rebuild clean venv.
- All Python modules: **type hints**, docstrings (HU), clear logging prints (HU minimal), PEP8.

