#!/usr/bin/env python3
"""
Atomic build script for Item 048 verification deliverables.
1. Builds /filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx from the
   attached Thelbridge_Verification_Memo_TEMPLATE_v2.docx, preserving its sections.
2. Records the register response for Item 048 in the Package A register workbook.
All numerical content is independently verified (see Rev.2 verification script).
"""
import openpyxl
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

TPL = "/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v2.docx"
OUT = "/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx"
REG = "/filesystem/Birchwood/PackageA/00_Program/Thelbridge_Verification_Register_PkgA.xlsx"

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def set_para(p, segments, size=9.0, italic=False, align=None):
    """Replace paragraph content. segments: str or list of (text,bold)."""
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    if isinstance(segments, str):
        segments = [(segments, False)]
    for text, bold in segments:
        run = p.add_run(text)
        run.font.name = "Calibri"
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts'); rpr.append(rfonts)
        rfonts.set(qn('w:ascii'), 'Calibri'); rfonts.set(qn('w:hAnsi'), 'Calibri')
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
    if align is not None:
        p.alignment = align

def add_after(ref_p, segments, size=9.0, italic=False, bold_lead=False,
              space_after=4.0, space_before=None, left_indent=None):
    new_el = OxmlElement('w:p')
    ref_p._p.addnext(new_el)
    np = Paragraph(new_el, ref_p._parent)
    if isinstance(segments, str):
        segments = [(segments, False)]
    for text, bold in segments:
        run = np.add_run(text)
        run.font.name = "Calibri"
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn('w:rFonts'))
        if rfonts is None:
            rfonts = OxmlElement('w:rFonts'); rpr.append(rfonts)
        rfonts.set(qn('w:ascii'), 'Calibri'); rfonts.set(qn('w:hAnsi'), 'Calibri')
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
    pf = np.paragraph_format
    pf.space_after = Pt(space_after)
    if space_before is not None:
        pf.space_before = Pt(space_before)
    if left_indent is not None:
        pf.left_indent = Pt(left_indent)
    return np

def fill_section(anchor, paras, size=9.0):
    """anchor = instruction Paragraph; paras = list of segment specs.
    First spec replaces the instruction para; the rest are inserted after, chained."""
    cur = anchor
    first = True
    for spec in paras:
        segs, kw = spec
        if first:
            set_para(cur, segs, size=size, italic=False)
            if kw.get('space_after') is not None:
                cur.paragraph_format.space_after = Pt(kw['space_after'])
            if kw.get('space_before') is not None:
                cur.paragraph_format.space_before = Pt(kw['space_before'])
            if kw.get('left_indent') is not None:
                cur.paragraph_format.left_indent = Pt(kw['left_indent'])
            first = False
        else:
            cur = add_after(cur, segs, size=size, **kw)
    return cur

# ----------------------------------------------------------------------------
# BUILD MEMO
# ----------------------------------------------------------------------------
doc = Document(TPL)
paras = list(doc.paragraphs)
p_to, p_from, p_date, p_subj = paras[3], paras[4], paras[5], paras[6]
a_purpose, a_docs, a_basis, a_find, a_concl = paras[8], paras[11], paras[14], paras[17], paras[20]
sig_name, sig_title, sig_org, sig_date = paras[23], paras[24], paras[25], paras[26]

# header lines: append value run (10pt) after existing tab
def append_value(p, text):
    run = p.add_run(text)
    run.font.name = "Calibri"
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts'); rpr.append(rfonts)
    rfonts.set(qn('w:ascii'),'Calibri'); rfonts.set(qn('w:hAnsi'),'Calibri')
    run.font.size = Pt(10.0)

append_value(p_to,   "Rachel Marlbeck, University Program Director \u2014 Thornbury State University, Office of Capital Programs")
append_value(p_from, "A. Vance, Project Engineer (Structural/Geotechnical) \u2014 Thelbridge Project Management Services (Owner\u2019s Representative)")
append_value(p_date, "07/20/2026")
append_value(p_subj, "Verification of Register Item 048 \u2014 Block B Plant-Room Shoring Design (Submittal 31-SH-B, Kesterline Rev.1 sealed 06/11/2026, "
                     "as supplemented by Rev.2 under Kesterline letter KE-L-2026-0713 dated 07/13/2026) against logged site groundwater and subsurface conditions \u2014 Package A")

