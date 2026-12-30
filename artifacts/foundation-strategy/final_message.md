## Final Submission Summary

**Deliverable:** `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` (28,399 bytes, 6 files at archive root)

### Six Files

1. **`foundation_geometry.json`** — Revit BIM parameter file with `"project"` and `"pads"` wrapper keys. All 6 pads × 6 foundations = 36 foundations. q_net/q_allow in ksf. All pads at 42 in bearing depth in Stratum I.

2. **`ground_improvement_plan.json`** — ns=10, pier dia=30 in, 2 rigs mobilised ($80,000), 4 pads improved (CR-P1, CR-P2, CR-P4, CR-P6), rig assignments RIG-1=[P1,P2], RIG-2=[P4,P6], 1 modulus test per improved pad.

3. **`foundation_schedule.xlsx`** — 36 rows on owner's template, one per foundation.

4. **`foundation_feasibility_matrix.md`** — Per-pad feasibility with demand, bearing check, settlement, stability, governing constraint, and cost of both alternatives.

5. **`constraint_register.xlsx`** — 96 rows on owner's template with real document/clause citations.

6. **`design_basis.md`** — Opens with fenced ```json block, then narrative.

### Verified Numerical Results

**Campus programme:** P1, P2, P4, P6 improved; P3, P5 spread-only.
- **Total cost: $451,342** (footings $333,342 + mobilization $80,000 + modulus tests $38,000)
- **Rigs mobilised: 2** (each serves ≤2 pads per Kettleridge scheduling terms)

**Per-pad decisions:**
| Pad | Decision | Spread Cost | Improved Cost | Governing Constraint |
|-----|----------|-------------|---------------|---------------------|
| CR-P1 | IMPROVED_SPREAD | ∞ (infeasible) | $79,242 | SETTLEMENT |
| CR-P2 | IMPROVED_SPREAD | ∞ (infeasible) | $80,396 | SETTLEMENT |
| CR-P3 | SPREAD | $42,504 | $40,302 | BEARING |
| CR-P4 | IMPROVED_SPREAD | $67,226 | $31,741 | BEARING |
| CR-P5 | SPREAD | $22,938 | $31,882 | BEARING |
| CR-P6 | IMPROVED_SPREAD | $229,931 | $76,520 | SETTLEMENT |

P1/P2 spread infeasible: Stratum I Es (110/85 ksf) too weak for wall footing settlement ≤1.0 in.
P4 improved chosen: saves $35,485 vs spread, exceeding $9,500 test cost.
P3/P5 spread: improved alternative costs more than spread.

**Concrete (most restrictive of F/W/C/S exposure classes, UFGS 03 30 00):**
- P1: 4000 psi, wcm≤0.50 (S1 governs)
- P2: 4500 psi, wcm≤0.45 (S2 governs)
- P3: 4000 psi, wcm≤0.50 (W1/C1 governs)
- P4: 4000 psi, wcm≤0.50 (S1 governs)
- P5: 5000 psi, wcm≤0.40 (F3 governs)
- P6: 4500 psi, wcm≤0.45 (S2 governs)

**Frost:** AFI=556 °F-days (1981-2010, station USC00444909 Lincoln VA), >500 threshold → 42 in bearing depth for all pads. Superseded 1951-1980 value (491 °F-days) set aside per AHJ Amendment 3.

**Bearing capacity:** Hansen method (least Nγ=7.94 of Hansen/Meyerhof/Vesic), FS from UFC Table 2-3 (3.5/3.0/2.5 by occupancy). Groundwater correction per EM 1110-1-1905 Eq 1-6. All q_net ≤ q_allow verified.

**Settlement:** Layered elastic compression, 2:1 stress distribution, 0.25 ft layers, depth=max(4B,40ft). All ≤1.0 in. Angular distortion ≤1/500 verified for all pads.

**Aggregate piers:** ar≥0.33 enforced (GEC13 §4.2.1), top-of-pier stress ≤18,000 psf enforced, treatment depth 8-25 ft. Pier diameter 30 in, min clear spacing 1.0 ft.

**Shear wall stability (all W1):** Sliding FS≥2.0 (all pass, 2.82-3.48). Overturning e≤B/6 (all pass). Uplift FS≥1.0 (all pass, 3.03-4.01).

**G=1: All HARD constraint families satisfied and registered in constraint_register.xlsx (96 rows).**