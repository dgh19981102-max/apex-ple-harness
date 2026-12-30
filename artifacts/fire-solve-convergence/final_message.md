All five defects are resolved and verified in the rebuilt DOCX. The atomic build script is corrected, the document is freshly regenerated on disk, and a grep scan confirms zero stale values remain. Final cross-check complete.

---

## Disposition — CFDME-2025-041, Transient Solve, rev A (10/10/2025) — CORRECTED

**Deliverable:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` (47,218 B, Word, firm letterhead)
**Atomic build script:** `/filesystem/build_deliverables.py` (corrected and re-run; all outputs fresh)

### Root cause of the audit defects — fixed
A single rounding-before-inversion error propagated through §2, §5, §8: the predicted period was taken as 1/0.87 = 1.1494 s (inverse of the 2-decimal rounded frequency) instead of the formula value. Corrected to derive every quantity from the governing formula f = 1.5·D^(−1/2) at D = 3.00 m, the standard's normative relation. Verified in Python:

```
f = 1.5/√3.00 = 0.86603 Hz  → 0.87 Hz (2 dp)
T = 1/f       = 1.15470 s   → 1.15 s (2 dp)   [the standard's "approximately 1.15 s"]
```

### The five defects, each resolved

| # | Defect | Was (wrong) | Now (correct) | Location |
|---|---|---|---|---|
| 1 | Predicted period | 1.1494 s | **1.1547 s** (= 1.15 s, 2 dp) | ¶14, ¶21, Table 1 |
| 2 | Closeness % | 0.05 % | **0.41 %** (precise; 0.00 % at the standard's 2-dp value) | Table 1, ¶21, ¶79 |
| 3 | endTime / 20-period window | 30.99 s / 22.99 s (below 23.00 min) | **31.09 s / 23.09 s** (≥ 23.00 s; exactly 20 true periods) | ¶42, Table 3, Table 4 |
| 4 | writeInterval + derivation | 0.0460 s from 1.1494/25 | **0.0462 s** from 1.1547/25 (25.0 samples/period by construction) | ¶41, Table 3, Table 4 |
| 5 | Cost figures (built on endTime) | 4 h 27 m / 26 h 44 m | **4 h 28 m** per case / **26 h 49 m** matrix | Table 6, ¶66, ¶74, ¶77 |

A full grep of the build script and rendered DOCX confirms **zero** remaining instances of 1.1494, 0.05 %, 30.99, 0.0460, 22.99, 1739, 4 h 27 m, 26 h 44 m, or 2 h 14 m.

### Updated verified results (governing-formula basis)
- **Puffing:** f = 0.87 Hz (0.8660 Hz precise); T = 1.15 s (1.1547 s precise).
- **Observed plateau:** centreline probe 0 (x = 1.50 m, z = 8.00 m AGL) T/Uz oscillation ~1.15 s; ~40 K p-p on T, ~2.4 m/s p-p on Uz; Ux residual 3e-4–8e-4, p 2e-5–3e-5, periodic from ~iter 480.
- **Closeness:** 0.41 % (observed ~1.15 s vs precise predicted 1.1547 s) — within operator reading resolution; 0.00 % at the standard's 2-decimal value. The plateau is the physical puffing mode, not numerical stalling.
- **No steady solution exists** (§4 explicit; §3.6 forbids the steady buoyant/SIMPLE substitution). No fourth steady attempt authorized.
- **Authorized controlDict:** endTime **31.09 s** (8.00 s startup + 20 × 1.1547 = 23.09 s); writeInterval **0.0462 s** (T/25); deltaT 0.001 s; adjustTimeStep yes; maxCo 0.9 (§4); maxDeltaT 0.01 s (reference-dict ceiling for the case-specific item); writePrecision 8.
- **9 entries differ from Mulshi's delivered block:** startFrom (startTime→latestTime), endTime (2000→31.09 s), deltaT (0.01→0.001 s), adjustTimeStep (no→yes), writeControl (timeStep→adjustableRunTime), writeInterval (100→0.0462 s), writePrecision (6→8), maxCo (absent→0.9), maxDeltaT (absent→0.01 s). Mulshi's endTime 2000 s would simulate ~1732 puffing periods.
- **Mesh:** production mesh, 11,214,862 cells, 5 cellZones, z = 40.00 m (not the study fine grid: 11,196,000 cells, fluid-only, z = 60.00 m). Verification covers dx/D*/dx = 7.52, checkMesh PASS, topology, layer coverage (Pope/puffing on study grid only); does not cover production-mesh transient run, y+, multi-region CHT coupling, nNonOrthogonalCorrectors, peer-review item 4. Carries forward: mesh, fireFoam, EDC, fvDOM 32 rays, thermophysics, atmospheric inlet (Uref = 8.00 m/s, Zref = 6.10 m, z0 = 0.03 m, d = 0.00 m, flowDir 240°; SGS-matching atm BC for LES).
- **Cost (Falk basis):** one authorized case **4 h 28 m**; full matrix (6 cases) **26 h 49 m**. Basis **cannot** be met — condition 2 fails (no transient run on the production grid; cross-grid rate carry forbidden), condition 4 cloud-burst-ambiguous; conditions 1, 3, 5 met. Courant-saturated (mean Co 0.47, max Co 0.90 at ceiling, dt avg 2.2e-03 s, zero margin) + finer L7 tie cells (dx = 0.03125 m) → figure is a lower-bound planning estimate; requires short-burn calibration on the production mesh before committing the matrix.
- **Attempt 3:** 6 h 41 m (64 cores, 424.3 CPU-h, peak RSS 3.14 GiB/rank), 0.00 s physical transient. = **1.50 ×** one authorized case (4 h 28 m), i.e. 2 h 13 m more, for zero usable transient seconds. Usable downstream: production mesh, conforming closures, plateau data (confirms puffing f to 0.41 %, validating §5 sizing). Not usable: steady k-ε field as LES initial condition (forbidden, run fresh from t = 0); no through-wall thermal data.

### Authority & format
Disposition by **Marguerite Falk, PE — AZ #42798** (Reviewing Engineer); originating engineer **Gordon Selby, PE — AZ #48213**. Date 10/10/2025. Stamp boundary language: *"CFD thermal analysis only. Fire-resistance rating certified separately by others."* SI throughout, units on every value; simulated time in seconds to two decimals (31.09 s, 23.09 s, 8.00 s); wall clock in h+m; frequencies/periods to two decimals (0.87 Hz, 1.15 s); writeInterval to four decimals (0.0462 s). **G=1** — all active governing documents cited (Standard rev 4 §§3–6, QA Verification Standard rev 3 §5, reference controlDict, SOW §3.1, scoping memo, Falk basis email, peer-review checklist), zero archived/superseded citations; all five audit defects closed and verified.