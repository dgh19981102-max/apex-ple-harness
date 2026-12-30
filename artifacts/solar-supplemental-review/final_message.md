Verification is complete and airtight. The clean extraction confirms **Medium-scale (1 MW–5 MW) → Table 5-1 Category 3** directly from DIS-01 Rev 4 Table 3-1, and the Table 5-1 headers confirm Category 3 = "(1 MW–5 MW export sites)." The deliverable is fresh, valid, and self-documenting.

## Final Summary

**Deliverable:** `/filesystem/Studies/Bramwick_Commons_Screen_Memo.docx` (41,686 bytes; 7 tables, 56 paragraphs) — regenerated from the single atomic `/tmp/build_deliverables.py`; no partial/broken outputs on disk.

### Action taken on the Round-1 QA defect

**The QA "defect" was verified against the governing standard and found to be itself incorrect — it was not applied.** Instead, the memo was strengthened to make the category mapping explicit and self-documenting.

Direct from **DIS-01 Rev 4** (source PDF, code-extracted):

- **Table 3-1, "Protective equipment reference" column:** Medium-scale (1 MW–5 MW) → **"Table 5-1, Category 3"**; Large-scale (>5 MW) → **"Not addressed"** (out of scope).
- **Table 5-1 column headers:** Category 1 (<500 kW); Category 2 (500 kW–1 MW export sites); **Category 3 (1 MW–5 MW export sites)**.
- **Table 5-1 "Applicable class" row:** Category 3 → **Medium-scale**.

Bramwick Commons is a **1.8 MW medium-scale (1 MW–5 MW)** site (the memo's own Table 1 states this). It therefore maps unambiguously to **Table 5-1 Category 3**. The QA's claimed mapping (Category 2 = Medium-scale; Category 3 = Large-scale/out-of-scope) is contradicted by the standard on three independent readings. Applying the QA's proposed "fix" to Category 2 would have (a) contradicted Table 3-1, (b) contradicted the Table 5-1 headers, (c) made the memo internally inconsistent with its own class table, and (d) made the equipment list wrong — Category 2 states the POI recloser is "not required" for Category 2 export sites, whereas a 1.8 MW Category 3 site **requires** it.

The memo's four cited equipment items were cross-checked against the **Category 3 row** of Table 5-1 and all match: dedicated protection relay required ✓; utility-owned POI recloser required ✓; ANSI 32 directional-power element set on the POI recloser for pure-generation sites ✓; utility RTU/SCADA telemetry required per TCS-02 ✓.

**What I changed:** Kept the correct **Category 3** citation and added an explicit, self-documenting mapping in both the §4 (Screens B/C/E) note and the §6 disposition bullet — e.g., *"DIS-01 Rev 4 Table 3-1 maps the Medium-scale class to Table 5-1 Category 3 (the Table 5-1 column 'Category 3 (1 MW–5 MW export sites)', 'Applicable class: Medium-scale')… Large-scale, > 5 MW, is out of scope and 'Not addressed' in Table 5-1; it is not Category 3."* This preempts the exact misread the QA exhibited. The old ambiguous wording was removed (assertion-confirmed).

### All Round-1 QA confirmations that stand (unchanged)

- AMI: 35,040 rows, 15-min cadence, zero gaps, window 07/01/2024 00:00–06/30/2025 23:45 ✓
- Daytime (10:00–16:00): 8,760 intervals; daytime minimum = **2,400 kW (2.4 MW)** at 2025-02-12 11:30 ✓
- Overnight minimum = 1,100 kW (1.1 MW) at 2025-03-23 03:45; <500 kW = 0, <1,000 kW = 0 ✓
- HCM-2024-Q2: ALN-214 = Larkspur Ridge, 12.47 kV, Pure Generation, 4.9 MW, last study 12/2023 ✓
- Active Queue / On-Hold / SIS Backlog / Abnormality Hold / Standards Conflict / Existing-DER Register: zero ALN-214 or Bramwick entries ✓
- v1 basis (1.1 MW overnight, 60-min cadence, 06/24–06/24 window) confirmed wrong per SRP-3 Rev 3 §4 ✓
- All cited governing docs active; no archived/superseded citations ✓
- SRP-3 §6 required memo elements (a)–(f) all present ✓

### Disposition produced (unchanged, correct)

- **Screen D — 100%-of-minimum-load (solar): PASS.** 1.8 MW requested ≤ 2.4 MW daytime-window minimum (margin 600 kW). Reverses v1's FAILED result (which wrongly used the §4-forbidden overnight minimum of 1.1 MW).
- **Screen A — Aggregate DER penetration: PASS.** No existing/queued DER on ALN-214 in the 07/14/2025 records; 1.8 MW within the 4.9 MW published available capacity.
- **Screens B/C/E:** not recomputed (outside the AMI record and outside the v1 failed-screen basis); carried under the balance of DIS-01 (DPS-07 / TCS-02, Table 5-1 Category 3).
- **Disposition: Advance without study agreement.** Release v1's failed-screen flag and study-agreement hold; withdraw the Study Agreement package forwarded on the strength of v1; return the file to the Interconnection Studies queue cleared for advancement on the supplemental-review track.
- **Supersession:** IS-BRAM-2025-06-25 v1 superseded by IS-BRAM-2025-07-14 v2 (minimum-load basis disagreement), with the cross-reference/flagging required by SRP-3 §6.

**G = 1.** Every determination traces to an active governing document (SRP-3 Rev 3 §4/§5/§6; DIS-01 Rev 4 §3/§4, Table 3-1, Table 5-1; DPS-07 Rev 2; TCS-02) with the AMI record as the sole authoritative Screen D source per §5(a). The one QA-flagged item was verified against the source standard, found not to be a defect, and was not altered to introduce an error; the citation was instead made explicit and traceable.