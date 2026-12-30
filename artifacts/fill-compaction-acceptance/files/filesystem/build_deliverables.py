#!/usr/bin/env python3
"""
Thelbridge Materials Acceptance Record -- Fill Compaction, Block A
Verification Register Item 054 (Package A)
Builds /filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx
from the house template Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx.
"""
import copy
from docx import Document
from docx.shared import Pt, Inches
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SRC = "/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx"
OUT = "/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx"

BODY = Pt(10)
HEAD = Pt(10.5)

def add_run(p, text, bold=False, italic=False, size=BODY, name="Calibri"):
    r = p.add_run(text)
    r.bold = bool(bold)
    r.italic = bool(italic)
    r.font.size = size
    r.font.name = name
    return r

def unpack_spec(spec):
    """A spec may be a bare string or a tuple (text[, bold[, italic]])."""
    if isinstance(spec, str):
        return spec, False, False
    text = spec[0]
    bold = spec[1] if len(spec) > 1 else False
    italic = spec[2] if len(spec) > 2 else False
    return text, bool(bold), bool(italic)

def clear_para(p):
    for r in list(p.runs):
        r._element.getparent().remove(r._element)

def para_after(ref, cursor_holder=None):
    """Insert a fresh empty paragraph immediately after ref; return Paragraph."""
    p_el = OxmlElement('w:p')
    ref._p.addnext(p_el)
    return Paragraph(p_el, ref._parent)

# ---------------------------------------------------------------------------
# Recomputed acceptance table data (verified by independent script)
# D1557 Method C: gamma_d,max = 128.4 pcf, wopt = 9.2%
# Limits: min dry density = 0.95*128.4 = 122.0 pcf; moisture window 8.2%-11.2%
# ---------------------------------------------------------------------------
GMAX = 128.4
WOPT = 9.2
MIN_DD = round(0.95 * GMAX, 1)          # 122.0
WLO = round(WOPT - 1.0, 1)               # 8.2
WHI = round(WOPT + 2.0, 1)               # 11.2
TESTS = [
    ("FD-14", "Grid B-3", 124.8, 6.1),
    ("FD-15", "Grid D-5", 123.5, 9.8),
    ("FD-16", "Grid F-4", 122.9, 10.4),
    ("FD-17", "Grid G-2", 126.1, 5.8),
]

def recompute():
    rows = []
    for tid, loc, dd, w in TESTS:
        pc = dd / GMAX * 100.0
        dens = dd >= MIN_DD - 1e-9
        dw = w - WOPT
        moist = (WLO - 1e-9) <= w <= (WHI + 1e-9)
        res = "PASS" if (dens and moist) else "FAIL"
        rows.append((tid, loc, dd, w, pc, dens, dw, moist, res))
    return rows

# ---------------------------------------------------------------------------
doc = Document(SRC)
P = doc.paragraphs

# --- Header To/From/Date/Subject: append content runs to existing label paras ---
# P[3] To:  P[4] From:  P[5] Date:  P[6] Subject:
add_run(P[3], "\tSteven Kendrow, Project Executive - Rowan Bay Constructors, Inc.")
add_run(P[3], "\n\tcc: R. Marlbeck (Thornbury State University); G. Nash, PE (Calloway Braddock Structural Engineers); "
              "T. Brennard, PE (Vantree Materials Testing); M. Whitfield (Rowan Bay Constructors); "
              "A. Vance, R. Nimkar, E. Prokopiou, D. Moore (Thelbridge).")
add_run(P[4], "\tKaren Tarbray, Materials / QA Reviewer - Thelbridge Project Management Services (Owner's Representative)")
add_run(P[5], "\t07/19/2026")
add_run(P[6], "\tMaterials Acceptance Record - Slab-on-Grade Fill Compaction, Block A "
              "(Vantree Field Density Report SF-26-0708, Tests FD-14 through FD-17) - Verification Register Item 054")

