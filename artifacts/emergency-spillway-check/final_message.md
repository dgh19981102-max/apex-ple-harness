The corrected memo is complete and verified on disk. All four audit defects are resolved:

- **Defects 1 & 2** were false positives (the header existed as a table the auditor's paragraph-only scan skipped), but I hardened it into paragraph form so TO/FROM/DATE/PROJECT/SUBJECT/JOB NO. and the "October 31, 2026" date are now unambiguously readable above Section 1.
- **Defect 3** was a real engineering error — subtracting the 24-hr-routing crest-stage outlet rating (41.5 cfs, MDS App. D-2) from the 6-hr peak inflow (88.4 cfs, MDS App. C-2) to get a 46.9 cfs "excess." That cross-duration subtraction is eliminated; Section 5 now keeps the two storms separate, presents the spillway capacity as a storm-duration-independent weir-geometry result, and frames the 88.4 cfs comparison as a clearly-labeled conservative upper bound (not a routed load), with an explicit note that the 41.5 cfs rating is not subtracted.
- **Defect 4** is cleared: every cited value was re-verified byte-for-byte against the source records (88.4 cfs explicitly the 6-hr value per MDS App. C-2; 41.5/27.9 cfs per MDS App. D-2; 66.5 ac/0.71/32.1/6.0/8.1 per the detention worksheet).

---

## Final deliverable

**`/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`** — Engineering memorandum to Garrett Nokes (Callaway), from J. R. Kessler, PE, dated October 31, 2026, Job No. 2201-03.

### Committed dispositions (one each, no options)

**Q1 — Can G-4 be answered with what's on C-9 today?** **No.** Sheet C-9 carries no freeboard dimensioning over the spillway crest, no sizing calculation, and no apron sizing; QA/QC checklist item 27 ("Cross-Reference Check") shows the C-9 detail is flagged PS/owner-verified and the apron detail is incomplete. G-4 cannot be closed from the sheet as drawn.

**Q2 — Does the spillway as drawn hold up?** **No.**
- 100-yr, 24-hr routed WSEL = 2,857.91 ft (MDS App. D-2) is 0.59 ft below the crest (2,858.50 ft) — spillway inactive in the design event, as intended.
- Headroom crest→top of berm = 2,859.20 − 2,858.50 = **0.70 ft**, which is less than the **1.0 ft** CCRFCD minimum freeboard in the Basin Notes — the required freeboard cannot be met at any positive discharge (definitive deficiency).
- Zero-freeboard weir capacity Q = Cw·L·H^1.5, L = 20 ft, H = 0.70 ft: **30.454 cfs (Cw=2.6) to 36.311 cfs (Cw=3.1); 32.797 cfs at Cw=2.8** (storm-duration-independent geometry).
- Conservative upper bound: to pass the full 100-yr, 6-hr peak inflow of 88.4 cfs (MDS App. C-2) requires H = 1.3557 ft → WSEL 2,859.8557 ft, overtopping the berm by 0.6557 ft.
- Apron: q = 1.6399 cfs/ft, critical depth 0.4371 ft, crest velocity 3.7516 ft/s, toe velocity 19.190 ft/s over the 5.50 ft drop — at the upper bound for 12 in grouted riprap, unconfirmed by the RFCD method, with no toe dissipator.

**Q3 — Do the revisions trigger an amendment to the accepted master study?** **No — not for the spillway/apron revisions.** The accepted Phase 3 allocation (6.4 ac-ft, MDS Table 4-1; 100-yr WSEL 2,857.91 ft, MDS App. D-2) and the 78 cfs outfall cap (MDS Sec. 5) are unchanged; C-9 follows the master study to the WSEL. Revising the spillway geometry and apron is a C-9 detail revision, not a detention-allocation change (MDS Sec. 4.4 / Sec. 7). The preliminary detention worksheet (66.5 ac, 8.1 ac-ft, 6.0 cfs) departs from the MDS but is the outlier and is not adopted; the Resubmittal Tracker already carries the open item for RFCD confirmation of "no change to the accepted Phase 3 detention allocation" (due 11/13/2026), which protects against a future amendment trigger. An exceedance routing, if it changes the 100-yr WSEL or the 6.4 ac-ft allocation, *would* trigger a formal MDS amendment — flag that to the drainage lead.

**Q4 — What must the spillway detail and basin notes say on revised C-9?** The revised detail must dimension the spillway freeboard to the top of berm (≥ 1.0 ft, with the actual head dimensioned), state the design emergency discharge and its exceedance-routing basis, show a longer weir and/or higher berm with documented freeboard, and provide a calculated apron sizing (D50, length, permissible-velocity check per the RFCD manual) with a toe energy dissipator. The Basin Notes must state the 1.0 ft spillway freeboard minimum, the design emergency discharge and its source routing, the overtopping/PMF check, and the revised crest/top-of-berm/freeboard dimensions consistent with the detail — and correct the existing note that states 0.71 ft crest-above-WSEL (actual 0.59 ft).

**Q5 — Where does overflow end up once it leaves the berm?** Over the south berm of the Parcel E detention basin, down the south face to natural grade at 2,853.00 ft, into the graded downstream swale paralleling Windmill Lane, thence to the shared outfall at the southwest corner (TW 2,857.91 ft, MDS App. D-2) and the regional CCRFCD facility — the same receiving point governed by the 78 cfs cap. This path is not dimensioned for emergency overtopping on C-9 and must be added as an overtopping/secondary-release routing on the revised sheet.