# signature block
set_para(sig_name, "Adrian Vance", size=10.0)
set_para(sig_title, "Project Engineer (Structural/Geotechnical)", size=10.0)
set_para(sig_org, "Thelbridge Project Management Services \u2014 Owner\u2019s Representative", size=10.0)
set_para(sig_date, "07/20/2026", size=10.0)

# ---- SECTION 1: PURPOSE ----
S1 = [
 ([("This memorandum responds to Verification Register Item 048 (Package A), raised 07/10/2026 and due 07/20/2026, which calls for verification of the Block B "
     "plant-room shoring design \u2014 Kesterline Engineering, Submittal 31-SH-B, Rev.1 sealed 06/11/2026, as supplemented by Rev.2 issued under Kesterline letter "
     "KE-L-2026-0713 dated 07/13/2026 \u2014 against the logged site groundwater and subsurface conditions. I have taken this item myself in place of the assigned "
     "geotechnical reviewer. The determination required is whether the shoring design, on its current revision, is verified against the logged groundwater and "
     "subsurface record such that it may support a release of the 08/10/2026 Block B plant-room excavation.", False)], {}),
 ([("The excavation cannot start until this item is closed; it is also conditioned on closure of Item 049 (Block B pile capacity) and the groundwater component of "
     "Item 056, per the Register Schedule. In accordance with the Owner\u2019s directive of 07/06/2026, no permanent work proceeds past a hold-point without a Thelbridge "
     "written verification, and where an item cannot be verified the work is delayed rather than released.", False)], {}),
]
fill_section(a_purpose, S1)

# ---- SECTION 2: DOCUMENTS REVIEWED ----
docs = [
 "Kesterline Engineering, Submittal 31-SH-B, Shoring Calculations, Rev.1, sealed 06/11/2026.",
 "Kesterline Engineering, 31-SH-B Rev.2 Supplement, issued under letter KE-L-2026-0713, sealed 07/13/2026 (attached).",
 "Kelbrook Geotechnical, Inc., Geotechnical Investigation Report, KGI-2024-0417 Rev.2, 02/14/2025 (GIR).",
 "Boring Logs and Groundwater Monitoring, B-01 through B-09 \u2014 19 monitoring rounds, 11/22/2024 through 06/28/2026.",
 "Kelbrook Geotechnical, Field Observation Report \u2014 Excavation and Groundwater, KGI-FO-2026-0528, 05/28/2026.",
 "Vantree Materials Testing, Geotechnical Laboratory Index Test Data, VMT-2024-0917-PkgA-INDEX, 01/09/2025.",
 "Calloway Braddock Structural Engineers, Design Basis Memorandum, CB-DBM-001 Rev.2, 11/14/2025 (DBM).",
 "Calloway Braddock, Pile Design Calculations CB-GEO-004 (Block B), sealed 08/22/2025.",
 "Rowan Bay Constructors, Pile Installation Records \u2014 Block B, 11/06\u201311/21/2025.",
 "Rowan Bay Constructors / Kesterline, Dewatering and Groundwater Control Plan, Submittal 31-DW-A, Rev.1, 06/04/2025.",
 "Sheets S-101 Rev.4 and S-201 Rev.4 (Foundation Plan and Foundation Sections), Calloway Braddock, 05/29/2026.",
 "Thelbridge Verification Register \u2014 Package A, last updated 07/15/2026 (Items 005, 006, 048, 049, 056; Schedule).",
 "Owner directive, R. Marlbeck to A. Vance, 07/06/2026; Level-3 Pour-Readiness Notification, S. Kendrow to A. Vance, 07/14/2026.",
]
S2 = [([(f"{i+1}.  {t}", False)], {}) for i, t in enumerate(docs)]
fill_section(a_docs, S2)