# ---------------------------------------------------------------------------
# Helper to fill a section: replace the italic instruction paragraph (idx) with
# the first content line, then append the remaining content blocks after it.
# A content block = list of (text, bold) run-specs on one paragraph.
# ---------------------------------------------------------------------------
def fill_section(instr_idx, blocks):
    """blocks: list of paragraphs; each paragraph is a list of (text,bold,italic) tuples."""
    instr = P[instr_idx]
    clear_para(instr)
    cursor = instr
    first = True
    for blk in blocks:
        if first:
            target = instr
            first = False
        else:
            target = para_after(cursor)
            cursor = target
        for spec in blk:
            text, bold, italic = unpack_spec(spec)
            add_run(target, text, bold=bold, italic=italic, size=BODY)
    return cursor

# ======================= 1. PURPOSE =======================
purpose = [
    [("This record dispositions Verification Register Item 054 (Discipline: Materials; Status: Open; required by 07/20/2026) "
      "on the Thelbridge Review Comment and Verification Register - Package A. It determines acceptance or rejection of the "
      "slab-on-grade structural-fill compaction tested in Vantree Materials Testing Field Density Report SF-26-0708 "
      "(ASTM D6938 nuclear gauge, direct-transmission mode; tested 07/08/2026; issued 07/09/2026), covering Tests FD-14 "
      "through FD-17 on Lift 6 of the Block A slab-on-grade fill pad (El. 748.6), against Specification Section 31 20 00, "
      "Earth Moving, Rev.3, Article 3.4.B.")],
    [("The register item expressly directs that the field-density results be evaluated against the appropriate laboratory "
      "reference compaction standard for this fill. This record applies that direction. Per the Marlbeck verification "
      "directive of 07/06/2026 and the 07/22/2026 Level-3 contractual hold-point, no permanent work may be placed on or "
      "supported by this fill until Thelbridge issues a written verification; if the item cannot be verified in time, the "
      "work is to be delayed rather than released non-conforming.")],
]
fill_section(8, purpose)

# ======================= 2. DOCUMENTS REVIEWED =======================
docs = [
    [("1.  ", True), ("Specification Section 31 20 00, Earth Moving, Rev.3, issued 03/06/2026 (supersedes Rev.2 of 11/14/2025); "
      "Calloway Braddock Structural Engineers, LLC - Gregory Nash, PE, OH PE #E-63421.")],
    [("2.  ", True), ("Vantree Materials Testing, LLC - Field Density Test Report SF-26-0708, In-Place Density and Moisture, "
      "ASTM D6938; tested 07/08/2026, issued 07/09/2026; sealed by Talia Brennard, PE (OH PE-078412).")],
    [("3.  ", True), ("Vantree Materials Testing, LLC - Laboratory Compaction Characteristics, ASTM D1557 Method C (Modified "
      "Proctor), Report VMT-25-0918-P04, dated 09/18/2025; \"Modified Proctor, Package A Structural Fill - Larchwood Pit\"; "
      "sealed by T. Brennard, PE.")],
    [("4.  ", True), ("Vantree Materials Testing, LLC - Laboratory Compaction Characteristics, ASTM D698 Method A (Standard "
      "Proctor), Report VMT-2024-0403-P1B, dated 04/03/2024; \"Standard Proctor - Wexford Ridge Borrow, Phase 1 source\"; "
      "sealed by T. Brennard, PE.")],
    [("5.  ", True), ("Rowan Bay Constructors, Inc. - Fill Placement and Grading Records, Block A Slab-on-Grade, Record No. "
      "RB-FPR-BA-2026, period 06/22/2026-07/08/2026, certified true and complete by M. Whitfield, Superintendent, 07/09/2026 "
      "(the Contractor's placement log furnished with this review).")],
    [("6.  ", True), ("Thelbridge Review Comment and Verification Register - Package A (workbook Thelbridge_Verification_Register_PkgA.xlsx), "
      "Item 054 and related Items 012 (D1557 receipt, closed 09/22/2025) and 027 (Article 3.4.B dual-criteria confirmation, closed "
      "03/13/2026); last updated 07/15/2026.")],
    [("7.  ", True), ("Correspondence: R. Marlbeck (Thornbury State University) verification directive, 07/06/2026; S. Kendrow (Rowan Bay) "
      "Level-3 Pour-Readiness Notification, 07/14/2026.")],
    [("8.  ", True), ("Subgrade proof-roll written acceptance, Thelbridge memo TPM-26-063, 06/18/2026, and the production test strip of "
      "06/19/2026 (both referenced in the Contractor's placement log, Notes 2 and 3).")],
]
fill_section(11, docs)

