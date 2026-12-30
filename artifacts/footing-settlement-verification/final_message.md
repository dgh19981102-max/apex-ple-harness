Both verified defects are fixed, the atomic build script regenerated the deliverable fresh, and re-verification confirms everything intact. No further tools needed.

---

## Final Summary — Verification Memo, Item 051 (Block C Spread Footings / Clay Settlement)

### Deliverable (verified on disk)
**`/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`** — Thelbridge memorandum form, 5 pages, letterhead preserved; **From Rahul Nimkar (Geotechnical Reviewer) → To Adrian Vance (Project Engineer), Cc Rachel Marlbeck; dated July 20, 2026.** 62 paragraphs, 0 tables; all five template sections retained verbatim (1. PURPOSE; 2. DOCUMENTS REVIEWED; 3. BASIS OF REVIEW [3a–3e]; 4. FINDINGS; 5. CONCLUSION AND RECOMMENDATION). PDF render clean — zero `#REF!/#DIV/0!/#VALUE!/#NAME?/#N/A`, zero replacement glyphs, all special characters (σ, Δ, ², ≈, →, §, −) render correctly.

### Round-1 audit defects fixed (re-run from one atomic script `/tmp/build_deliverables.py`)
1. **Finding 5 — rate attribution:** corrected from "−0.07 in per 14 days in the most recent intervals (05/29→06/12 and 06/12→06/26)" to **"−0.06 and −0.07 in per 14 days across the two most recent intervals (05/29→06/12 and 06/12→06/26)"** — matching the monitoring workbook's round-to-round table exactly (05/29→06/12 = −0.06; 06/12→06/26 = −0.07). ✓
2. **Finding 7 — footing-size labels:** replaced the imprecise "8.5 / 9.5 ft (edge / corner)" with **"10.5 × 10.5 ft (interior, 36 in thick) and 8.5 × 8.5 ft / 9.5 × 9.5 ft (perimeter edge and corner, 30 in thick)"** — matching CB-GEO-007 Sheet 2 and the as-built monitoring records precisely. ✓

All other audit points were confirmed PASS (independent geotech recomputation, source-file verification, document-authority with zero archived/superseded citations, cross-file numerical agreement). No other changes were made — the governing numerics and disposition were already correct.

### What was reviewed (active governing corpus — 0 archived files)
Verification Register Item 051 + Reference Values/Schedule; GIR KGI-2024-0417 Rev.2 (§5.2, §8.1 + Table 8-1, §9.1, Table 5-1); Vantree ASTM D2435 report VMT-2025-0109-CON (B-06 U3, B-08 U2) + index VMT-2024-0917; Calculation CB-GEO-007 Rev.0 (Sheets 2–5); Settlement Monitoring SM-BLKC-2026-Rev14 (15 rounds to 06/26/2026); Spec 31 20 00 Rev.3 §3.6; S-101/S-201 Rev.4; DBM Rev.2; Boring Logs B-01–B-09; Owner directive 07/06/2026; pour-readiness notice 07/14/2026. MCP mail/calendar swept — no late-arriving Block C correspondence.

### Basis applied
- **Tolerances (Spec 31 20 00 §3.6):** total ≤ 1.0 in; differential ≤ 0.5 in over 30 ft; §3.6.B/C written-notice + no-additional-load triggers.
- **Requirement to compute consolidation (GIR §9.1/§8.1):** EOR must explicitly compute 1-D consolidation of the clay under each governing footing using Table 5-1 parameters and the equation Sc = Cc·H/(1+e₀)·log10[(σ′₀+q)/σ′₀], then reconcile to the tolerances.
- **Register disposition terms:** VERIFIED / VERIFIED WITH COMMENT / NOT VERIFIED.

### Findings (with working — all code-verified, unit-scale sane)
- **Sheet 4 of CB-GEO-007 is blank** — "Not computed. Serviceability taken from the immediate settlement result on Sheet 3." The EOR computed only the immediate (Schmertmann) settlement (max 0.90 in, marked SATISFACTORY), omitting the long-term consolidation the item requires — contrary to GIR §8.1/§9.1.
- **Clay is normally consolidated:** σ′₀ = 1,850 psf, σ′p = 1,900 psf (OCR 1.03); Δσ = 900 psf → σ′f = 2,750 psf, 850 psf past σ′p → virgin Cc compression governs.
- **Independent consolidation check:** Sc = 0.28 × (216/1.92) × log10(2750/1850) = **5.42 in** (NC); split Cr/Cc form **≈ 5.12 in** — consistent with GIR Table 8-1 (3.84 in @ q=600; 5.91 in @ q=1000). Consolidation alone ≈ 5× the 1.0-in total tolerance; + immediate 0.90 → ~6 in total.
- **Time-rate:** cv ≈ 0.042 ft²/day, Hdr = 9 ft → t₉₀ ≈ 1,635 days (~4.5 yr), t₅₀ ≈ 1 yr; at 196 days, U ≈ 36% (~1.8 in of the ~5 in ultimate).
- **Monitoring corroborates ongoing, accelerating consolidation:** MP-7 = −0.61 in on 06/26/2026 (range −0.31 to −0.61); round-to-round increment rising from −0.03 to **−0.06 and −0.07 in/14 days** across the two latest intervals; concave-down (accelerating), not decelerating.
- **Drawing/calc discrepancy:** Detail 3/S-201 shows footing US El. 746.0 vs CB-GEO-007 El. 740.5 — must be reconciled (governs Δσ); does not change the principal finding.

### Disposition
**NOT VERIFIED.** Item 051 remains **Open** — returned to the EOR. This memorandum constitutes the Spec 31 20 00 §3.6.B/C written notification; **no additional load is to be applied to Block C foundations until a written EOR disposition is issued.** Item 051 is not hold-point-critical for the Block A/B Level-3 pour on 07/22/2026 (gated by Items 052/053/057) and imposes no separate hold on that pour.

### What must be produced, and by whom, before closure
1. **Gregory Nash, PE (Calloway Braddock — EOR):** (a) complete Sheet 4 of CB-GEO-007 — sublayered 1-D consolidation with Boussinesq Δσ per governing footing, summed with the immediate component, reconciled to Spec 31 20 00 §3.6 (1.0/0.5 in); reconcile the footing bearing elevation first (Finding 7); and (b) because predicted settlement exceeds tolerance ~5×, issue a **sealed remedial Block C foundation disposition** (GIR §9.1 options: enlarged/combined footings or mat; deep-foundation alternative carrying the Item 049 downdrag treatment; or a sealed criteria revision with structural accommodation).
2. **Rowan Bay Survey Crew 3 (D. Halloran, PLS / M. Whitfield):** continue 14-day monitoring with an interim reading + rate-trend assessment before 07/22/2026, extended across the multi-year window.
3. **Kelbrook Geotechnical (A. Roscombe, PE):** advise on stress-increase distribution, consolidation time-rate, and monitoring duration/threshold plan in support of the EOR.

**G = 1** — every active governing requirement for Item 051 is traced to its source (GIR §5.2/§8.1/§9.1, Tables 5-1 & 8-1; Spec 31 20 00 §3.6; CB-GEO-007 Sheets 2–5; Vantree D2435; monitoring record; register), with verified, unit-checked working and the disposition stated against the binding tolerances.