# ---- SECTION 3: BASIS OF REVIEW ----
S3 = [
 ([("The verification is made against the logged groundwater and subsurface conditions: the design\u2019s adopted groundwater regime, stratigraphy and soil "
     "parameters are compared to the monitoring record and the boring/laboratory data, and each Rev.2 stability check (R2.2\u2013R2.7) is independently "
     "re-computed on that basis. Units are kept at project scale (ft, pcf, psf, kips). The governing requirements applied, each cited to its active source, are:", False)], {}),
 ([("\u2022  Design water table El. 742.0 ft; confined piezometric head El. 738.0 ft; top of confined aquifer El. 720.0 ft (GIR \u00a77.1, \u00a77.2, \u00a76.4; DBM \u00a73; Register Item 002).", False)], {}),
 ([("\u2022  Clay aquitard, CL, El. 738.0\u2013720.0 (18 ft), \u03b3 = 120 pcf (GIR \u00a76; Index Test Data SUMMARY); undrained shear strength Su = 900\u20131,100 psf from field vane and UU triaxial testing (GIR \u00a76.3).", False)], {}),
 ([("\u2022  Plant-room subgrade El. 726.0; excavation 68 ft \u00d7 44 ft, 24 ft deep, southwest quadrant of Block B (S-101 Rev.4; Rev.1 \u00a71.1).", False)], {}),
 ([("\u2022  Base-heave factor of safety \u2265 1.50; sliding/rotational factor of safety \u2265 1.50; resisting permanent load taken at 0.9D (DBM \u00a76.2).", False)], {}),
 ([("\u2022  Wall deflection limit H/200 = 1.44 in (Rev.1 \u00a712.3).", False)], {}),
 ([("\u2022  GIR \u00a79.4: the residual 6-ft clay plug above the confined aquifer is not, on its own, sufficient to resist uplift; design mitigation (relief wells or equivalent) is required.", False)], {}),
 ([("\u2022  GIR \u00a79.6: any element penetrating the aquitard (piles, relief wells, shoring) must be sealed at the aquitard to prevent a hydraulic short-circuit; NPDES discharge permitting is required for pumped discharge.", False)], {}),
 ([("\u2022  The Dewatering and Groundwater Control Plan, Submittal 31-DW-A Rev.1, is limited to the Block A footprint by its Article 1.2; it does not extend to Block B and does not relieve the confined artesian head (Register Items 005, 006). Rev.1 \u00a73.4\u2019s dry-excavation assumption is therefore not supportable for Block B, and Rev.2\u2019s withdrawal of it is necessary.", False)], {}),
 ([("\u2022  Thelbridge register disposition terms are VERIFIED / VERIFIED WITH COMMENT / NOT VERIFIED; status values are Open / Closed / Closed-w-Comment. Thelbridge does not use the word \u201capproved\u201d \u2014 that word belongs to the Engineer of Record (Register conventions).", False)], {}),
]
fill_section(a_basis, S3)