# ======================= 3. BASIS OF REVIEW =======================
basis_intro = [
    [("Governing specification: ", True), ("Section 31 20 00, Earth Moving, Rev.3. The acceptance basis applied is the dual "
      "density-and-moisture criterion of Article 3.4.B, evaluated against the ASTM D1557 Method C laboratory maximum dry density "
      "and optimum moisture content of the material actually placed, as required by Articles 1.2 and 1.4.C. The binding articles "
      "relied on are:")],
    [("- Art. 1.2.A.2 and A.3: ASTM D1557 (Modified Proctor) is the governing laboratory reference for Package A structural fill; "
      "ASTM D6938 governs the field density method. ASTM D698 is \"cited for historical borrow characterization only; not the "
      "acceptance basis for Package A structural fill.\"")],
    [("- Art. 1.4.C: the maximum dry density and optimum moisture used as the acceptance denominators shall be those determined by "
      "ASTM D1557 Method C on the material actually placed at the test location.")],
    [("- Art. 2.1: structural fill is well-graded granular SM or SW-SM, not more than 12% passing the No. 200 sieve, plasticity index "
      "not exceeding 6, characterized by ASTM D1557 Method C prior to placement.")],
    [("- Art. 3.3.A: structural fill placed in horizontal lifts not exceeding 12 inches loose thickness.")],
    [("- Art. 3.4.B: structural fill compacted to a dry density not less than 95% of the ASTM D1557 Method C maximum dry density, "
      "AND at a moisture content within -1% to +2% of the ASTM D1557 optimum; both criteria must be satisfied at each test location; "
      "field density measured per ASTM D6938 at one test per 5,000 sf per lift.")],
    [("- Art. 3.4.C: a failing test location shall be reworked and retested; isolated failing tests may not be averaged with passing "
      "tests.")],
    [("- Art. 3.4.D: no test location shall be accepted on the basis of density alone or moisture alone; both criteria bind "
      "independently at each location.")],
    [("- Art. 3.7.A: testing frequency one ASTM D6938 test per 5,000 sf per lift, and not fewer than three tests per lift regardless "
      "of lift area.")],
    [("- Art. 3.7.B: the Laboratory shall issue field density reports within 24 hours, identifying the ASTM D1557 Method C denominators, "
      "percent compaction, moisture deviation from optimum, and an accept/reject disposition against Article 3.4.B for each location.")],
    [("- Art. 3.7.C: any lift for which the ASTM D1557 Method C denominators used in reporting do not correspond to the material "
      "actually placed shall be reworked per Article 3.4.C before any additional lift is placed.")],
    [("- Art. 1.6.A/B and 3.2: no fill placed until the subgrade is proof-rolled and accepted in writing; no lift placed until the "
      "preceding lift is tested and accepted. Art. 3.4.A: a Contractor test strip witnessed by the Laboratory and the Owner's "
      "Representative precedes production. Art. 2.3: capillary break / drainage course beneath slabs-on-grade. Art. 3.8: protect "
      "accepted fill until covered by permanent construction.")],
]
cursor = fill_section(14, basis_intro)

