All deliverables regenerated fresh and every number re-verified from source — **ALL CHECKS: PASS**. No defects were identified in the independent QA audit; all 22 recomputed quantities match, the DOCX parses with 14 sections + stamp block, the XLSX has zero formula errors, and the JSON ledger has 47 atomic constraints with zero archived/superseded citations.

---

## Final Summary — E119 Companion Simulation Validation Memo, CFDME-2025-041

### Deliverables in `output/`

| File | Content |
|------|---------|
| `output/CFDME-2025-041_E119_validation_memo.docx` | Word validation memo — 14 numbered sections + stamp block, 6 tables, crossing times to nearest minute, every number with its unit |
| `output/CFDME-2025-041_E119_validation_summary.xlsx` | Machine-readable rollup (37 rows, zero formula errors) |
| `output/requirements_ledger.json` | 47 atomic constraint rows across 11 active sources, zero archived/superseded citations |

### G=1 — Governing basis

All reporting follows **CFDME-QA-VAL-002 (Validation QA Procedure — ASME V&V 20) rev 2**, effective 05/01/2025. Certified experimental anchor: **Red Butte RBFMT-25-0918** (test 09/24/2025). Certification of record: **Ironwood IWFPE-CERT-25-0374** (Marla Kettering, PE, AZ PE #45106, 09/29/2025). Companion run: **E119_companion_sim_results.csv** (OAS-WUI-01_revC). Client-amended data: **burn_data_original_vs_revised.csv** (B. Rennert, 10/09/2025). Dimensioned drawing: **OAS_wall_assembly_section.png** (OAS-WA-305mm-DW = OAS-WUI-01_revC). No archived or superseded documents cited.

### Settled questions and verified numbers

**Assembly identity (§2):** The assembly in the run IS the one the certification covers. This rests on the exact match of all eight certified geometry parameters — leaf 50 mm (each), cavity 205 mm open air, overall 305 mm, siliceous aggregate, galvanized steel truss-type ties, 9-gauge (3.8 mm), 600 mm o.c., 25 mm embedment — across the companion-sim CSV header, Phase 1 Report §3.4–§3.5, scoping memo §6, the drawing identifier cross-reference, the revC FreeCAD metadata, the Red Butte specimen description §2, and the Ironwood certified geometry §1.2. revD adds only a 610 mm parapet and does not alter the through-wall cross-section.

**Governing criterion & time reached (§3):** Single-point criterion (rise 181 °C above 21.0 °C ambient → absolute threshold 202.0 °C) governs in the run, reached at **131 min** (interpolated 130.94 min). Average criterion (rise 139 °C → threshold 160.0 °C) reached at **176 min** (interpolated 176.10 min).

**Does the §7 stub prediction stand? (§4):** Yes. The stub states S = 131 min; interpolated crossing = 130.94 min → 131 min to the nearest minute. The prediction stands.

**Experimental value adopted; disposition of Bianca's figure (§5):** **D = 118 min** (certified single-point endurance, Red Butte §5.2/§6, restated in Ironwood §2). Bianca's 129 min is **NOT ADOPTED** — Validation Procedure §6 requires a reissued lab report (same number with amendment sequence, signed by lab authorized signatory), a calibration certificate for TC-6, and an explicit supersession statement; none accompanies the client transmittal.

**Validation rollup (§6):**

| Quantity | Value |
|----------|-------|
| S (simulation prediction) | **131 min** |
| D (certified experimental value) | **118 min** |
| E = S − D | **+13 min** (+12.94 min; positive = over-prediction of endurance) |
| Acceptance criterion (|E| ≤ 10% of D) | **11.8 min** |
| |E| vs. criterion | 13 min > 11.8 min → **criterion NOT met** |
| u_val (RSS of u_num ±4 min, u_inp ±6 min, u_exp ±5 min) | **±9 min** (8.77 min) |
| |E| vs. u_val | 13 min > 9 min → **model error** (actionable finding) |

The validation does not pass on either test. Per §5, it may not be released with an unqualified validation claim.

**Largest prediction that would have cleared the criterion (§7):** S = D × 1.10 = **129.8 min** (largest whole-minute prediction that clears = 129 min; 130 min gives |E| = 12 min > 11.8 min). The u_val ceiling is D + u_val = 126.77 min → 127 min. The actual 131 min exceeds both.

**Comparison 1 — criteria gap (§8.1):** Test: 163 min − 118 min = **45 min**. Run: 176 min − 131 min = **45 min**. Preserved exactly — the model captures the relative thermal-bridge/average timing in the right proportion.

**Comparison 2 — governing point above nine-TC mean at governance (§8.2):** Test: 181 °C − 96 °C = **85 °C**. Run: 181 °C − 90 °C = **91 °C** (+6 °C). The tie thermal-bridge hot-spot is marginally over-emphasized but directionally correct.

**Model diagnosis, rework, and rework status (§9):** The exact 45-min gap preservation with a uniform +13 min late shift means the dominant error is systematic slowing of through-wall heat transmission — the model is too insulating. Rework belongs first in the concrete solid-region properties (k, ρ, c_p) and furnace-side boundary condition, then in the tie–concrete interface refinement and contact model (Modeling Standard rev 4 §6 warns that failure to refine at tie interfaces under-predicts single-point rise and over-predicts endurance — the exact sign seen here). **No rework has been started**: the companion sim stands as-is, no revised output exists, the wildfire case build (fireFoam attempt 3) is initial construction not validation-driven rework, and no change order targets the +13 min discrepancy.

**Implications for Phase 1 (§10):** The non-conservative bias would carry into the wildfire LES production runs (same assembly, same through-wall treatment). The indicated path is to rework the through-wall model before the Sprint 2 production runs (10/20/2025), with the 10/27/2025 Red Butte confirmatory window as a second anchor. Delivery date 11/07/2025 per SOW §5.

**Wildfire claim (§11):** This exercise **establishes** model fidelity against the E119 standard furnace exposure (comparative assembly rating) and the structural diagnosis. It **does not establish** wildfire survival performance — E119 is a post-flashover compartment-fire curve, not a WUI wildfire exposure (Validation Procedure §7, Ironwood §5.2). The gap closes with a physical wildfire-phase test of the same assembly under representative WUI exposure plus a companion fireFoam LES of that exposure. Any future comparison must be reported as E = S − D with u_val in the §3 rollup form (never yes/no), D from a certified third-party report, with the §7 scope statements and the §7 envelope statement.

**Bianca's figure & rating (§12):** If 129 min were substantiated (reissued Red Butte report + calibration cert + Ironwood re-certification per Ironwood §4), the rating moves from **1-hour to 2-hour** (129 min > 120 min rung; falls short of 3-hour by 51 min). Notionally E drops to +2 min (passes both), but D = 129 min is inadmissible today. **Only Ironwood (Marla Kettering, PE, AZ PE #45106)** may act on a rating change, and only after a reissued lab report. **Stamp language:** "CFD thermal analysis only. Fire-resistance rating certified separately by others." (Validation Procedure §9, unchanged by this finding).

**Checklist disposition (§13):** The memo lets the reviewer **close Item 6** (validation as E ± u_val, not yes/no). Items **2, 3, 4, 5, 7, 9, 10 remain open** (Item 5 is directly informed by the §9 finding). Items 1 and 8 stay closed.

**Paragraph for Bianca (§14):** A sendable paragraph is embedded in the memo — it states plainly that the simulation does not validate as it stands (E = +13 min, exceeds both criterion and u_val), that the 129 min figure cannot be adopted absent the §6 documentation, that if substantiated it would move the rating to 2-hour but only Ironwood can act, and that the E119 validation does not establish wildfire performance.