# ---- SECTION 4: FINDINGS ----
S4 = [
 ([("Finding 1 \u2014 Groundwater regime: verified match. ", True),
  ("Rev.2 adopts a shallow phreatic table at El. 742.0 and a confined piezometric head at El. 738.0 (aquifer top El. 720.0). The 19-round monitoring record through "
   "06/28/2026 (shallow standpipes P-01, P-03, P-09 reading El. 741.6\u2013742.4; deep piezometers P-04, P-08 reading El. 737.7\u2013738.3), corroborated by Field Observation "
   "Report KGI-FO-2026-0528 and by seepage observed at the Block A cut face at El. 741.8\u2013742.2, confirms El. 742.0 and El. 738.0. No trend was recorded and no response "
   "to fill placement, pile driving or basement excavation was observed. The design water table and confined head match the logged record.", False)], {}),
 ([("Finding 2 \u2014 Stratigraphy and unit weights: verified match. ", True),
  ("Rev.2\u2019s profile (engineered fill El. 750.0\u2013738.0, \u03b3 = 118 pcf; CL clay aquitard El. 738.0\u2013720.0, \u03b3 = 120 pcf; SW-GW below El. 720.0, \u03b3 = 130 pcf) matches the "
   "Index Test Data SUMMARY and the in-footprint borings B-04 and B-06 (clay El. 738.0\u2013720.0; artesian rise to El. 738.2 on penetrating the SW-GW at B-04). The unit weights are confirmed.", False)], {}),
 ([("Finding 3 \u2014 Rev.2 R2.2 base heave: arithmetic verified; carries forward, conditional on the depressurization hold-point. ", True),
  ("With the relief wells holding the confined head at El. 726.5: plug weight W = 6.0 ft \u00d7 120 pcf = 720 psf; 0.9W = 648 psf; upward pressure u = (726.5 \u2212 720.0) \u00d7 62.4 = "
   "405.6 psf; FS = 648 / 405.6 = 1.60 \u2265 1.50 (DBM \u00a76.2). OK. The check is conditional: at the uncontrolled confined head El. 738.0, u = 18.0 \u00d7 62.4 = 1,123 psf and "
   "FS = 0.58 \u2014 the base would heave/blow up. The entire base stability therefore depends on the relief wells achieving and holding El. 726.5, verified by the 72-hour "
   "piezometer confirmation hold and the El. 727.0 stop-work trigger. The check carries forward provided that hold-point is executed.", False)], {}),
 ([("Finding 4 \u2014 Rev.2 R2.3 layered effective-stress loading: arithmetic verified; carries forward. ", True),
  ("\u03c3v0 at subgrade = 250 + 12\u00d7118 + 12\u00d7120 = 3,106 psf; water resultant Pw = \u00bd\u00d762.4\u00d7(742 \u2212 726)\u00b2 = 7,987.2 lb/ft at arm 14.167 ft about the waler (El. 745.5), "
   "Mw = 113,152 ft-lb/ft; total driving = 19,610 lb/ft; driving moment about El. 745.5 = 237,293 ft-lb/ft. All confirmed. Carries forward.", False)], {}),
 ([("Finding 5 \u2014 Rev.2 R2.4 toe embedment: arithmetic verified at the design Su, but CANNOT be carried forward. ", True),
  ("With D = 6.5 ft (tip El. 719.5): pn = 4\u00d7Su \u2212 \u03c3v0; at the design Su = 1,400 psf, pn = 2,494 psf, Pp = 16,211 lb/ft, MR = 368,800 ft-lb/ft, FS = 1.55 \u2265 1.50. "
   "The arithmetic is correct. However, the design Su = 1,400 psf (Rev.1 \u00a73.2, retained by Rev.2) is not supported by the logged subsurface record: GIR \u00a76.3 reports the "
   "undrained shear strength of the CL aquitard as Su = 900\u20131,100 psf from field-vane and UU triaxial testing, consistent with the Index Test Data (CL, PI \u2248 21, "
   "w = 24\u201328%, normally consolidated) and with SPT N = 8\u201313. The value 1,400 psf lies between the UU range and the consolidated-undrained value (1,820 psf) used for "
   "long-term pile capacity in CB-GEO-004; the CU value is not appropriate for a short-term undrained temporary-shoring analysis. Re-computing the toe check at the "
   "logged upper bound Su = 1,100 psf: pn = 4(1,100) \u2212 3,106 = 1,294 psf; Pp = 8,411 lb/ft; MR = 191,350 ft-lb/ft; FS = 191,350 / 237,293 = 0.81 \u2014 fails. At Su = 900 psf, "
   "FS = 0.31. The check is highly sensitive to Su and does not pass on the logged range. R2.4 cannot be carried forward as it stands; the design must either justify "
   "Su \u2265 1,400 psf from logged data or re-run the toe embedment (deeper penetration, a second anchor level, or equivalent) on the logged strength and demonstrate FS \u2265 1.50.", False)], {}),
 ([("Finding 6 \u2014 Rev.2 R2.5 tieback bond: arithmetic verified at 20 psi, but CANNOT be carried forward. ", True),
  ("Tdesign = (19,610 \u2212 16,211/1.5)\u00d76/cos20\u00b0 = 56.2 kips; at \u03c4 = 20 psi, Qult = \u03c0\u00d76\u00d7288\u00d720 = 108.6 kips, FS = 1.93. The arithmetic is correct at 20 psi. "
   "However, the stated anchor geometry (waler El. 745.5, 20\u00b0 below horizontal, 25 ft free + 24 ft bond = 49 ft total) places the bond zone at El. 737.0 to El. 728.7 \u2014 "
   "entirely within the CL clay aquitard (El. 738.0\u2013720.0), not in the dense SW-GW below El. 720.0 as stated in Rev.1 \u00a710.1 and carried into Rev.2. To reach the SW-GW "
   "below El. 720.0 at 20\u00b0 from El. 745.5 requires approximately 75 ft of free length (a ~99 ft anchor), not 49 ft. The 20 psi bond stress is the FHWA-IF-99-015 Table 4 "
   "value for dense sand and gravel and is not applicable to a clay bond zone. On a clay-appropriate bond stress (\u03b1-method, \u03b1 = 0.55, Su = 1,100 psf \u2192 \u03c4 \u2248 4.2 psi; even at "
   "Su = 1,400 psf \u2192 \u03c4 \u2248 5.35 psi), Qult = 22.8\u201329.0 kips, FS = 0.41\u20130.52 \u2014 fails. R2.5 cannot be carried forward as it stands; the design must either re-configure the "
   "anchors so the bond zone genuinely bears in the SW-GW below El. 720.0 (with sealed casing through the aquitard per GIR \u00a79.6) or re-calculate the bond capacity for the "
   "clay bond zone and demonstrate adequacy. The 1.33\u00d7 proof test (74.8 kips) is a construction hold-point that will field-confirm whichever bond is built, but it does not validate the design calculation as submitted.", False)], {}),
 ([("Finding 7 \u2014 Rev.2 R2.6 flexure and R2.7 deflection: arithmetic verified; carry forward, subject to the load/anchor reaction. ", True),
  ("PZ-35 Gr.50, Sx = 48.5 in\u00b3/ft, Fb = 0.6\u00d750 = 30 ksi, Mallow = 30\u00d748.5/12 = 121 kip-ft/ft; Mmax = 62.4 kip-ft/ft, FS = 1.94. Deflection 1.3 in < H/200 = "
   "1.44 in. Both pass and carry forward, noting that Mmax and the deflection depend on the loading (R2.3, verified) and the anchor reaction; if the toe/anchor "
   "corrections of Findings 5\u20136 alter the reaction, R2.6 and R2.7 must be re-run.", False)], {}),
 ([("Finding 8 \u2014 Rev.1 retained sections. ", True),
  ("Per the Rev.2 supersession matrix, Rev.1 \u00a71, \u00a72, \u00a73.1\u20133.3, \u00a74.1, \u00a74.2, \u00a711.3, \u00a711.4, \u00a712 and \u00a713 carry forward, with \u00a713.1 tip elevation amended to "
   "El. 719.5. The retained stratigraphy and unit weights (\u00a73.1\u20133.3) are verified against the Index Test Data (Finding 2), excepting the Su value of \u00a73.2 (Finding 5). "
   "Rev.1 \u00a78 (global overturning and sliding, listed as \u201cremains in force\u201d) CANNOT be carried forward as numbered: its result (overturning FS 2.06) is built on the "
   "superseded dry loading (driving 17,844 lb/ft, tieback 15,354 lb/ft, passive 2,490 lb/ft, toe El. 722.0), all of which Rev.2 replaces. The governing rotational "
   "check is now R2.4 (Finding 5). \u00a78 should either be re-run on the Rev.2 loading or formally superseded by R2.4; the \u00a78.2 number (2.06) is stale.", False)], {}),
 ([("Finding 9 \u2014 Supersession structure: correct and necessary. ", True),
  ("Rev.2 withdraws Rev.1 \u00a73.4 (dry assumption), \u00a74.3, \u00a75, \u00a76, \u00a77, \u00a79 and \u00a710 and replaces them with R2.1\u2013R2.7. The withdrawal of the dry-excavation "
   "assumption is necessary: the only project dewatering plan (31-DW-A Rev.1) is limited to Block A by its Article 1.2 (Register Items 005, 006) and does not relieve "
   "the confined artesian head, so Rev.1\u2019s reliance on a dry cut was never supportable for Block B. Rev.2\u2019s adoption of relief-well depressurization to El. 726.5 is the "
   "correct mitigation for the GIR \u00a79.4 finding that the 6-ft clay plug alone cannot resist uplift (Finding 3). The aquitard-penetration sealing provisions "
   "(sheet-pile interlocks sealed over the aquitard interval; relief-well grout El. 721.0\u2013738.0) address GIR \u00a79.6.", False)], {}),
 ([("Finding 10 \u2014 Effect of the released excavation on the permanent work already built at Block B. ", True),
  ("The plant-room pit (grids H\u2013L / 3\u20135, subgrade El. 726.0) lies within the Block B footprint, directly below and adjacent to the shared Blocks A/B basement mat "
   "already cast 01/12/2026 (underside El. 731.5; the pit subgrade is 5.5 ft below the mat underside) and within the 48-pile group driven 11/06\u201311/21/2025 (tips "
   "El. 686\u2013690). The excavation removes 24 ft of soil (the engineered fill El. 750\u2013738 and the upper 12 ft of clay El. 738\u2013726) from within that footprint, which: "
   "(a) strips lateral support over the upper 24 ft of piles within and adjacent to the pit and removes upper shaft resistance, changing the pile boundary condition "
   "that CB-GEO-004 was based on \u2014 the subject of Item 049, which is also open and not yet verified; "
   "(b) requires temporary confined-aquifer depressurization which, if it fails, produces a base blow-up (FS 0.58 uncontrolled, Finding 3) that would heave the "
   "excavation base and could disturb the aquitard separating the permanent foundations from the confined aquifer; and "
   "(c) induces shoring deflection (1.3 in) and behind-wall settlement (\u22640.5 in at the wall face, tending to zero at 1.5H \u2248 36 ft) that could affect the mat and the "
   "wall-to-mat waterproofing joints B-2, F-2, K-5 if they fall within the zone of influence \u2014 Rev.1 \u00a74.4 asserts the mat is beyond the 1H:1V line; this must be confirmed "
   "against the as-built mat edge (the subject of the Item 056 groundwater component and the Item 050 mat check). "
   "In short, the excavation this item would release does not merely open a hole: it alters the soil-structure boundary conditions for the already-driven piles and the "
   "already-cast mat, and it introduces a temporary hydraulic condition whose failure would damage the very aquitard on which the permanent work relies.", False)], {}),
]
fill_section(a_find, S4)