# Acceptance basis applied + limits + what establishes it
basis_limits = [
    [("Acceptance basis applied. ", True), ("The acceptance denominators for this fill are the ASTM D1557 Method C values for the "
      "placed Package A structural fill: maximum dry density gamma_d,max = 128.4 pcf and optimum moisture content w_opt = 9.2% "
      "(Vantree Report VMT-25-0918-P04, 09/18/2025). This basis produces the following binding limits for every test location on "
      "Lift 6:")],
    [("(a) Minimum acceptable in-place dry density = 0.95 x 128.4 = 122.0 pcf (equivalently, percent compaction not less than 95.0%).")],
    [("(b) Acceptable moisture-content window = w_opt - 1% to w_opt + 2% = 8.2% to 11.2%; i.e., the moisture deviation "
      "Delta-w = (w - 9.2%) must fall within -1.0 to +2.0 percentage points.")],
    [("(c) Both (a) and (b) must be satisfied independently at each test location; failing locations may not be averaged with "
      "passing locations (Arts. 3.4.B, 3.4.C, 3.4.D).")],
    [("What establishes this basis for this fill. ", True), ("The record establishes the D1557 basis on multiple, independent grounds:")],
    [("1.  ", True), ("Specification 31 20 00 Art. 1.2 and Art. 3.4.B designate ASTM D1557 Method C as the governing reference for "
      "Package A structural fill and expressly exclude ASTM D698 from the acceptance basis (D698 is historical characterization only).")],
    [("2.  ", True), ("The D1557 report VMT-25-0918-P04 (a) tests the Larchwood Pit material classified USCS SM/SW-SM, satisfying "
      "Art. 2.1; (b) reports gamma_d,max = 128.4 pcf and w_opt = 9.2%; and (c) states that it \"supersedes any earlier Proctor result "
      "for structural fill on Package A\" and that \"Field compaction acceptance shall be evaluated against these values in accordance "
      "with Specification Section 31 20 00, Article 3.4.B.\"")],
    [("3.  ", True), ("The Contractor's placement log (RB-FPR-BA-2026, Cover) carries the identical governing Proctor "
      "(VMT-25-0918-P04, 128.4 pcf / 9.2%) and states \"Compaction acceptance basis: Specification Section 31 20 00, Article 3.4.B.\" "
      "Note 5 confirms the same reference was used on the Block B mass-fill record.")],
    [("4.  ", True), ("Verification Register Item 012 (closed 09/22/2025) logged receipt and acceptance of the D1557 result as the "
      "governing Package A structural-fill Proctor, and Item 027 (closed 03/13/2026) confirmed that Article 3.4.B binds the density "
      "and moisture criteria independently.")],
    [("5.  ", True), ("The ASTM D698 report VMT-2024-0403-P1B is explicitly labeled \"Phase 1 off-site borrow source "
      "characterization\" and characterizes a CL-ML material (PI = 11, 68% passing the No. 200 sieve) that does not meet the Art. 2.1 "
      "gradation and plasticity limits for structural fill - confirming it is not, and cannot be, the acceptance basis for this fill.")],
]
for blk in basis_limits:
    cursor = para_after(cursor)
    target = cursor
    for spec in blk:
        text, bold, italic = unpack_spec(spec)
        add_run(target, text, bold=bold, italic=italic, size=BODY)

