Both verified defects are fixed and all deliverables regenerated fresh and re-verified.

## Corrections applied (verified against TM-22-500041 Conditions of Approval source)

**Defect 1 — `requirements_ledger.json` row C-08 (and memo coverage set):** Irrigation-demand-worksheet requirement re-cited from "TM COA Condition 27" → **Condition 28** ("An irrigation demand worksheet shall be submitted… updated to reflect any revision to the planting palette prior to landscape approval" — 4th bullet under E. Landscape, Conds. 25–28). Condition 27 actually governs turf-placement compliance documentation.

**Defect 2 — `requirements_ledger.json` row C-10 and memo PDF §3:** The tree-in-easement/dry-utility rule re-cited from "TM COA Cond. 24" → **L-1 General Note 12** (the actual authority for the tree-in-dedicated-utility-easement prohibition — no TM condition addresses trees in easements) **+ TM COA Condition 23** (dry-utility/joint-trench coordination; composite plan and recorded easements — 3rd bullet under D. Utilities, Conds. 21–24). Condition 24 actually governs backflow prevention/meter sizing/cross-connection control. The memo §3 bullet and the sources footer were corrected in lockstep; the footer coverage set now reads "Cond. 9, 14, 23, 26 & 28."

## Re-verification results
- JSON: C-08 = "TM COA Condition 28" / source "Cond.28"; C-10 = "L-1 General Note 12 (tree-in-easement prohibition) / TM COA Cond. 23" / source "Cond.23". Stale-citation check across C-08/C-10: **NONE**.
- Full-text sweep of PDF, JSON, and MD for any residual "Condition 24/27" or "Cond. 24/27": **NONE in PDF, NONE in JSON, NONE in MD**.
- XLSX: 4 sheets, 0 formula cells, parses cleanly.
- All four files regenerated from the single atomic build script (`/tmp/build_deliverables.py`), timestamps refreshed; no partial/broken outputs on disk.

## Final deliverables (`output/`)
- `Memo_to_Callaway_L4_StreetTree_2026-10-31.pdf` — memo to Garrett Nokes / Callaway for your signature, dated 10/31/2026 (4 pp), citations corrected.
- `Memo_to_Callaway_L4_StreetTree_2026-10-31.md` — markdown source.
- `DSR_Ph3_L4_StreetTree_Impact_Analysis.xlsx` — impact summary, frontage/tree count, revised irrigation demand, gating checklist (0 formula errors).
- `requirements_ledger.json` — 16 atomic constraint rows, G=1 traceability restored (correct active-source citations, 0 archived/superseded cites).

## Substance (unchanged; hard-constraint recomputation confirmed by your audit)
- L-4 requires 1 medium-canopy tree / 20 lf (Title 30 §30.64.030(k)): 4,160 lf → **208 required, 58 shown, +150 shortfall**.
- Irrigation demand 74→224 trees: **3.29 → 4.21 ac-ft/yr (+0.92)** (TM Cond. 28 worksheet must be reissued).
- Bond: +$72,750 (trees) + $1,875 (emitters) + root barriers (no current line item) on the $5,357,000 sealed basis (Advisory A-6 / TM Cond. 9).
- **Decisive gate:** TM Condition 14 — a 3.6× streetscape-canopy increase is a material change; written Marchetti determination by 11/10 on whether a TAB/PC hearing is required governs whether 11/30 is commit-able. If yes, recommend bifurcated resubmittal to protect the NRS 278.360 statutory present-by (~12/23/2026, 5-day margin to the 12/18 target).
- **Conditional commit to 11/30** if (a) Planning confirms no hearing by 11/10 and (b) the 11/22 internal gate clears (L-2/L-1 revisions, re-sealed irrigation worksheet + water budget, re-sealed Engineer's Estimate, B-04 fee confirmation, sealed L-1–L-4, plus client-pending L-2/L-3 items by 11/07 & 11/13).

G=1 restored: every binding clause now cites the correct active governing condition (TM Conds. 9, 14, 23, 26, 28; Title 30 §30.64.030(j)/(k); Shade Guidance CP-PW-GM-2025-04; CC-PW 10/09 comments + Advisories A-3/A-6; NRS 278.360).