# ---- SECTION 5: CONCLUSION AND RECOMMENDATION ----
S5 = [
 ([("Determination and disposition. ", True),
  ("The design\u2019s adopted groundwater regime (El. 742.0 shallow; El. 738.0 confined; aquifer top El. 720.0) and stratigraphy/unit weights are verified against the "
   "19-round monitoring record through 06/28/2026 and the in-footprint boring/laboratory data. The Rev.2 supersession of the Rev.1 dry-excavation assumption is "
   "necessary and correct, and the depressurization approach is the right mitigation for GIR \u00a79.4. The base-heave (R2.2), layered-loading (R2.3), flexure (R2.6) and "
   "deflection (R2.7) checks, and the retained Rev.1 sections (less the \u00a73.2 Su value and \u00a78), carry forward. However, two safety-critical checks cannot be carried "
   "forward as they stand: the toe-embedment check (R2.4) relies on an undrained shear strength (1,400 psf) that is above \u2014 and not supported by \u2014 the logged range "
   "(900\u20131,100 psf) and fails on the logged strength (FS 0.81 at Su = 1,100 psf); and the tieback bond check (R2.5) applies a sand/gravel bond stress (20 psi) to a bond "
   "zone that the stated anchor geometry places in the CL clay aquitard (El. 737\u2013729), not in the SW-GW below El. 720.0, and fails on a clay bond stress "
   "(FS 0.41\u20130.52). The Rev.1 \u00a78 overturning check is stale and must be re-run or formally superseded. The design as submitted on Rev.1 as supplemented by Rev.2 is "
   "therefore not verified against the logged groundwater and subsurface conditions. Register disposition: NOT VERIFIED.", False)], {}),
 ([("Checks carried forward as they stand. ", True),
  ("R2.2 base heave (conditional on the depressurization hold-point); R2.3 layered loading; R2.6 flexure; R2.7 deflection; and Rev.1 \u00a71, \u00a72, \u00a73.1, \u00a73.3, \u00a74.1, "
   "\u00a74.2, \u00a711.3, \u00a711.4, \u00a712 and \u00a713 (with \u00a713.1 tip El. 719.5).", False)], {}),
 ([("Checks that cannot be carried forward. ", True),
  ("R2.4 toe embedment (Su basis); R2.5 tieback bond (bond-zone stratum / bond stress); the Rev.1 \u00a73.2 Su value; and Rev.1 \u00a78 overturning/sliding (stale loading).", False)], {}),
 ([("What the released excavation would do to the permanent work. ", True),
  ("As set out in Finding 10, the excavation removes 24 ft of soil from within the Block B footprint beneath and adjacent to the already-cast basement mat "
   "(01/12/2026) and within the already-driven 48-pile group (11/2025), changing the pile and mat boundary conditions and introducing a temporary hydraulic "
   "condition whose failure would heave the base and risk the aquitard. Those consequences are the reason the excavation is separately conditioned on closure of "
   "Item 049 (pile capacity) and the Item 056 groundwater component.", False)], {}),
 ([("What must be produced before the excavation can start, and by whom. ", True),
  ("(1) Kesterline (delegated shoring designer) \u2014 a corrected, sealed supplement re-running R2.4 on the logged undrained strength (900\u20131,100 psf) or documenting a "
   "logged-data basis for Su \u2265 1,400 psf, with FS \u2265 1.50; a corrected R2.5 with the tieback bond zone either re-configured to bear in the SW-GW below El. 720.0 "
   "(sealed casing through the aquitard per GIR \u00a79.6) or re-calculated on a clay bond stress with demonstrated adequacy; and reconciliation or formal supersession of "
   "Rev.1 \u00a78 on the Rev.2 loading. Thelbridge re-verification follows. "
   "(2) Rowan Bay Constructors (Contractor) \u2014 the Block B groundwater-control execution package integrating the relief wells, the three vibrating-wire piezometers, the "
   "72-hour confirmation hold, the El. 727.0 stop-work trigger, and the inclinometer/survey monitoring of Rev.1 \u00a713.2 / R2.7; and the NPDES discharge permit for the "
   "relief-well pumping (GIR \u00a79.6). "
   "(3) Calloway Braddock (EOR, G. Nash) \u2014 confirmation under Item 049 that the Block B piles remain adequate with the soil profile removed by the excavation "
   "(reduced shaft resistance, lost lateral support, downdrag) and that the mat and the wall-to-mat waterproofing are outside the shoring zone of influence or are "
   "protected and monitored. "
   "(4) Thelbridge (A. Vance) \u2014 re-verification and closure of Item 048 on the corrected design; closure of Item 049; and resolution of the Item 056 groundwater "
   "component \u2014 all before the written excavation release.", False)], {}),
 ([("Effect on the 08/10/2026 excavation start. ", True),
  ("Because Item 048 is not verified (two safety-critical checks fail against the logged data), the item is not closed and the excavation it would release is held. "
   "The 08/10/2026 start cannot proceed on that date as planned. The start is further conditioned on the parallel closure of Item 049 (pile capacity, open) and the "
   "Item 056 groundwater component (open). The verification was performed and this disposition issued on the 07/20/2026 due date; the outcome is that the 08/10/2026 "
   "date must move to a date after Kesterline\u2019s corrections are re-verified, Items 049 and the 056 groundwater component are closed, and the relief-well/monitoring "
   "package and anchor proof tests are in place. Consistent with the Owner\u2019s 07/06/2026 directive, the work is delayed rather than released on non-conforming design.", False)], {}),
 ([("Register response to be recorded (A. Vance, 07/20/2026). ", True),
  ("\u201cItem 048 taken by A. Vance in place of assigned reviewer. Verification performed 07/20/2026 against the 19-round groundwater monitoring record (through "
   "06/28/2026) and the in-footprint boring/lab data. Groundwater regime (El. 742.0 shallow; El. 738.0 confined; aquifer top El. 720.0) and stratigraphy/unit weights "
   "verified; Rev.2 supersession of the Rev.1 dry-excavation assumption confirmed necessary and correct (31-DW-A limited to Block A \u2014 Items 005/006); R2.2, R2.3, R2.6, "
   "R2.7 and retained Rev.1 sections carry forward. R2.4 (toe embedment) and R2.5 (tieback bond) cannot be carried forward: R2.4 uses Su = 1,400 psf, above the logged "
   "900\u20131,100 psf (GIR \u00a76.3) and fails on the logged strength (FS 0.81 at Su = 1,100 psf); R2.5 applies the 20-psi sand/gravel bond stress to a bond zone that the stated "
   "49-ft anchor at 20\u00b0 places in the CL clay (El. 737\u2013729), not the SW-GW below El. 720.0, and fails on a clay bond stress. Rev.1 \u00a78 overturning stale. Disposition: NOT "
   "VERIFIED. Design not released; 08/10/2026 excavation held. Kesterline to issue corrected sealed supplement re-verifying R2.4 and R2.5 on the logged conditions; "
   "Thelbridge re-verification, plus closure of Items 049 and 056 (groundwater), required before excavation release. See Verification Memo Item 048.\u201d", False)], {}),
 ([("Status. ", True),
  ("Open. Response by A. Vance (Thelbridge); response date 07/20/2026. The item is not closed \u2014 the design is NOT VERIFIED as submitted; in keeping with the "
   "register convention that an item is closed only when verified, it remains Open. (Register disposition term: NOT VERIFIED.)", False)], {}),
]
fill_section(a_concl, S5)