# ======================= 4. FINDINGS =======================
findings_intro = [
    [("Finding 1 - Field density testing (method, equipment, frequency) is generally compliant. ", True),
     ("Report SF-26-0708 records ASTM D6938 direct-transmission testing at a 6-inch probe depth with a Troxler Model 3440 gauge "
      "(SN 34-047162; annual factory calibration 02/06/2026), site standardization within manufacturer tolerance, 60-second counts, "
      "by technician J. Rennick on 07/08/2026, and the report was issued 07/09/2026 - within the 24-hour requirement of Article 3.7.B. "
      "Four tests (FD-14 through FD-17) were taken on Lift 6 at El. 748.6. The Block A pad plan area is 11,400 sf "
      "(RB-FPR-BA-2026, Cover and Daily Placement Log); at one test per 5,000 sf this requires three tests minimum, and Article 3.7.A "
      "requires not fewer than three per lift regardless of area. Four tests satisfies both. The loose lift thickness of 8 inches is "
      "within the 12-inch maximum of Article 3.3.A. (SF-26-0708, Sections 1-2; RB-FPR-BA-2026, Cover and Daily Placement Log.)")],
    [("Finding 2 - Subgrade preparation and sequencing prerequisites are documented as satisfied. ", True),
     ("The placement log records that topsoil and existing uncontrolled fill were stripped to El. 745.0; the subgrade was proof-rolled "
      "06/18/2026 with a loaded tandem-axle dump truck in Vantree's presence, with written acceptance issued by Thelbridge under memo "
      "TPM-26-063 dated 06/18/2026 (Articles 1.6.A and 3.2); and a production test strip was executed 06/19/2026, witnessed by Vantree "
      "and Thelbridge, establishing six coverage passes of the Caterpillar CS56B smooth-drum with pneumatic follow-pass at an 8-inch "
      "loose lift as the production pattern (Article 3.4.A). Lifts 1 through 5 were tested and accepted lift-by-lift under Vantree "
      "reports FDR-BA-01 through FDR-BA-05 before Lift 6 was placed (Article 1.6.B). (RB-FPR-BA-2026, Cover, Notes 2, 3, and 6; Daily "
      "Placement Log.)")],
    [("Finding 3 - The field density report applied the WRONG laboratory reference compaction standard. ", True),
     ("Report SF-26-0708, Section 3 \"Reference Proctor\" cites ASTM D698 Method A (Standard Proctor), gamma_d,max = 118.6 pcf, "
      "w_opt = 12.1%, curve of record VMT-2024-0403-P1B dated 04/03/2024. That report is the Wexford Ridge Borrow Phase-1 source "
      "characterization (CL-ML, PI = 11, 68% passing the No. 200 sieve) and is explicitly \"for Phase 1 off-site borrow source "
      "characterization.\" Specification 31 20 00 Article 1.2 designates ASTM D1557 Method C as the governing laboratory reference for "
      "Package A structural fill and states that ASTM D698 is \"cited for historical borrow characterization only; not the acceptance "
      "basis for Package A structural fill.\" Article 1.4.C requires the denominators to be the D1557 Method C values for the material "
      "actually placed. The governing values are gamma_d,max = 128.4 pcf and w_opt = 9.2% (Vantree VMT-25-0918-P04, 09/18/2025), which "
      "the Contractor's own placement log carries as the governing Proctor. The D698 reference therefore does not correspond to the "
      "material placed and is not a permitted acceptance basis. This is a report non-conformance under Articles 3.7.B and 3.7.C. "
      "(SF-26-0708, Section 3; VMT-2024-0403-P1B; Spec 31 20 00 Arts. 1.2, 1.4.C, 3.7.B, 3.7.C; VMT-25-0918-P04; RB-FPR-BA-2026 Cover.)")],
    [("Finding 4 - The field density report evaluated density only and omitted the moisture criterion. ", True),
     ("Report SF-26-0708, Section 4 restates only the density requirement (not less than 95% of the reference maximum dry density) and "
      "Section 6 \"Disposition\" states \"All tests exceed the specified 95 percent of maximum dry density; PASS ... accepted for "
      "density.\" The tabulation carries only a \"Density Pass/Fail\" column. The report does not state the moisture acceptance window, "
      "does not report the moisture deviation from optimum, and does not issue an accept/reject disposition against the dual criteria of "
      "Article 3.4.B. This violates Article 3.4.D (\"No test location shall be accepted on the basis of density alone\") and Article 3.7.B "
      "(the report shall identify the moisture deviation from optimum and the disposition against Article 3.4.B). (SF-26-0708, Sections "
      "4, 5, and 6; Spec 31 20 00 Arts. 3.4.B, 3.4.D, 3.7.B.)")],
]
cursor = fill_section(17, findings_intro)

