The MCP mail store is empty (the governing correspondence is the two local `.eml` files, already read and incorporated). All active governing documents have been inspected with zero skipped; the deliverable is built, verified, and rendered. Final summary below.

---

## Acceptance Determination — Verification Register Item 054

**Deliverable (saved):** `/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx`
Built from the house template `Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx`; rendered to a 6-page PDF with the findings table intact (`/filesystem/exports/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.pdf`). Atomic build script: `/filesystem/build_deliverables.py`.

### Determination: **REJECTED**

The slab-on-grade fill compaction in Vantree Field Density Report SF-26-0708 (Tests FD-14–FD-17, Lift 6, Block A, El. 748.6) is **NOT ACCEPTED** under Specification Section 31 20 00, Earth Moving, Rev.3, Article 3.4.B. The Level-3 / slab-on-grade hold-point is **not released**.

### Acceptance basis used and the limits it produces
Basis = the **dual density-and-moisture criterion of Article 3.4.B**, evaluated against the **ASTM D1557 Method C** laboratory denominators for the placed material (γd,max = **128.4 pcf**, wopt = **9.2%**; Vantree VMT-25-0918-P04). It produces, at each test location independently (no averaging):
- **Minimum dry density = 0.95 × 128.4 = 122.0 pcf** (≥ 95.0% compaction), **and**
- **Moisture window = 8.2% to 11.2%** (wopt −1% to wopt +2%; deviation −1.0 to +2.0 pts).

### What establishes that basis for this fill
1. Spec 31 20 00 Art. 1.2 designates D1557 Method C as governing and expressly excludes D698 ("historical borrow characterization only; not the acceptance basis").
2. The D1557 report VMT-25-0918-P04 tests the Larchwood Pit SM/SW-SM material (meets Art. 2.1), reports 128.4/9.2%, and states it "supersedes any earlier Proctor result… Field compaction acceptance shall be evaluated against these values in accordance with… Article 3.4.B."
3. The Contractor's own placement log (RB-FPR-BA-2026) carries the identical governing Proctor and cites Art. 3.4.B as the acceptance basis.
4. Register Items 012 (D1557 receipt) and 027 (dual-criteria confirmation) are closed.
5. The D698 report (VMT-2024-0403-P1B) is labeled "Phase 1 off-site borrow source characterization" and characterizes a CL-ML soil (PI 11, 68% passing No. 200) that fails Art. 2.1 — confirming it cannot be the basis.

### Why it fails — the results, recomputed against the correct basis
SF-26-0708 used the **wrong reference** (D698, 118.6/12.1%) and **reported density only**, never evaluating moisture (violating Arts. 3.4.D and 3.7.B). Recomputed against the governing D1557 values (verified by script; the report's own %compaction figures matched exactly):

| Test | DD (pcf) | w (%) | % comp | Density | Δw | Moisture (8.2–11.2) | Result |
|------|---------|-------|--------|---------|-----|---------------------|--------|
| FD-14 (B-3) | 124.8 | 6.1 | 97.2% | PASS | −3.1 | **FAIL** | **FAIL** |
| FD-15 (D-5) | 123.5 | 9.8 | 96.2% | PASS | +0.6 | PASS | PASS |
| FD-16 (F-4) | 122.9 | 10.4 | 95.7% | PASS | +1.2 | PASS | PASS |
| FD-17 (G-2) | 126.1 | 5.8 | 98.2% | PASS | −3.4 | **FAIL** | **FAIL** |

FD-14 and FD-17 are too dry (below the 8.2% lower bound). Per Arts. 3.4.C/3.4.D they cannot be averaged with the passing tests or accepted on density alone. (Note: 6.1% and 5.8% also fail the moisture window that would apply even under the inapplicable D698 basis of 11.1–14.1%, so "all PASS" is unsupportable under any permissible basis.)

### Is what was done and recorded enough?
The **testing** performed is compliant: ASTM D6938 direct-transmission, calibrated/standardized Troxler 3440 gauge, 6-in probe, 60-sec counts, four tests on an 11,400-sf lift (meets 1-per-5,000-sf and the minimum-three-per-lift rule of Art. 3.7.A), 8-in loose lifts (≤ 12 in), 24-hour issuance. The **placement prerequisites** are documented: proof-rolled subgrade with written acceptance (TPM-26-063, 06/18/2026), witnessed test strip (06/19/2026), lift-by-lift acceptance of Lifts 1–5 (FDR-BA-01–05).

But the record is **not enough to accept**: (i) wrong reference standard, (ii) moisture criterion omitted, (iii) two locations fail moisture on the correct basis. The **REJECTED** determination is, however, fully supported by the record as it stands.

### What must be in hand before anything is built on this fill
1. Rework FD-14 (B-3) and FD-17 (G-2): scarify, moisture-condition to 8.2–11.2%, recompact/replace (Art. 3.4.C).
2. Retest by Vantree (ASTM D6938); both density (≥122.0 pcf) and moisture (8.2–11.2%) must pass at each retest (Art. 3.4.C/B).
3. Corrected/replacement Lift-6 report using D1557 Method C denominators, reporting % compaction, moisture deviation, and per-location accept/reject against Art. 3.4.B (Arts. 3.7.B/C, 3.4.D).
4. Placed-material correspondence attestation (gradation/Atterberg/USCS) that the stockpile-north-of-Block-C material is the Larchwood Pit SM/SW-SM of VMT-25-0918-P04; new D1557 if it differs (Art. 1.4.C).
5. Proof-roll (TPM-26-063) and test-strip acceptances on file (Arts. 1.6.A, 3.2, 3.4.A).
6. Confirm Lifts 1–5 reports were on the same D1557 basis; re-evaluate/rework any that used D698 (Art. 3.7.C).
7. Capillary break/drainage course (¾-in open-graded stone, <2% passing No. 200) placed per drawings (Art. 2.3).
8. Protect accepted fill until covered; rework/retest any disturbed area (Art. 3.8).

Per the Marlbeck directive (07/06/2026), if these cannot be completed and verified before the 07/22/2026 placement, the pour and any construction on this fill are to be **delayed rather than release non-conforming work**.