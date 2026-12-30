All deliverables are verified on disk. Here is the final engineering summary.

---

## DC-2 Helena Data Centre — Building A Roof Deck Design: Final Summary

**Deliverable:** `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip` (4 files, all verified)

### Design

| Parameter | Value |
|---|---|
| **Gages** | 18 ga (Z1, drift ring) + 20 ga (Z2, interior/south/north/west strips) |
| **Attachment** | Uniform 36/9 — 9 support fasteners per 36 in cover width, SCREW-10 sidelaps, 5 per span |
| **Zones** | 2 (Z1=18ga, Z2=20ga) |
| **Rectangles** | 10 (6 × 18ga, 4 × 20ga), non-overlapping, covering all deck cells on 6 ft grid |
| **Installed cost** | **$221,405** (deck $174,843 + fasteners $28,431 + sidelaps $6,728 + indirects $11,400) |

### Design Basis (EOR-DC-RD-01 Rev2 governs)
- **Snow:** pg=63 psf (SNOW-2026-014 site study), pf=43.66 psf, γ=22.19 pcf, hb=1.97 ft
- **Wind:** V=115 mph Exposure C, qh=29.93 psf, GCpi=±0.18, WIND_X=118.0 kip, WIND_Y=152.0 kip
- **Seismic:** SDS=0.44, Ie=1.25, R=3.25, Ω₀=2.0, Cs=0.169, W_seismic=26.73 psf, Fpx=195.4 kip
- **Diaphragm class:** Semi-rigid (δ_diaph < 2.0×avg storey drift in both directions)

### Hard Constraint Verification (G=1, all 21 pass)

| Check | Demand | Capacity | Margin |
|---|---|---|---|
| Gravity Z1 (18ga, S02) | 160.9 psf | 177 psf | 10% ✓ |
| Gravity Z2 (20ga, S02) | 127.1 psf | 130 psf | 2% ✓ |
| Shear Z1 (18ga, S08) | 865 plf | 1226 plf | 29% ✓ |
| Shear Z2 (20ga, S08) | 511 plf | 966 plf | 47% ✓ |
| Uplift Z1 (18ga, S09) | 74.2 psf | 169.1 psf | 56% ✓ |
| Uplift Z2 (20ga, S09) | 101.2 psf | 139.3 psf | 27% ✓ |
| Diaphragm defl (S08) | 1.39 in | 1.60 in | 13% ✓ |
| Chord force (S08) | 29.2 kip | 38.0 kip | 23% ✓ |
| Collector (S10, Ω₀ amplified) | 56.4 kip | 58.0 kip | 3% ✓ |
| Reg-spring force | 0.3% | <2% | ✓ |
| Procurement (gages/patterns/zones/rects) | 2/1/2/10 | ≤2/≤3/≤12/≤14 | ✓ |
| 16 ga lead time | 14 wk excluded (>9 wk) | — | ✓ |

### Governing Documents
EOR-DC-RD-01 Rev2 (criteria), LAT-2026-003 Rev1 (lateral), SNOW-2026-014 Rev0 (pg), IFC Model RevC (geometry), NORDECK B-36 Catalogue 2026 (deck properties), CP-RD-2026 (costs), Deck Stock Availability 2026-07 (lead times), OBD-DC2-A RevA (9-week procurement). Zero archived document citations.

### Constraint Register
97 atomic rows citing active governing documents with correct clause numbers, ≤8 numbers per row, ≤3 clauses per row, 0 archived references.

### Files in submission.zip
1. `deck_design.xlsx` — 6 sheets (Zones: 10 rects, DesignBasis: 17 keys, Drifts: 4 rows, CalcSummary: 2 zones, Diaphragm: 5 scenarios, BOM: 4 items)
2. `roof_deck_plan.dxf` — 4 layers (S-DECK-ZONE: 10 polylines, S-DECK-TEXT: 10 labels, S-FRAMING: joists+girders, S-OPENING: 3 openings)
3. `constraint_register.xlsx` — 97 rows on Register sheet
4. `design_basis.md` — Full narrative