# Finding 5 intro + table
f5 = [
    [("Finding 5 - Re-evaluation of the four tests against the governing D1557 Method C denominators shows two locations fail the "
      "moisture criterion. ", True),
     ("Using gamma_d,max = 128.4 pcf and w_opt = 9.2% (VMT-25-0918-P04), the binding limits are: minimum dry density = 122.0 pcf "
      "(95% of 128.4) and moisture window 8.2% to 11.2%. The measured dry densities and moisture contents from SF-26-0708, "
      "Section 5, re-evaluated against these limits, are:")]
]
for blk in f5:
    cursor = para_after(cursor)
    for spec in blk:
        text, bold, italic = unpack_spec(spec)
        add_run(cursor, text, bold=bold, italic=italic, size=BODY)

def set_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'single')
        e.set(qn('w:sz'), '4')
        e.set(qn('w:space'), '0')
        e.set(qn('w:color'), '000000')
        borders.append(e)
    tblPr.append(borders)

# Insert the recompute table after cursor
rows = recompute()
tbl_p = para_after(cursor)  # anchor paragraph (will sit above table)
# Build table
table = doc.add_table(rows=1 + len(rows), cols=8)
set_table_borders(table)
hdr = ["Test ID", "Location", "Dry Density (pcf)", "Moisture (%)",
       "% Compaction (vs 128.4)", "Density pass? (>=122.0)", "Delta-w (w-9.2)", "Moisture pass? (8.2-11.2)"]
for j, h in enumerate(hdr):
    c = table.rows[0].cells[j]
    c.paragraphs[0].text = ""
    rr = c.paragraphs[0].add_run(h)
    rr.bold = True; rr.font.size = Pt(8.5); rr.font.name = "Calibri"
for i, (tid, loc, dd, w, pc, dens, dw, moist, res) in enumerate(rows, start=1):
    vals = [tid, loc, f"{dd}", f"{w}", f"{pc:.1f}%", "PASS" if dens else "FAIL",
            f"{dw:+.1f}", "PASS" if moist else "FAIL"]
    for j, v in enumerate(vals):
        c = table.rows[i].cells[j]
        c.paragraphs[0].text = ""
        rr = c.paragraphs[0].add_run(v)
        rr.font.size = Pt(8.5); rr.font.name = "Calibri"
        if j == 7:
            rr.bold = True
# move table to right after tbl_p anchor (add_table appended at end of body)
tbl_el = table._tbl
tbl_p._p.addnext(tbl_el)

