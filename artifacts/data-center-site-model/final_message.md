All checks pass. The IFC model is complete and verified. Here is the final summary.

---

## Final Answer — `submission/model.ifc`

### Deliverable
**`/app/files/frontier__DCBim__p6_002/submission/model.ifc`** — 10,614 bytes, 166 IFC4 entities, valid STEP structure (verified: 1 IfcProject, SI metre units, all entity references resolved, scale within 5× parcel).

### Layout Summary

| Building | Centroid (m) | Footprint | Area (m²) | Height (m) | Storeys | Phase |
|---|---|---|---|---|---|---|
| DH1 | (130, 50) | 75×60 | 4500 | 9 | 2 (z=0, 4.5) | 1 |
| DH2 | (130, 219) | 75×60 | 4500 | 9 | 2 (z=0, 4.5) | 2 |
| SUB | (186.5, 120.5) | 11×91 | 1001 | 5 | 1 | 1 |
| GEN | (208, 246) | 25×20 | 500 | 2 | 1 | 1 |
| CTP | (208, 191) | 30×30 | 900 | 3 | 1 | 1 |
| BRM | L-shape | — | 818 | 4 | 1 | 1 |
| RET | (60, 40) | 45×40 | 1800 | 0 (z=−0.3→0) | 1 | 1 |

- **Road**: straight centerline at x=177.5, y∈[0, 236], width 6 m, Phase 1. Enters at south frontage (y=0).
- **MV1** (Phase 1): UTIL(320,195) → (180.5, 88.5) → DH1(130,50), length 239.01 m.
- **MV2** (Phase 2): (180.5, 88.5) → DH2(130,219), length 139.93 m.
- Shared MV vertex at (180.5, 88.5) — join distance = 0 m, 0.5 m from SUB.
- **Berm**: L-shape screening GEN from both R1 and R2 via 3D line-of-sight blockage (10 dB insertion loss).

### Verified Results (all 17 binding requirements pass — **G=1**)

| Constraint | Value | Limit | Status |
|---|---|---|---|
| Setback ≥18 m (all structures) | min 20 m | 18 | ✓ |
| Footprint ≤15.1% lot | 11,401 m² | 13,530 | ✓ |
| Height ≤13.8 m | 9 m | 13.8 | ✓ |
| F2F 3.2–5.5 m | 4.5 m | [3.2, 5.5] | ✓ |
| GEN ≥28 m from occupied | 28.0 m (DH2) | 28 | ✓ |
| Road access ≤18 m | 18.0 m (GEN) | 18 | ✓ |
| Wetland buffer ≥8 m (no road crossing) | 9.09 m (SUB-WET2) | 8 | ✓ |
| Retention ≥11.8% impervious | 1800 / 1512.4 | 11.8% | ✓ |
| Noise P1 R1/R2 | 38.31 / 39.03 dB(A) | 42.35 | ✓ |
| Noise Full R1/R2 | 38.67 / 39.05 dB(A) | 42.35 | ✓ |
| GEN not visible from R1/R2 | blocked by berm | — | ✓ |
| MV ≥ greatest distance served | 378.94 ≥ 233.5 | — | ✓ |
| MV continuous UTIL→SUB→halls | graph + polylines | — | ✓ |
| Cost ≤473 | 449.74 | 473 | ✓ |
| Phase 1 cost ≤314 | 309.81 | 314 | ✓ |
| Phase tags + P1 standalone | all tagged, P1 compliant | — | ✓ |
| No cross-phase utility under building | verified | — | ✓ |
| Network joins ≤2 m, segs ≥0.5 m, within 5 m | join=0, all OK | — | ✓ |
| Building-building clash | none | — | ✓ |
| Road-building clash | none (min gap 0.5 m) | — | ✓ |

### Objective
**Cost = 1.0 × 378.94 + 0.3 × 236 = 449.74** (reference cost 454.7; cap 473). Phase 1 = 309.81 (cap 314).

### Key Design Decisions
1. **Road at x=177.5**: Serves DH1/DH2 (10 m access) on the west and GEN (18 m, exactly at limit) on the east, while clearing both wetland buffers (≥9 m from WET2 edge).
2. **SUB in corridor east of road** (11×91, x∈[181,192]): Elongated to fit the narrow corridor between road and WET2 buffer, area 1001 m².
3. **Shared MV vertex** at (180.5, 88.5), optimized to minimize total MV length while maintaining zero join distance and avoiding cross-phase utility-under-building violations.
4. **L-shaped berm** (area 818 m², height 4 m) blocks 3D line-of-sight from both R1 and R2 to GEN, providing 10 dB insertion loss that brings noise well under the 42.35 dB(A) cap.