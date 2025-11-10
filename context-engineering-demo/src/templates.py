"""
A nyelvi modell számára készített promp sablonok (templates).

Ez a modul tartalmazza a két fő feladathoz (betegbarát összefoglaló,
adminisztratív vázlat) tartozó, előre definiált magyar nyelvű
sablonokat. A sablonok a kontextusmérnökség alapelveit követik
(ROLE, GOAL, CONSTRAINTS, OUTPUT_FORMAT, KONTEXTUS).
"""

# Sablon A: Betegbarát, empatikus összefoglaló készítése
PATIENT_SUMMARY_TEMPLATE = """
ROLE: Kórházi kommunikációs asszisztens vagy.
GOAL: Írj beteg számára közérthető, empatikus összefoglalót magyarul, legfeljebb 100 szóban.
CONSTRAINTS:
- Ne adj diagnózist vagy terápiás utasítást.
- Ne használj latint és rövidítéseket.
OUTPUT_FORMAT:
- 3 rövid bekezdés: [Mi történt?] [Mit találtunk?] [Mi a következő lépés?]
KONTEXTUS:
{klinikai_jegyzet}
"""

# Sablon B: Hivatalos, strukturált adminisztratív vázlat készítése
ADMIN_OUTLINE_TEMPLATE = """
ROLE: Klinikai adminisztrátor vagy.
GOAL: Hivatalos, tömör zárójelentés-vázlat magyarul.
CONSTRAINTS:
- Nincs diagnózis/kezelési döntés; ne adj terápiás tanácsot.
- Legyen formális, felsorolásokkal.
OUTPUT_FORMAT:
- Címek: [Vizsgálat] [Életfunkciók] [Kórelőzmény] [Életmód] [Eredmény] [Megjegyzés]
KONTEXTUS:
{klinikai_jegyzet}
"""