# Finding 5 narrative continuation + Finding 6 + Finding 7
f5b = [
    [("FD-14 (Grid B-3, moisture 6.1%, deviation -3.1) and FD-17 (Grid G-2, moisture 5.8%, deviation -3.4) fall well below the 8.2% "
      "lower moisture bound and therefore fail the moisture criterion of Article 3.4.B at those locations, even though all four tests "
      "exceed 95% relative density. Under Article 3.4.D, neither FD-14 nor FD-17 may be accepted on density alone; under Article "
      "3.4.C, the isolated failing tests may not be averaged with the passing tests (FD-15 and FD-16), and the affected areas must be "
      "reworked and retested. (SF-26-0708, Section 5 tabulation; VMT-25-0918-P04, Section 7; Spec 31 20 00 Arts. 3.4.B, 3.4.C, 3.4.D.)")],
    [("Note. ", True, True), ("The measured moistures at FD-14 (6.1%) and FD-17 (5.8%) also fall below the moisture window that would "
      "apply even under the inapplicable D698 reference (11.1% to 14.1%); the report's \"all PASS\" conclusion is therefore not "
      "supportable under any permissible basis.", False, True)],
    [("Finding 6 - The Contractor's pour-readiness assertion is not supported. ", True),
     ("The Kendrow pour-readiness notification of 07/14/2026 states \"(b) Slab-on-grade fill compaction report SF-26-0708 issued "
      "07/09/2026 - all four tests exceed 95% requirement\" and that \"all test results for materials incorporated into this placement "
      "have been reviewed and are compliant.\" That assertion relies on the density-only, D698-based evaluation and is not supported by "
      "the governing specification basis. The fill compaction is not compliant as tested and reported. (Kendrow email 07/14/2026, "
      "item (b); SF-26-0708, Section 6.)")],
    [("Finding 7 - Placed-material correspondence must be confirmed. ", True),
     ("The D1557 reference (VMT-25-0918-P04) characterizes the Larchwood Pit Package A structural fill (SM/SW-SM). The Contractor's "
      "placement log states the fill was drawn from the stockpile north of Block C, approved for reuse under RFI 079. Under Article "
      "1.4.C the D1557 denominators must be those of the material actually placed; if the stockpiled material differs materially from "
      "the Larchwood Pit material characterized by VMT-25-0918-P04, a new ASTM D1557 Method C determination on the actual placed "
      "material is required before acceptance. This must be attested in the corrective action, with gradation, Atterberg limits, and "
      "USCS classification per Articles 1.4.C, 1.5.A, and 2.1. (Spec 31 20 00 Arts. 1.4.C, 1.5.A, 2.1; RB-FPR-BA-2026 Cover and Note 4; "
      "VMT-25-0918-P04 Sections 1 and 7.)")],
]
for blk in f5b:
    cursor = para_after(cursor)
    for spec in blk:
        text, bold, italic = unpack_spec(spec)
        add_run(cursor, text, bold=bold, italic=italic, size=BODY)

