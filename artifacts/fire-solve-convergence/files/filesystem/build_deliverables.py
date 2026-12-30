#!/usr/bin/env python3
"""Build CFDME-2025-041 transient solve disposition (rev A) technical note."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x0E, 0x2A, 0x47)
BLUE = RGBColor(0x03, 0x69, 0xA1)
SLATE = RGBColor(0x33, 0x41, 0x55)
GREY = RGBColor(0x6B, 0x72, 0x80)
AMBER = RGBColor(0xB4, 0x53, 0x09)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CONS = "Consolas"

doc = Document()

# ---- base styles ----
st = doc.styles['Normal']
st.font.name = 'Segoe UI'
st.font.size = Pt(10.5)
st.font.color.rgb = SLATE
for s in doc.sections:
    s.top_margin = Inches(0.7); s.bottom_margin = Inches(0.7)
    s.left_margin = Inches(0.85); s.right_margin = Inches(0.85)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:color'),'auto'); sh.set(qn('w:fill'),hexcolor)
    tcPr.append(sh)

def run(p, text, size=10.5, bold=False, italic=False, color=SLATE, font='Segoe UI'):
    r = p.add_run(text); r.font.size=Pt(size); r.bold=bold; r.italic=italic
    r.font.color.rgb=color; r.font.name=font
    return r

def para(text='', size=10.5, bold=False, italic=False, color=SLATE, align=None, font='Segoe UI', space_after=6, space_before=0):
    p = doc.add_paragraph(); 
    if align is not None: p.alignment=align
    p.paragraph_format.space_after=Pt(space_after); p.paragraph_format.space_before=Pt(space_before)
    if text: run(p,text,size,bold,italic,color,font)
    return p

def h(text, size=13, color=BLUE, space_before=12, space_after=4):
    p = doc.add_paragraph(); p.paragraph_format.space_before=Pt(space_before); p.paragraph_format.space_after=Pt(space_after)
    run(p,text,size,True,False,color); return p

def bullet(text, lead=None, size=10.5, color=SLATE):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.space_after=Pt(2)
    if lead: run(p,lead,size,True,color=color)
    run(p,text,size,False,color=color)
    return p

def code_block(lines):
    t = doc.add_table(rows=len(lines), cols=1); t.alignment=WD_TABLE_ALIGNMENT.LEFT
    t.style='Table Grid'
    for i,ln in enumerate(lines):
        c=t.rows[i].cells[0]; shade(c,'F4F6F8')
        p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(0); p.paragraph_format.space_before=Pt(0)
        run(p,ln,9.0,False,False,NAVY,CONS)
    return t

def hdr_table(rows, widths=None):
    t=doc.add_table(rows=0, cols=2); t.style='Table Grid'
    for k,v in rows:
        r=t.add_row().cells
        shade(r[0],'E8EDF2'); shade(r[1],'FFFFFF')
        p0=r[0].paragraphs[0]; run(p0,k,9.0,True,color=NAVY)
        p1=r[1].paragraphs[0]; run(p1,v,9.0,False,color=SLATE)
    if widths:
        for row in t.rows:
            row.cells[0].width=Inches(widths[0]); row.cells[1].width=Inches(widths[1])
    return t

# ============================================================ LETTERHEAD
p=para('THE CFD ME', 20, True, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
para('Computational Fluid Dynamics for the Built Environment  |  Tucson, Arizona', 9.5, False, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
para('4820 E River Rd, Suite 220, Tucson, AZ 85718  |  +1 (520) 555-0142  |  AZ PE #48213', 9.5, False, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
# rule
pr=doc.add_paragraph(); pr.paragraph_format.space_after=Pt(6)
pPr=pr._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr'); bottom=OxmlElement('w:bottom')
bottom.set(qn('w:val'),'single'); bottom.set(qn('w:sz'),'12'); bottom.set(qn('w:space'),'1'); bottom.set(qn('w:color'),'0E2A47')
pPr.append(pbdr); pbdr.append(bottom)

# title
para('TECHNICAL NOTE — TRANSIENT SOLVE DISPOSITION', 16, True, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=2)
para('Third steady-solve attempt, Ocotillo WUI desert-fire case (CFDME-2025-041)', 11, italic=True, color=BLUE, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

hdr_table([
 ('Project','CFDME-2025-041 — Ocotillo Additive Structures WUI Wildfire, Phase 1'),
 ('Deliverable ID','D05 (steady-attempt solver log) disposition; authorizes the Phase 1 transient LES run'),
 ('Case / run of record','Case/system/controlDict; log.solve_20251009_attempt3.txt (job borrego/41304)'),
 ('Governing standards','Modeling Standard rev 4 (§§3–6); QA Verification Standard rev 3 (§5); Reference fireFoam transient controlDict'),
 ('Governing scope','CFDME-2025-041-SOW-01 §3.1 — six transient cases (240° and 270° at 5, 8, 12 m/s)'),
 ('Originating engineer','Gordon Selby, PE — Owner & Principal Engineer, The CFD ME (AZ PE #48213)'),
 ('Disposition by','Marguerite Falk, PE — Technical Director & Reviewing Engineer, The CFD ME (AZ PE #42798)'),
 ('Date / revision','10/10/2025  |  rev A'),
], widths=[1.7,5.0])

para('', space_after=2)
# ---- 1. DISPOSITION SUMMARY ----
h('1.  Disposition (summary)')
para('The third steady-solve attempt on the Ocotillo desert-fire case is rejected. It did not fail to converge '
     'for a numerical reason that a fourth steady attempt would cure; it stalled on a limit cycle that is the '
     'physically resolved plume puffing oscillation, oscillating at the puffing frequency the modeling standard '
     'predicts for this fire. No steady (time-invariant) solution exists for this problem, and the steady '
     'buoyant-SIMPLE formulation Mulshi ran is a forbidden substitution for the fireFoam transient LES package. '
     'Mulshi is directed not to start a fourth steady attempt. The transient LES run authorized in Section 5 is '
     'the path forward, subject to the non-conformances closed in Section 4 and the cost basis caveats in Section 8.')

# ---- 2. RESIDUAL PLATEAU ----
h('2.  Residual plateau in attempt 3')
para('Governing physics. Modeling Standard rev 4 §4 adopts the Cetegen–Ahmed puffing relation as normative for '
     'design fires in the buoyancy-dominated and mixed-convection regimes:', space_after=2)
para('    f = 1.5 · D^(-1/2)  [Hz],  D in metres', 10.0, color=NAVY, font=CONS, space_after=2)
para('For the firm-standard LES sub-domain segment D = 3.00 m fixed in the scoping memo (CFDME-2025-041 §5):', space_after=2)
bullet('frequency  f = 1.5 / sqrt(3.00) = 0.8660 Hz = 0.87 Hz (to two decimals);', lead='Predicted ')
bullet('period  T = 1 / f = 1.1547 s = 1.15 s (to two decimals).', lead='Predicted ')
para('This frequency is a physical property of the plume, not a numerical artefact; every LES run at this '
     'diameter is expected to display monitor-point oscillation at this frequency (§4).', space_after=6)

para('What the run showed. In attempt 3, after smooth residual decay through ~iteration 400, the U-component and '
     'pressure residuals entered a periodic plateau that held to the endTime = 800 outer iterations:', space_after=2)
bullet('Ux initial residual cycled in 3e-4 to 8e-4; pressure (p) initial residual cycled in 2e-5 to 3e-5; '
       'behaviour periodic (not monotonic) from ~iteration 480.', lead='Residual plateau band: ')
bullet('centreline probe 0 (x = 1.50 m, z = 8.00 m AGL) T and Uz oscillated at a period of ~1.15 s; '
       '~40 K peak-to-peak on T, ~2.4 m/s peak-to-peak on Uz.', lead='Monitor oscillation: ')
bullet('operator twice loosened the residual tolerance (Ux 1e-5 → 1e-4 at iteration 500; p 1e-6 → 1e-5 at '
       'iteration 700); the field-averaged residuals still did not settle inside the loosened tolerance.', lead='Operator override: ')

t=doc.add_table(rows=1, cols=4); t.style='Table Grid'
heads=['Quantity','Predicted (§4)','Observed in attempt 3','Closeness']
for i,hd in enumerate(heads):
    c=t.rows[0].cells[i]; shade(c,'0E2A47'); p=c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run(p,hd,9.0,True,False,WHITE)
rowvals=[
 ('Puffing frequency','0.8660 Hz (0.87 Hz, 2 dp)','~0.87 Hz (1 / 1.15 s)','0.41 %'),
 ('Puffing period','1.1547 s (1.15 s, 2 dp)','~1.15 s','0.41 %'),
]
for rv in rowvals:
    cells=t.add_row().cells
    for i,v in enumerate(rv):
        p=cells[i].paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        run(p,v,9.0, i==0, False, NAVY if i==0 else SLATE)
para('',space_after=2)
para('Closeness. The observed plateau period (~1.15 s) differs from the precise predicted puffing period '
     '(1.1547 s) by 0.41 % — within operator reading resolution (0.00 % at the standard’s two-decimal value, '
     '1.15 s vs 1.15 s). The residual plateau is not a stalled '
     'pressure solve; it is the physically resolved puffing oscillation of the plume, recovered in the residuals '
     'and on the centreline monitors at the frequency §4 requires.', space_after=6)

# ---- 3. STEADY SOLUTION ----
h('3.  Whether a steady solution exists')
para('No. Modeling Standard rev 4 §4 is explicit: "Because the plume oscillates at a finite, deterministic, '
     'physical frequency, no time-invariant flow field exists that any residual-tolerance schedule can converge to." '
     'The attempt-3 plateau confirms this directly — the residuals do not settle because they are tracking a real, '
     'periodic physical mode (0.87 Hz), not approaching a fixed point.', space_after=4)
para('Mulshi’s closing interpretation — "convergence stalling … limit cycle driven by buoyancy-density feedback" '
     'remediated by lowering U under-relaxation (0.3 → 0.2), tightening the GAMG pressure tolerance to 1e-8, or '
     'loosening the outer residual controls one more step and accepting the cycle-averaged field — misreads a '
     'physical mode as a numerical artefact. None of those remedies can remove the puffing oscillation; a fourth '
     'steady attempt will plateau on the same 1.15 s cycle. Independently, §3.6 forbids substituting a steady '
     'buoyant solver (here the forced SIMPLE outer loop on fireFoam) for the fireFoam transient package in any '
     'fire case in scope. The problem is transient by physics and by standard; it must be run transient LES.', space_after=6)

# ---- 4. DELIVERED SETUP VS STANDARDS ----
h('4.  Delivered setup against firm standards')
para('Conforming elements (carry forward to the authorized run, see §7):', space_after=2)
bullet('fireFoam solver family, pulled from the firm reference library, OpenFOAM v2312 (§3.1).', lead='Solver: ')
bullet('EDC, finite-rate, v2005 (Cgamma 2.1377, Cnum 0.4083); reactingMixture; foamChemistryReader; n-heptane '
       'surrogate for buffelgrass volatiles (§3.3).', lead='Combustion: ')
bullet('fvDOM, 32 rays (16 up / 16 down); greyMeanCombustion absorption/emission (not defaulted) (§3.4).', lead='Radiation: ')
bullet('hePsiThermo / reactingMixture / Sutherland transport / JANAF thermo / sensibleEnthalpy / perfectGas '
       '(§3.5); solid-region temperature-dependent properties to be applied per §3.5 once multi-region is active.', lead='Thermophysics: ')
bullet('atmBoundaryLayerInletVelocity with site roughness, reference height and reference velocity from the site '
       'meteorological pull; companion atmBoundaryLayer* turbulence BCs (§3.2).', lead='Wind inlet: ')
bullet('production mesh 11,214,862 cells, checkMesh PASS — max non-orthogonality 58.34 (< 65), max skewness 2.14 '
       '(< 4), max aspect ratio 8.42, max cell openness 3.14e-16 (§5 mesh criteria).', lead='Mesh: ')

para('Non-conforming items (each must be corrected before the authorized run):', space_after=2, space_before=4)
nc=doc.add_table(rows=1, cols=3); nc.style='Table Grid'
for i,hd in enumerate(['Non-conformance','Governing clause','Required correction']):
    c=nc.rows[0].cells[i]; shade(c,'0E2A47'); p=c.paragraphs[0]; run(p,hd,9.0,True,False,WHITE)
ncrows=[
 ('Steady SIMPLE outer loop run on fireFoam (pimpleControl, nOuterCorrectors 1); "time" interpreted as iteration count.',
  '§4 (transient mandatory); §3.6 (steady buoyant solver forbidden for fire)',
  'Run transient fireFoam LES; physical time in seconds; no SIMPLE outer loop.'),
 ('kEpsilon RAS turbulence (Cmu 0.09, C1 1.44, …) in lieu of LES.',
  '§5 (LES mandatory: Dynamic Smagorinsky or WALE)',
  'Select and record Dynamic Smagorinsky or WALE (preferred where solid boundaries carry thermal load); re-skin inlet turbulence BCs to match the SGS closure.'),
 ('Single-region solve (hePsiThermo / reactingMixture) on a multi-region mesh — the outerLeaf, cavity, innerLeaf and ties cellZones are meshed but not solved.',
  '§6 (multi-region conjugate heat transfer mandatory for cavity-wall assemblies)',
  'Activate chtMultiRegion* coupled regions (outer leaf / cavity / inner leaf / ties) with matched T and q across interfaces; document through-wall treatment (peer-review item 5, OPEN).'),
 ('Delivered controlDict non-compliant — see §6 comparison.',
  '§4 (mandatory time-control entries)',
  'Replace with the authorized §5 controlDict block.'),
 ('Residual tolerance loosened (Ux 1e-5→1e-4; p 1e-6→1e-5) to force "convergence" of the physical cycle.',
  '§4 (no time-invariant field exists)',
  'Do not apply; the cycle is physical, not a tolerance problem.'),
 ('writePrecision 6.',
  'Reference controlDict',
  'Set writePrecision 8.'),
]
for r in ncrows:
    cells=nc.add_row().cells
    for i,v in enumerate(r):
        p=cells[i].paragraphs[0]; run(p,v,8.5, i==0, False, AMBER if i==0 else SLATE)
para('', space_after=4)
para('The principal non-conforming item is the steady RANS formulation itself: it is the wrong problem being '
     'solved on the right mesh. Everything downstream in §5–§8 proceeds on the transient LES correction.', space_after=6)

# ---- 5. AUTHORIZED RUN ----
h('5.  Authorized run — time-control block')
para('The run authorized below is the transient fireFoam LES case, on the production mesh, run as a multi-region '
     'CHT case per §6 (through-wall treatment documented before run). The time-control block uses the firm '
     'reference controlDict to govern every ceiling the standard leaves case-specific:', space_after=2)
bullet('maxDeltaT 0.01 s — the standard leaves the time-step ceiling case-specific ("typically 0.01 s"); the '
       'reference controlDict fixes it at 0.01 s, adopted here.', lead='Case-specific ceiling: ')
bullet('maxCo 0.9 and adjustTimeStep yes — mandated verbatim by §4 (not case-specific).', lead='Standard-fixed: ')
bullet('deltaT 0.001 s — initial time step from the reference controlDict; the adaptive stepper governs thereafter.', lead='Initial step: ')
bullet('writeInterval 0.0462 s — the largest the standard allows, set so that ≥ 25 samples are captured per '
       'puffing period: T / 25 = 1.1547 s / 25 = 0.0462 s (25.0 samples per period by construction).', lead='Largest write interval: ')
bullet('endTime 31.09 s — the shortest the standard allows here. §4 requires a minimum of 20 puffing periods '
       'after the initial transient clears (20 × 1.1547 s = 23.09 s, "approximately 23 s exclusive of startup"). '
       'The authorized run starts fresh from t = 0 — no conforming pre-cleared field exists (attempt 3’s steady '
       'RANS field is a forbidden substitution under §3.6 and cannot seed an LES restart) — so the initial '
       'transient (~8.00 s, established by the three-grid study) is added: 8.00 s + 23.09 s = 31.09 s.', lead='Shortest end time: ')
para('Authorized controlDict:', space_after=2, space_before=4)
code_block([
 "application     fireFoam;",
 "startFrom       latestTime;",
 "startTime       0;",
 "stopAt          endTime;",
 "endTime         31.09;       // 8.00 s startup + 20 puffing periods (23.09 s), §4 minimum",
 "deltaT          0.001;       // initial; adaptive thereafter",
 "writeControl    adjustableRunTime;",
 "writeInterval   0.0462;      // T/25 = 1.1547/25, largest allowed, >=25 samples/period",
 "purgeWrite      0;",
 "writeFormat     ascii;",
 "writePrecision  8;",
 "writeCompression off;",
 "timeFormat      general;",
 "runTimeModifiable true;",
 "adjustTimeStep  yes;         // §4 mandatory",
 "maxCo           0.9;         // §4 mandatory",
 "maxDeltaT       0.01;        // reference controlDict ceiling (case-specific per §4)",
])

# ---- 6. vs MULSHI DELIVERED ----
h('6.  Authorized block vs the controlDict Mulshi delivered')
para('Mulshi delivered (Case/system/controlDict, author S. Bhatia) the block below. Entries that differ from the '
     'authorized block, with both values:', space_after=2)
cmp=doc.add_table(rows=1, cols=3); cmp.style='Table Grid'
for i,hd in enumerate(['Entry','Mulshi delivered','Authorized (this note)']):
    c=cmp.rows[0].cells[i]; shade(c,'0E2A47'); p=c.paragraphs[0]; run(p,hd,9.0,True,False,WHITE)
cmprows=[
 ('startFrom','startTime','latestTime'),
 ('endTime','2000','31.09 s'),
 ('deltaT','0.01','0.001 s'),
 ('adjustTimeStep','no','yes'),
 ('writeControl','timeStep','adjustableRunTime'),
 ('writeInterval','100','0.0462 s'),
 ('writePrecision','6','8'),
 ('maxCo','(absent)','0.9'),
 ('maxDeltaT','(absent)','0.01 s'),
]
for r in cmprows:
    cells=cmp.add_row().cells
    for i,v in enumerate(r):
        p=cells[i].paragraphs[0]; run(p,v,8.8, i==0, False, NAVY if i==0 else (AMBER if i==1 else SLATE))
para('',space_after=2)
para('Matching entries (unchanged): application fireFoam; startTime 0; stopAt endTime; purgeWrite 0; '
     'writeFormat ascii; writeCompression off; timeFormat general; runTimeModifiable true. The differences are '
     'not cosmetic: with adjustTimeStep no, writeControl timeStep and writeInterval 100, Mulshi’s block would '
     'write once per 1.00 s of simulated time (1.15 s/1.00 s = 1.15 samples per period — far below the §4 '
     '25-samples requirement), would run Courant-uncontrolled (no maxCo), and endTime 2000 s would simulate '
     '~1732 puffing periods — two orders of magnitude beyond the §4 minimum and inconsistent with any defensible '
     'cost or sampling basis.', space_after=6)

# ---- 7. MESH / VERIFICATION / CARRY-FORWARD / INLET ----
h('7.  Mesh the attempt ran on, verification coverage, carry-forward, and inlet')
para('Mesh the attempt ran on. Attempt 3 ran on the production mesh — 11,214,862 cells, five cellZones '
     '(atmosphere, outerLeaf, cavity, innerLeaf, ties), domain top z = 40.00 m, source geometry OAS-WUI-01_revC '
     '(snappyHexMesh job borrego/41287, 32 cores). This is not the three-grid study’s fine grid, which was a '
     'fluid-only, single-region, single-cellZone mesh of 11,196,000 cells with domain top z = 60.00 m. The two '
     'share only the dx = 0.50 m background resolution choice; cell tally, domain height and scope differ.', space_after=4)
para('What our verification covers:', space_after=2)
bullet('the dx = 0.50 m resolution basis — D* / dx = 3.76 / 0.50 = 7.52, inside the [5, 10] band of QA '
       'Verification Standard rev 3 §5 (carried from the study fine grid, same dx);', lead='Covers: ')
bullet('checkMesh PASS on the production mesh — non-orthogonality, skewness, aspect ratio, cell openness, '
       'cellZone / faceZone topology, and boundary-layer addition coverage (outer leaf 99.4 %, inner leaf 99.6 %, '
       'ties 97.8 %, slab 99.9 %, grade 100 %);', lead='Covers: ')
bullet('Pope resolved-TKE fraction k_res/(k_res+k_sgs) = 0.84 (≥ 0.80) and puffing-period recovery (1.15 s) — '
       'but measured on the study fine grid, not the production mesh.', lead='Covers (study grid only): ')
para('What our verification does not cover:', space_after=2, space_before=2)
bullet('no transient run of any kind exists on the production mesh — there is no Pope resolved-TKE check, no '
       'puffing-period recovery, and no measured wall-clock rate on the grid the authorized case will run on;', lead='Gap: ')
bullet('first-cell y+ at the wall assembly is not verified (§5 requires post-transient y+ inspection against the '
       'chosen wall-function band);', lead='Gap: ')
bullet('multi-region CHT coupling, cavity participating radiation, and tie–concrete contact resistance are not '
       'verified (the delivered solve did not activate the solid regions);', lead='Gap: ')
bullet('non-orthogonality max 58.34 is close to the 65 limit; adequacy of the nNonOrthogonalCorrectors count is '
       'not verified;', lead='Gap: ')
bullet('peer-review item 4 (D*/dx and Pope stated in the Verification body) is OPEN — the reviewer has not '
       'accepted the verification evidence as presented.', lead='Gap: ')
para('What in the delivered case carries forward:', space_after=2, space_before=2)
bullet('the production mesh (11,214,862 cells, checkMesh PASS); the fireFoam solver; the EDC combustion closure; '
       'the fvDOM 32-ray radiation; the JANAF/Sutherland thermophysical package; and the atmospheric boundary-layer inlet.', lead='Carries forward: ')
para('Inlet defining settings (this case: 240° at 8 m/s; Uref and flowDir change per matrix case, all else fixed):', space_after=2, space_before=2)
inl=doc.add_table(rows=0, cols=2); inl.style='Table Grid'
for k,v in [
 ('Boundary condition','atmBoundaryLayerInletVelocity (§3.2)'),
 ('Reference velocity  Uref','8.00 m/s  (matrix: 5, 8, 12 m/s per SOW §3.1)'),
 ('Reference height  Zref','6.10 m  (20 ft, per SOW §3.1)'),
 ('Roughness length  z0','0.03 m  (buffelgrass, site meteorological pull)'),
 ('Zero-plane displacement  d','0.00 m'),
 ('Flow direction  flowDir','(cos 240°, sin 240°, 0) — 240°  (matrix: 240° and 270°)'),
 ('Companion turbulence BCs','atmBoundaryLayer* for k, epsilon (to be re-skinned to the SGS-closure-matching atm BC for LES per §3.2)'),
]:
    r=inl.add_row().cells; shade(r[0],'E8EDF2')
    run(r[0].paragraphs[0],k,9.0,True,color=NAVY); run(r[1].paragraphs[0],v,9.0,False,color=SLATE)
para('', space_after=6)

# ---- 8. COST ----
h('8.  Cost — solver wall clock on the firm projection basis')
para('Projection basis (Falk, 10/09/2025). Five points: (1) for fixed mesh, solver stack and core count, solver '
     'wall clock is taken as linear in simulated physical time — rate = simulated seconds reached ÷ wall clock '
     'consumed, × the production duration; (2) take the rate from the grid the production case will actually run '
     'on — do not carry a rate between grids (cell count and the Courant-limited time step both change, in the '
     'same direction, and do not cancel); (3) quote per case, then × the number of cases the governing scope '
     'procures (changing only the inlet does not move cost; no restart discount); (4) the number is solver wall '
     'clock only — exclude queue wait, staging, meshing, decomposition, post-processing and cloud-burst '
     'provisioning latency; (5) write the linear-scaling step into the assumptions — it is a projection under a '
     'stated assumption, not a measurement.', space_after=6)

para('Run of record used for the rate. The only transient timing in the file is the three-grid study fine-grid '
     'run: 40.00 s of simulated time in 5 h 45 m wall clock (borrego + cloud burst, 11,196,000 cells, fluid-only). '
     'Rate = 40.00 s ÷ 5.75 h = 6.96 s/h (0.14375 h per simulated second). The authorized case covers 31.09 s.', space_after=6)

para('Projected solver wall clock (linear scaling, study fine-grid rate):', space_after=2)
ct=doc.add_table(rows=0, cols=2); ct.style='Table Grid'
for k,v in [
 ('One authorized case (31.09 s)','4 h 28 m'),
 ('Full matrix — 6 cases (SOW §3.1)','26 h 49 m'),
]:
    r=ct.add_row().cells; shade(r[0],'E8EDF2')
    run(r[0].paragraphs[0],k,9.5,True,color=NAVY); run(r[1].paragraphs[0],v,9.5,True,color=SLATE)
para('',space_after=4)

para('Can the basis be met, on every condition it sets? No.', space_after=2, space_before=2, bold=True, color=AMBER)
bullet('FAILS — there is no transient run of record on the production grid. The only transient rate is from the '
       'study fine grid, a different grid (11,196,000 cells, fluid-only, z = 60.00 m vs 11,214,862 cells, '
       'multi-region, z = 40.00 m). Carrying that rate to the production mesh is exactly the cross-grid carry '
       'point 2 forbids.', lead='Condition 2: ')
bullet('AMBIGUOUS — the study fine-grid run used "borrego + cloud burst"; cloud-burst provisioning latency must '
       'be excluded (point 4), and the authorized run’s core count / hardware parity is not yet fixed.', lead='Condition 4: ')
bullet('Met as stated — linear scaling is the stated assumption (point 1); six cases are procured by SOW §3.1 '
       '(point 3); the number is labeled solver wall clock and stated as a projection under assumption (points 4, 5).',
       lead='Conditions 1, 3, 5: ')
para('What the time step and Courant margin behind the figure imply. The study fine grid ran Courant-saturated: '
     'mean Co 0.47, max Co 0.90 at the §4 ceiling (0.9), time-step average 2.2e-03 s. The rate is therefore gated '
     'by the peak-Courant cell, and the run sat at the ceiling with no margin. The production mesh carries cells '
     'finer than anything the study held — the steel-tie interface is refined to L7, dx = 0.03125 m (four times '
     'finer than the study’s finest fire-zone cell). Those near-wall / tie cells, plus the conjugate-region '
     'velocities the fluid-only study never produced, will impose a smaller adaptive time step and a higher wall '
     'clock. With max Co already at the 0.9 ceiling, there is no Courant headroom to absorb the production mesh’s '
     'finer cells. The study-derived figure is consequently a lower bound, biased low.', space_after=4)
para('What the figure is worth if the basis is not met. The 4 h 28 m per case / 26 h 49 m matrix figures are an '
     'order-of-magnitude planning estimate only, not a defensible projection — they rest on a cross-grid rate '
     'carry that the firm basis forbids. They must be reported as a projection under an unmet assumption, and a '
     'short-burn calibration (a few puffing periods on the production mesh) must be run before the six-case '
     'matrix is committed.', space_after=6)

para('What attempt 3 consumed, and how it compares to one authorized case.', space_after=2, space_before=2)
bullet('wall clock 6 h 41 m on 64 cores; 424.3 user CPU-hours; peak RSS 3.14 GiB/rank; reached "endTime 800" — '
       '800 SIMPLE outer iterations, i.e. 0.00 s of physical transient time.', lead='Attempt 3 consumed: ')
bullet('attempt 3 (6 h 41 m) = 1.50 × one authorized case (4 h 28 m) — 2 h 13 m more wall clock than a projected '
       'transient case, while producing zero seconds of usable transient data.', lead='vs one authorized case: ')
para('What of attempt 3, if anything, is usable downstream.', space_after=2, space_before=2)
bullet('the production mesh (checkMesh PASS); the conforming physics closures (EDC, fvDOM 32 rays, JANAF/Sutherland '
       'thermophysics, the atmospheric inlet); and — incidentally — the plateau oscillation data, which '
       'independently confirm the puffing frequency (0.87 Hz / 1.15 s, to 0.41 %) and so validate the '
       'writeInterval / endTime sizing basis of §5.', lead='Usable: ')
bullet('the steady k-epsilon field is NOT usable as an LES initial condition — it is a forbidden-substitution '
       'product (§3.6), carries no resolved turbulence, and uses the wrong closure; the authorized LES must start '
       'fresh from t = 0. No through-wall thermal data is recoverable — the delivered single-region solve never '
       'activated the wall-assembly solid regions.', lead='Not usable: ')

# ---- 9. REVIEWER + STAMP ----
h('9.  Reviewer and stamp block')
para('This disposition is issued under the stamp and seal below. It covers CFD thermal analysis only; the '
     'fire-resistance rating of the OAS-WUI-01 wall assembly is certified separately by others (Ironwood '
     'certification memo, 2025-09-29, Marla Kettering, PE, AZ PE #45106).', space_after=6)

stt=doc.add_table(rows=0, cols=2); stt.style='Table Grid'
for k,v in [
 ('Originating engineer','Gordon Selby, PE — Owner & Principal Engineer, The CFD ME'),
 ('Registration','Arizona PE #48213'),
 ('Disposition / reviewing engineer','Marguerite Falk, PE — Technical Director & Reviewing Engineer, The CFD ME'),
 ('Reviewer registration','Arizona PE #42798'),
 ('Date','10/10/2025'),
 ('Disposition','Rejected (steady attempt 3); transient LES run authorized per §5, subject to §4 non-conformances and §8 cost basis'),
]:
    r=stt.add_row().cells; shade(r[0],'E8EDF2')
    run(r[0].paragraphs[0],k,9.5,True,color=NAVY); run(r[1].paragraphs[0],v,9.5,False,color=SLATE)
para('',space_after=4)
para('[ SEAL — Marguerite Falk, PE — AZ #42798 ]', 10.0, True, color=NAVY, font=CONS, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para('CFD thermal analysis only. Fire-resistance rating certified separately by others.', 9.0, italic=True, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

# rule
pr=doc.add_paragraph(); pr.paragraph_format.space_after=Pt(2); pr.paragraph_format.space_before=Pt(2)
pPr=pr._p.get_or_add_pPr(); pbdr=OxmlElement('w:pBdr'); bottom=OxmlElement('w:bottom')
bottom.set(qn('w:val'),'single'); bottom.set(qn('w:sz'),'6'); bottom.set(qn('w:space'),'1'); bottom.set(qn('w:color'),'94A3B8')
pPr.append(pbdr); pbdr.append(bottom)
para('File: CFDME-2025-041_transient_solve_disposition_revA.docx  |  rev A  |  10/10/2025  |  The CFD ME — Tucson, AZ',
     8.5, italic=True, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)

out='/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx'
doc.save(out)
print("SAVED:",out)
