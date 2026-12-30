All checks passed. The document is complete, the QA defect is fixed, and no stale files remain on disk.

---

## Final Summary

**Deliverable:** `/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx` — memo to R. Callaway for signature, dated 10/31/2026, from Max Braddock (Sundial Engineering & Survey), sealed by J.R. Kessler PE No. 14203.

### Corrected Section 2 subtotal: **$1,323,634**
(Original carried subtotal $1,276,934; net increase +$46,700)

### Revised rounded bond figure: **$5,404,000**
($4,903,265.75 construction subtotal + $500,000 Sec 9 allowances = $5,403,265.75, rounded up to next $1,000 per Sched. 12.02)

### QA Round 1 defect — FIXED
The Section 4 reconciliation register was incomplete. Two Section 2 features detailed on Sheet C-9 were missing. Both were independently verified against the plan PDF (page 17) and the CC Unit Cost Schedule, then added as flagged items ($0 added to subtotal), consistent with the access-ramp handling:

| # | Feature | Sheet | Plan detail | Why flagged | $ added |
|---|---|---|---|---|---|
| 3 | Emergency spillway ACB surface | C-9 (Weir detail) | 12″×18″ articulated concrete block over geotextile, 20′×6′ = 120 SF | No ACB pay item exists anywhere in CC Schedule (Sec. 2 has only riprap/grouted riprap) | $0 |
| 4 | Perimeter maintenance path | C-9 (Cross-Section B–B′) | 12′ wide, 6″ aggregate base, top of north berm | Sched. 2.47 specifies 4″ AC wearing surface — plan path has no AC; no match | $0 |

The reconciliation now has **4 items** (1 priced + 3 flagged), and the recommendation paragraph (§6) references all three flagged unfunded features alongside the two flagged items already in the subtotal. No change to the corrected Section 2 subtotal ($1,323,634) or revised bond ($5,404,000), as confirmed by Python verification.

### Line-by-line change table (memo §3, all 14 rows)

| Item | Sheet | Change | Carried $ | Corrected $ |
|---|---|---|---|---|
| 2.35 SD manhole | C-8 | **Unit-price change**: 5-ft/60″ dia. → Sched. 2.36 $8,750 vs $6,400; qty 14 EA unchanged | 89,600 | **122,500** (+$32,900) |
| 2.03A 30″ RCP outfall | C-9 | **Added**: 100 LF × $138 (Sched. 2.03) | 0 | **13,800** |
| 2.30 Catch basin | C-8 | **Flag**: Type G SD-305; Schedule has no Type G | 58,200 | 58,200 |
| 2.42 Riprap | C-9 | **Flag**: grouted D50=12″; Schedule has no match | 43,000 | 43,000 |
| 2.04/2.06/2.08/2.34/2.39/2.40/2.44/2.45/2.46/2.99 | various | No change | — | — |

### G=1 basis
- **Quantities**: verified against DSR_Ph3_Improvement_Plans sheets C-6, C-8, C-9 (PDF pages 11–18) and DSR_Ph3_StormDrain_HGL Pipe Schedule; all pipe reaches summed and rounded up to next whole foot.
- **Pricing**: CC Unit Cost Schedule eff. 01/01/2026, Section 2 items 2.01–2.47; no matching pay items confirmed by full-text search for ACB ("articulated"/"concrete block" → 0 matches) and ramp/path (2.47 has AC, no match).
- **Rules applied per instruction**: "Actual" amounts stand (2.45); flagged only where Schedule has no match (carried $ left in subtotal for 2.30/2.42; $0 added for reconciliation flags); no-dimension items stand (2.44, 2.46); pipe lengths rounded up to next whole foot; bond rounded up to next $1,000.
- **No superseded/archived citations**: CC Unit Cost Schedule eff. 01/01/2026 (current, supersedes 01/01/2025) and Addendum 1 eff. 03/01/2026 are governing.
- **Five flagged items** total for reviewer resolution: two in the subtotal ($101,200 — 2.30 Type G curb inlet, 2.42 grouted D50=12″ riprap) and three unfunded reconciliation items ($0 — access ramp, ACB spillway surface, perimeter maintenance path), all noted in §6 recommendation.