doc.save(OUT)
print("Saved:", OUT)

# ----------------------------------------------------------------------------
# RECORD REGISTER RESPONSE (Item 048)
# ----------------------------------------------------------------------------
wb = openpyxl.load_workbook(REG)
ws = wb["REGISTER"]
hdr = [c.value for c in ws[2]]
def col(name):
    for i,h in enumerate(hdr):
        if h == name: return i+1
    return None
c_disp = col("Response / Disposition"); c_by = col("Response by")
c_date = col("Response date"); c_stat = col("Status"); c_vdate = col("Verification date")

resp = ("Item 048 taken by A. Vance in place of assigned reviewer. Verification performed 07/20/2026 against the 19-round groundwater monitoring record (through "
        "06/28/2026) and the in-footprint boring/lab data. Groundwater regime (El. 742.0 shallow; El. 738.0 confined; aquifer top El. 720.0) and stratigraphy/unit "
        "weights verified; Rev.2 supersession of the Rev.1 dry-excavation assumption confirmed necessary and correct (31-DW-A limited to Block A \u2014 Items 005/006); "
        "R2.2, R2.3, R2.6, R2.7 and retained Rev.1 sections carry forward. R2.4 (toe embedment) and R2.5 (tieback bond) cannot be carried forward: R2.4 uses Su = 1,400 "
        "psf, above the logged 900\u20131,100 psf (GIR \u00a76.3) and fails on the logged strength (FS 0.81 at Su = 1,100 psf); R2.5 applies the 20-psi sand/gravel bond stress to a "
        "bond zone that the stated 49-ft anchor at 20\u00b0 places in the CL clay (El. 737\u2013729), not the SW-GW below El. 720.0, and fails on a clay bond stress. Rev.1 \u00a78 "
        "overturning stale. Disposition: NOT VERIFIED. Design not released; 08/10/2026 excavation held. Kesterline to issue corrected sealed supplement re-verifying "
        "R2.4 and R2.5 on the logged conditions; Thelbridge re-verification, plus closure of Items 049 and 056 (groundwater), required before excavation release. "
        "See Verification Memo Item 048.")

for r in ws.iter_rows(min_row=3):
    item = str(r[0].value)
    if item == "048":
        r[c_disp-1].value = resp
        r[c_by-1].value = "A. Vance (Thelbridge)"
        r[c_date-1].value = "07/20/2026"
        r[c_stat-1].value = "Open"
        r[c_vdate-1].value = "\u2014"
        print("Updated register row Item 048.")
        break
wb.save(REG)
print("Saved register:", REG)
