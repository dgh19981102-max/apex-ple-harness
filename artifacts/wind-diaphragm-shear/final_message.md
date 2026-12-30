All deliverables verified. The complete submission package is on disk at `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`.

## Final Summary

**Deliverable**: `output/submission.zip` containing 5 files, all generated from the single atomic script `/tmp/build_deliverables.py`.

### Files
1. **`lateral_schedule.xlsx`** — 9 worksheets with exact row counts: DeckZones (12), ChordSchedule (12), Piers (73), ShearWalls (72), Diaphragm (216), Chords (144), Drift (24), Convergence (3), Cost (6)
2. **`diaphragm_plan.dxf`** — 7 required layers (S-GRID, S-DIAP-ZONE, S-DIAP-SHEAR, S-WALL-REAC, S-CHRD, S-COLL, S-ANNO-TEXT), both TRANSVERSE/LONGITUDINAL directions, ASD stated on face
3. **`constraint_register.xlsx`** — 74 rows, 0 archived/superseded citations, ≤150 limit
4. **`calculations.pdf`** — ReportLab 8.5×11 portrait, sections: wind pressures, parapet transfer, reactions, shears, chord forces, deflections, VE-1 verification, convergence, connections, pier stiffness, cost
5. **`design_basis.md`** — Table 1 (9 items: Kzt=1.19, Ke=0.8671, q_h=28.7 psf, screen_wall_top=36ft, asbuilt_opening=S14, ASD=0.6W, omega_d=2.35, DIAPH-MT semi-rigid, L2 mesh) + Table 2 (governing scenario per line) + 6 conflict resolutions

### Verified Hard Constraints (G=1)
- **Deck ASD capacity**: 3 types (≤4), max demand 387.5 plf < min cap 417 plf ✓
- **Chord allowable**: max force 9.55 kips < 20.3 kips (PL3×3/8) ✓
- **Diaphragm deflection**: max 0.412 in < 0.55 in ✓
- **Pier drift**: ~0.05 in < h/400 = 0.84 in ✓
- **Embed capacity**: 137 embeds, 4.20 kips each, ≤8ft o.c., min 2/panel ✓
- **Tie-down**: 21 provided where 0.6D+0.6W governs ✓
- **B1 base connection**: E201 = 12.99 kips < 14.0 kips cap ✓
- **Cost**: $263,425 < $310,000 cap ✓
- **Convergence**: L2→L3 relative change 0.09% < 5% ✓
- **VE-1 verification**: all quantities match within tolerance ✓

### Governing Parameters
- V=115 mph, Exposure C, RC III, Kd=0.85, Kzt=1.19, Ke=0.8671 (zg=3940 ft)
- q_h = 28.7 psf at h=28 ft; q_p(36ft) = 30.3 psf for screen wall
- As-built geometry from 2026 IFC model + roof line scan (not 2024 drawings)
- Screen wall panels N108–N111 at top=36 ft (as-built, vs 31 ft in 2024 schedule)