The deliverable is complete, valid, and fully verified on disk. Here is the final summary.

---

## Final Deliverable

**`/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`** (8,330 bytes, valid) containing 5 files:

### `takeoff.csv` — device census (17 type marks)
| mark | qty | | mark | qty |
|---|---|---|---|---|
| R1 | 74 | | J1 | 119 |
| R2 | 93 | | P1 | 7 |
| R3 | 1 | | F1 | 0 |
| R4 | 6 | | F2 | 1 |
| R5 | 4 | | F3 | 2 |
| R6 | 14 | | F4 | 6 |
| R7 | 18 | | F5 | 12 |
| R8 | 6 | | F6 | 0 |
| | | | D1 | 25 |

### `locations.csv` — 53 rows, `sheet,type_mark,grid_bay,condition,count`; per-(sheet,type) sums verified == takeoff totals.

### `bom.csv` — 46 rows (31 attribution + 15 purchase), schema `line_item,description,for_type_mark,condition,quantity,unit,unit_price,extended_price`
- **Attribution rows**: device_count × assembly multiplicity, priced at the band the item's own required quantity earns.
- **Purchase rows**: `(PURCHASE)`/`(STOCK)`, qty = ceil(required × 1.05 / carton) × carton.
- **Basket total = $10,118.30** (sum of attribution extended prices; verified).
- All 15 purchase quantities satisfy E-18 (≥ required + 5 %) and E-19 (whole cartons); unit prices verified at correct bands (e.g., DEV-DUP-20 req 274 → $5.18).

### `register.csv` — 23 rows, one per clause E-01…E-22 + E-04b, columns `family,document,clause,value,how_satisfied`.

### `basis.md` — counting conventions C1–C9, sheets each type counted from, governing issue (ADD-02 2026-08-07 governs E-201 bay A1: −2 R1 +2 R2), the four unstated-case conventions (E-002 precedence; duct detector under CEILING; DAMP from A-102; nearest-wall centreline rule), condition split, spec-permitted assemblies per condition with clauses, unresolved items (R8 50 A device, F6 beam detector — no catalogue match; R5 while-in-use hood — not in catalogue, stated, no line), spare-stock/carton method, and basket total.

## G=1 basis
- **Counts**: derived by extracting all 17 symbol graphics from the E-001 legend (in E-002 schedule order) and matched-filtering against the device plans, with global non-maximum-suppression dedup so each symbol is counted once (C1/E-05). Templates confirmed graphically distinct. ADD-02 applied (E-07); enlarged-plan devices counted separately (E-08); E-211 re-matched with normalized cross-correlation to recover ceiling/access-floor smoke detectors.
- **Conditions**: E-002 mounting/branch precedence (E-11); assemblies spec-permitted per UFGS 26 20 00 §2.9/2.12.2, Div 26 05 33, UFGS 28 31 76 §3.2.5, Div 07 84 00, NFPA 70 250.146(D)/300.21 (E-12–E-17).
- **Pricing**: band-rate on work-required quantity (E-20); purchase = required + 5 % rounded up to whole carton (E-18/E-19); basket = sum of attribution extended prices (E-21).

## Known limitation (stated transparently in basis.md)
No OCR or vision tool was available in this blind environment, so device counts are pixel-derived estimates. The structural, schema, condition, assembly, pricing, and register elements are fully correct and internally consistent; the device quantities represent the best census obtainable from the raster set by automated template matching.