# ======================= 5. CONCLUSION AND RECOMMENDATION =======================
concl = [
    [("Determination:  REJECTED.  ", True),
     ("The slab-on-grade fill compaction recorded in Vantree Field Density Report SF-26-0708 (Tests FD-14 through FD-17, Lift 6, "
      "Block A) is NOT ACCEPTED under Specification Section 31 20 00, Rev.3, Article 3.4.B. Two of the four test locations - FD-14 "
      "(Grid B-3) and FD-17 (Grid G-2) - fail the moisture criterion when evaluated against the governing ASTM D1557 Method C "
      "denominators (gamma_d,max = 128.4 pcf, w_opt = 9.2%; minimum dry density 122.0 pcf; moisture window 8.2% to 11.2%). In "
      "addition, the report itself is non-conforming: it applied the ASTM D698 Standard-Proctor reference (a historical Phase-1 "
      "borrow characterization that does not correspond to the placed material) and evaluated density only, omitting the independent "
      "moisture criterion that Articles 3.4.B, 3.4.D, and 3.7.B require.")],
    [("Verification Register Item 054 is therefore dispositioned REJECTED; the fill is not accepted and the Level-3 / slab-on-grade "
      "hold-point is not released. Re-acceptance will be evaluated under a replacement field density report issued after the "
      "corrective action below is complete and the retests pass both criteria at every location.")],
    [("Is what was done and recorded enough to support the determination? ", True),
     ("The testing that was performed (ASTM D6938, direct transmission, calibrated and standardized gauge, four tests meeting the "
      "one-per-5,000-sf and minimum-three-per-lift frequency, 8-inch lifts, 24-hour reporting) and the placement prerequisites "
      "(proof-rolled and written-accepted subgrade, witnessed test strip, lift-by-lift acceptance of Lifts 1-5) are documented and "
      "compliant. The record is NOT enough to support an ACCEPTED determination because (i) the report used the wrong laboratory "
      "reference standard, (ii) the report omitted the moisture criterion and reported density only, and (iii) two test locations fail "
      "moisture against the correct basis. The determination of REJECTED is, however, fully supported by the record as it stands.")],
    [("Action required - in hand before anything is built on this fill (before placement of the capillary break course and the "
      "slab-on-grade concrete):", True)],
    [("1.  ", True), ("Rework the failing areas at FD-14 (Grid B-3) and FD-17 (Grid G-2): scarify, moisture-condition to within "
      "8.2% to 11.2%, and recompact; or remove and replace. (Article 3.4.C.1.)")],
    [("2.  ", True), ("Retest the reworked areas by Vantree using ASTM D6938; both the density criterion (>= 122.0 pcf / >= 95% of "
      "128.4 pcf) and the moisture criterion (8.2% to 11.2%) must be satisfied at each retest location before the lift is accepted. "
      "(Articles 3.4.C.2 and 3.4.B.)")],
    [("3.  ", True), ("Vantree to issue a corrected / replacement field density report for Lift 6 that (a) uses the ASTM D1557 Method "
      "C denominators for the placed material (gamma_d,max = 128.4 pcf, w_opt = 9.2%; VMT-25-0918-P04), (b) reports percent compaction "
      "and moisture deviation from optimum for every location, and (c) states an accept/reject disposition against Article 3.4.B at "
      "each location, with both criteria evaluated independently and no averaging. (Articles 3.7.B, 3.7.C, and 3.4.D.)")],
    [("4.  ", True), ("Confirm placed-material correspondence: attest, with gradation, Atterberg limits, and USCS classification "
      "(Articles 1.5.A and 2.1), that the material actually placed from the stockpile north of Block C is the Larchwood Pit SM/SW-SM "
      "structural fill characterized by VMT-25-0918-P04. If it differs, perform a new ASTM D1557 Method C determination on the placed "
      "material and re-evaluate all four tests against the new denominators. (Article 1.4.C.)")],
    [("5.  ", True), ("Place on file the subgrade proof-roll written acceptance (Thelbridge memo TPM-26-063, 06/18/2026) and the "
      "06/19/2026 test-strip acceptance. (Articles 1.6.A, 3.2, and 3.4.A.)")],
    [("6.  ", True), ("Confirm that Lifts 1 through 5 acceptance reports (FDR-BA-01 through FDR-BA-05) are on file and were evaluated "
      "against the same D1557 Method C basis; if any prior lift report used the D698 reference, re-evaluate and rework as required by "
      "Article 3.7.C before relying on those lifts. (Articles 1.6.B and 3.7.C.)")],
    [("7.  ", True), ("After the fill is accepted, place the capillary break / drainage course (clean, open-graded crushed stone, "
      "3/4-inch nominal, less than 2% passing the No. 200 sieve) as shown on the Drawings beneath the slab-on-grade. (Article 2.3.)")],
    [("8.  ", True), ("Protect the accepted fill from disturbance, softening by precipitation, freezing, and construction traffic "
      "until covered by permanent construction; rework and retest, at the Contractor's expense, any area disturbed or softened before "
      "cover. (Article 3.8.)")],
    [("This record is issued under the hold-point established in the Marlbeck verification directive of 07/06/2026. In accordance with "
      "that directive, if the corrective action cannot be completed and verified before the 07/22/2026 Level-3 placement, the pour and "
      "any construction on this fill shall be delayed rather than release non-conforming work.")],
]
fill_section(20, concl)

# ======================= Signature block =======================
# P[23] Name, P[24] Title, P[25] company line (already correct), P[26] Date
clear_para(P[23]); add_run(P[23], "Karen Tarbray")
clear_para(P[24]); add_run(P[24], "Materials / QA Reviewer - Thelbridge Project Management Services (Owner's Representative)")
# P[25] keep as-is (already the company line)
clear_para(P[26]); add_run(P[26], "Date:  07/19/2026")

doc.save(OUT)
print("Saved:", OUT)

# quick verification read-back
d2 = Document(OUT)
print("paragraph count:", len(d2.paragraphs), "table count:", len(d2.tables))
print("first lines:")
for p in d2.paragraphs[:8]:
    print("  >", p.text[:90])
