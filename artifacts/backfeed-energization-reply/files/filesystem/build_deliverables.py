#!/usr/bin/env python3
"""Atomic build script: generates Halbray_Backfeed_Reply.docx from the site records as of 07/14/2025."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = "/filesystem/Halbray_Backfeed_Reply.docx"

doc = Document()

# ---- base style ----
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.08

for sec in doc.sections:
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)

def para(text="", bold=False, italic=False, size=None, align=None, space_after=None, space_before=None):
    p = doc.add_paragraph()
    if align is not None: p.alignment = align
    if space_after is not None: p.paragraph_format.space_after = Pt(space_after)
    if space_before is not None: p.paragraph_format.space_before = Pt(space_before)
    if text:
        r = p.add_run(text)
        r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
    return p

def heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(11)
    return p

def bullet(text, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead:
        r = p.add_run(lead); r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p

# ===== Letterhead =====
p = para("ALLENIOM UTILITIES — DER PROGRAM OFFICE (Commissioning)",
         bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
para("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com",
     size=9, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)

# horizontal rule
pr = doc.add_paragraph()
pr.paragraph_format.space_after = Pt(8)
pBdr = pr._p.get_or_add_pPr().makeelement(
    '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pBdr', {})
bottom = pBdr.makeelement(
    '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}bottom', {})
bottom.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'single')
bottom.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}sz', '6')
bottom.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}space', '1')
bottom.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}color', '888888')
pBdr.append(bottom)
pr._p.get_or_add_pPr().append(pBdr)

# ===== Date / addressing =====
para("July 14, 2025", space_after=10)
para("Imogen Strathe", space_after=0)
para("Project Manager", space_after=0)
para("Halbray Community Solar LP", space_after=0)
para("6120 Halbray Road, Kelloway Township, Alleron 07KT", space_after=10)

para("RE:  Pre-PTO backfeed request — Halbray Field Solar Site 3 (PXA-2024-0002), "
     "feeder ALN-159; requested energization 07/29/2025", bold=True, space_after=2)
para("Your letter of 07/09/2025", italic=True, space_after=10)

para("Dear Ms. Strathe,")

# ===== Body =====
para("Thank you for your letter of July 9, 2025 asking Alleniom to energize the step-up transformer "
     "and ac collection system at Halbray Field Solar Site 3 from feeder ALN-159 on July 29, 2025, so that "
     "your contractor can run the inverters' pre-start checks on utility power. This reply is written from "
     "the site's records as they stand today, July 14, 2025.")

para("The short answer: we cannot yet confirm July 29, 2025. One item on the record still stands in the "
     "way — the Kelloway Township final electrical inspection under permit EP-25-0418. Everything else the "
     "records require for a pre-PTO backfeed is satisfied, or is under separate engineering and operations "
     "review and, where that review is recorded, is already accepted. If the inspection on July 24, 2025 "
     "passes and the Township issues final approval, nothing else in these records stands in the way of the "
     "July 29 backfeed.")

# ---- What the records show ----
heading("What the records show")

para("1. The backfeed itself is authorized. Your executed Interconnection Service Agreement "
     "(ISA-Halbray-Field-Site-3, executed 11/18/2024) provides for a pre-PTO backfeed on your written "
     "request, with the generating facility kept disabled and not operating in parallel; parallel operation "
     "begins only with our written permission to operate. Your written request of July 9 satisfies that "
     "condition. Distribution Operations will perform the switching for the backfeed under its own switching "
     "order.")

para("2. Utility-side protection and telemetry are in place and accepted:")
bullet("installed and end-to-end point-to-point tested; accepted by SCADA/EMS Engineering (Marcus Deele) "
       "on 07/02/2025 (TCS-02 §3.6).", lead="Utility RTU — ")
bullet("settings and protection coordination study issued by Distribution Protection Engineering "
       "(N. Achterberg, P.E.) on 06/16/2025 (DPS-07 §5.1, §5.5).", lead="POI recloser — ")
bullet("site acceptance, items 1 to 7, complete and accepted in writing by Distribution Protection "
       "Engineering on 07/07/2025 (DPS-07 §6.2 / §6.3).", lead="POI recloser — ")
bullet("RM-0002 set by Alleniom Metering on 07/08/2025.", lead="Revenue meter — ")

para("3. The installed inverters pass the certified-equipment check. The eight Nordreem NG-XT-225 and four "
     "NG-XT-125 units are listed on the current Certified Equipment List, CEL-2025-Q2 (ENG-PRC-014 §4.1). "
     "The nameplate (2.3 MW ac, four 575 kW skids) matches the executed ISA and the permit scope of work.")

para("4. Two items are correctly not required for the backfeed and apply only at permission to operate: the "
     "witness-test determination (ENG-PRC-014 §4.1) and the System Operations Center confirmation of live "
     "telemetry (TCS-02 §5). Halbray does not appear on the SOC PTO-hold log because its RTU is installed.")

para("5. The application is active and in good standing in the interconnection queue (PXA-2024-0002, status "
     "\u201cISA executed,\u201d not on hold).")

# ---- What stands in the way ----
heading("What stands in the way, and why")

para("The Kelloway Township electrical permit EP-25-0418 (issued 05/12/2025 to Tamsworth Electrical "
     "Constructors Inc., Alleron Electrical Contractor License #EC-11847) states, in its own terms, "
     "\u201cNo permitted work shall be energized before final approval.\u201d Your letter confirms the final "
     "inspection is booked for July 24, 2025. As of today that inspection has not taken place and final "
     "approval has not been issued. Alleniom cannot energize the permitted work before the Township issues "
     "final approval; doing so would contravene the permit condition the Township has placed on the "
     "installation.")

# ---- What has to be done ----
heading("What has to be done, by whom, and by when")

bullet("Tamsworth Electrical Constructors Inc. (the permit holder) must complete the final inspection "
       "booked with the Kelloway Township Building Department on 07/24/2025, and Graham Telford, the "
       "Township's Electrical Inspector, must issue final approval under permit EP-25-0418.")
bullet("Halbray — or Tamsworth on Halbray's behalf — must provide Alleniom's Commissioning group with a "
       "copy of the Township's final approval before energization.")
bullet("Once final approval is on file, Distribution Operations will schedule and perform the backfeed "
       "switching under its own switching order. The July 29 date remains achievable provided the July 24 "
       "inspection passes without corrective work.")

# ---- Separate reviews ----
heading("Separate reviews in progress (for your awareness)")

para("The following are being handled outside the records reviewed for this letter, by the responsible "
     "Alleniom groups, and are not, on the present record, impediments:")
bullet("SCADA/EMS Engineering and Distribution Protection Engineering (both have accepted them; reflected above).",
       lead="RTU and POI recloser — ")
bullet("Distribution Protection Engineering, which issued them and keeps them in its records.",
       lead="Recloser settings and protection coordination study — ")
bullet("Distribution Operations, under its own switching order.",
       lead="Backfeed switching — ")
bullet("Interconnection Studies (Meera Vellanki), under the weekly queue reports — active, not on hold.",
       lead="Queue position — ")
bullet("Interconnection Studies, which keeps them in its records.",
       lead="System impact study and its conditions — ")

# ---- Close ----
para("Please send the final approval to der.program@alleniom.com as soon as it is issued. I will confirm "
     "the July 29 backfeed date — or advise you of any change — as soon as the Township's final approval is "
     "on file and Distribution Operations' switching order is set.", space_before=4)

para("Sincerely,", space_before=10, space_after=14)
para("S. Rennick", bold=True, space_after=0)
para("Commissioning Coordinator", space_after=0)
para("DER Program Office, Alleniom Utilities", space_after=0)
para("der.program@alleniom.com  ·  (612) 555-0100", space_after=0)

para("cc:  DER Program Office file, PXA-2024-0002; Commissioning (S. Rennick); Distribution Operations; "
     "SCADA/EMS Engineering (M. Deele); Distribution Protection Engineering (N. Achterberg, P.E.); "
     "Interconnection Studies (M. Vellanki)",
     size=9, italic=True, space_before=12)

doc.save(OUT)
print("WROTE", OUT)
