The defect has been fixed and the submission rebuilt. Here is the complete updated final summary:

## Final Deliverable — `submission.zip` (12,452 bytes)

**Path:** `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`

### Seven files:

| # | File | Rows | Status |
|---|------|------|--------|
| 1 | `flush_plan.csv` | 56 (8 circuits × 7 stages) | ✅ Fixed |
| 2 | `chemistry_plan.csv` | 48 (16+12+20) | ✅ |
| 3 | `acceptance_matrix.csv` | 68 | ✅ |
| 4 | `schedule.csv` | 52 | ✅ |
| 5 | `resources.json` | 6 keys | ✅ |
| 6 | `constraint_register.csv` | 125 rows | ✅ Fixed |
| 7 | `MOP.md` | 6,980 bytes | ✅ |

### Defect fixed (QA Audit Round 1):

**`discharge_ph` on CHEM_CLEAN rows** — Changed from product-as-supplied pH (10.4/8.2) to spent-solution pH per VD-06 Note 3:
- CL-100 circuits (C1, C2, C3, C4, C5, C7): `discharge_ph` = **8.4** (was 10.4)
- CL-210 circuits (C6, C8): `discharge_ph` = **8.1** (was 8.2)
- Constraint register CR-110/CR-111 updated to cite correct spent pH values
- Discharge routing unchanged (both values within SW-03 RevB band pH ≥ 5.5; routing driven by metals content, not pH)
- Total cost unchanged: **$187,407.68**

### Verified results:

- **No forbidden values** in any numeric column across all 4 plan CSVs
- **All stage tokens valid** (HYDRO, INITIAL_FLUSH, CHEM_CLEAN, DRAIN_RINSE, PASSIVATE, HOLD, FINAL_FILL)
- **All skid IDs** from closed vocabulary {FS-600-A, FS-600-B, FS-1200-A}
- **All milestones met**: TM-1 4h (≤144), TM-2 496h (≤528), TM-3 968h (≤1056), TM-4 968h (≤1128)
- **Sewer discharge**: 454,659 gal (cap 540,000, 84.2%)
- **Max daily water**: 42,316 gal (limit 92,000)
- **All power checks pass**
- **0 superseded/cancelled documents cited as authority** in constraint register
- **Water balance verified**: draw = effluent + standing Vs = 802,909 gal
- **Chemistry**: RETAIN_AND_TOP_UP uses incremental dosing `(maint×Vs − init×Vf)`; PD-45 at FINAL_FILL for all circuits; C1/C8 (Vs=Vf) receive FINAL_FILL chemistry

### Governing constraints per circuit (tightest margin):
- C1: flush head, 0.0314 | C2: flush head, 0.0313 | C3: flush head, 0.0292
- C4: rinse, 0.0135 | C5: rinse, 0.0135 | C6: rinse, 0.0286 | C7: rinse, 0.0135 | C8: rinse, 0.0178