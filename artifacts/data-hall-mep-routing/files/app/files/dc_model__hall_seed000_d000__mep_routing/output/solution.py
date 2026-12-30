#!/usr/bin/env python3
"""
Data Hall MEP Coordination Model — IFC4
dc_model hall_seed000_d000

Builds the complete coordinated 3D model of a ~27×21 m data hall (128 cabinets)
with overhead cable tray, power busway, and chilled-water pipe routed clash-free.
All geometry is baked as literals from the seven-sheet drawing set.
"""
import sys, json, os
import ifcopenshell
from ifcopenshell import guid

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"

# ────────────────────────── CONSTANTS (mm) ──────────────────────────
ROOM_X, ROOM_Y = 27000, 21000
WALL_T = 200
CEILING_Z = 4200
PLENUM_DEPTH = 600
FF_Z = 0

RACK_W, RACK_D, RACK_H = 600, 1070, 2000
COL_W, COL_D = 600, 600
CRAH_W, CRAH_D, CRAH_H = 900, 900, 2200
PDU_W, PDU_D, PDU_H = 600, 1070, 2100

TRAY_W, TRAY_H = 600, 100
BUSWAY_W, BUSWAY_H = 200, 100
PIPE_OD = 48.3
PIPE_INS = 25.4
PIPE_TOTAL_OD = PIPE_OD + 2 * PIPE_INS   # ≈ 99.1

TRAY_Z   = 2700
PIPE_Z   = 2900
BUSWAY_Z = 3100

SPRINK_DEFLECTOR_Z = 3800
SPRINK_CLEAR_BELOW = 460
HEADROOM_MIN = 2600

RACK_X0 = 9000
RACK_DX = 600
N_RACKS = 16

PAIRS = [
    (2955, 5025),
    (7295, 9365),
    (11635, 13705),
    (15975, 18045),
]
HOT_AISLE_YS = [3990, 8330, 12670, 17010]

COLUMNS = [
    (6750, 5250), (6750, 10500), (6750, 15750),
    (13500, 10500),
    (20250, 5250), (20250, 10500), (20250, 15750),
]

CRAHS = [
    (19500, 3500), (19500, 8500), (19500, 13500), (19500, 17500),
    (1500, 3500), (1500, 17500),
]

PDUS = [
    (21500, 3000), (21500, 9500), (21500, 14000), (21500, 18000),
]

HEADER_X = 18300
ENTRY_X  = ROOM_X - WALL_T   # 26800
ENTRY_Y  = 10500
DETOUR_Y = 9000
RACK_X_LEFT  = RACK_X0 - RACK_W // 2          # 8700
RACK_X_RIGHT = RACK_X0 + (N_RACKS - 1) * RACK_DX + RACK_W // 2  # 18300

# ────────────────────────── IFC SETUP ──────────────────────────
f = ifcopenshell.file(schema="IFC4")

# deterministic GUID generator
_gCounter = 0
def _guid():
    global _gCounter
    _gCounter += 1
    h = f"000000000000000000000000{_gCounter:010x}"
    return guid.compress(h[-32:])

org = f.create_entity("IfcOrganization", Identification="MEPCO", Name="MEP Coord")
person = f.create_entity("IfcPerson", Identification="coord",
                         FamilyName="Coord", GivenName="MEP", Roles=None, Addresses=None)
porg = f.create_entity("IfcPersonAndOrganization",
                       ThePerson=person, TheOrganization=org, Roles=None)
app = f.create_entity("IfcApplication", ApplicationDeveloper=org,
                      Version="1.0", ApplicationFullName="DCM", ApplicationIdentifier="dcm")
owner_hist = f.create_entity("IfcOwnerHistory", OwningUser=porg,
                             OwningApplication=app, State="READWRITE",
                             ChangeAction="ADDED", LastModifiedDate=1700000000,
                             CreationDate=1700000000)

len_unit = f.create_entity("IfcSIUnit", UnitType="LENGTHUNIT",
                           Prefix="MILLI", Name="METRE")
unit_assign = f.create_entity("IfcUnitAssignment", Units=[len_unit])

wcs_loc = f.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0))
wcs_axis = f.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
wcs_ref = f.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0))
wcs = f.create_entity("IfcAxis2Placement3D", Location=wcs_loc, Axis=wcs_axis, RefDirection=wcs_ref)
ctx = f.create_entity("IfcGeometricRepresentationContext",
                      ContextType="Model", CoordinateSpaceDimension=3,
                      Precision=0.1, WorldCoordinateSystem=wcs)

project = f.create_entity("IfcProject", GlobalId=_guid(), OwnerHistory=owner_hist,
                          Name="Data Hall", Description="hall_seed000_d000",
                          ObjectType=None, LongName="Data Center Model",
                          Phase="coordination", RepresentationContexts=[ctx],
                          UnitsInContext=unit_assign)

site_lp = f.create_entity("IfcLocalPlacement", PlacementRelTo=None, RelativePlacement=wcs)
site = f.create_entity("IfcSite", GlobalId=_guid(), OwnerHistory=owner_hist,
                       Name="Site", CompositionType="ELEMENT", ObjectPlacement=site_lp)

bldg_place = f.create_entity("IfcAxis2Placement3D", Location=wcs_loc, Axis=wcs_axis, RefDirection=wcs_ref)
bldg_lp = f.create_entity("IfcLocalPlacement", PlacementRelTo=site_lp, RelativePlacement=bldg_place)
building = f.create_entity("IfcBuilding", GlobalId=_guid(), OwnerHistory=owner_hist,
                           Name="Data Hall Building", CompositionType="ELEMENT",
                           ObjectPlacement=bldg_lp)

stry_place = f.create_entity("IfcAxis2Placement3D", Location=wcs_loc, Axis=wcs_axis, RefDirection=wcs_ref)
stry_lp = f.create_entity("IfcLocalPlacement", PlacementRelTo=bldg_lp, RelativePlacement=stry_place)
storey = f.create_entity("IfcBuildingStorey", GlobalId=_guid(), OwnerHistory=owner_hist,
                         Name="Ground Floor", CompositionType="ELEMENT",
                         ObjectPlacement=stry_lp, Elevation=0.0)

spc_place = f.create_entity("IfcAxis2Placement3D", Location=wcs_loc, Axis=wcs_axis, RefDirection=wcs_ref)
spc_lp = f.create_entity("IfcLocalPlacement", PlacementRelTo=stry_lp, RelativePlacement=spc_place)
space = f.create_entity("IfcSpace", GlobalId=_guid(), OwnerHistory=owner_hist,
                        Name="Data Hall", CompositionType="ELEMENT", ObjectPlacement=spc_lp)

f.create_entity("IfcRelAggregates", GlobalId=_guid(), OwnerHistory=owner_hist,
                RelatingObject=project, RelatedObjects=[site])
f.create_entity("IfcRelAggregates", GlobalId=_guid(), OwnerHistory=owner_hist,
                RelatingObject=site, RelatedObjects=[building])
f.create_entity("IfcRelAggregates", GlobalId=_guid(), OwnerHistory=owner_hist,
                RelatingObject=building, RelatedObjects=[storey])
f.create_entity("IfcRelAggregates", GlobalId=_guid(), OwnerHistory=owner_hist,
                RelatingObject=storey, RelatedObjects=[space])

# ────────────────────────── HELPERS ──────────────────────────
def M(v):
    return v / 1000.0

def placement(x, y, z, axis=(0.,0.,1.), ref=(1.,0.,0.)):
    loc = f.create_entity("IfcCartesianPoint", Coordinates=(M(x), M(y), M(z)))
    ax = f.create_entity("IfcDirection", DirectionRatios=axis)
    rd = f.create_entity("IfcDirection", DirectionRatios=ref)
    a2 = f.create_entity("IfcAxis2Placement3D", Location=loc, Axis=ax, RefDirection=rd)
    return f.create_entity("IfcLocalPlacement", PlacementRelTo=stry_lp, RelativePlacement=a2)

def rect_profile(xd, yd, name=None):
    return f.create_entity("IfcRectangleProfileDef", ProfileType="AREA",
                           ProfileName=name, Position=None, XDim=float(xd), YDim=float(yd))

def circle_profile(dia, name=None):
    return f.create_entity("IfcCircleProfileDef", ProfileType="AREA",
                           ProfileName=name, Position=None, Radius=float(dia)/2.0)

def extrude(profile, depth, direction=(0.,0.,1.)):
    d = f.create_entity("IfcDirection", DirectionRatios=direction)
    return f.create_entity("IfcExtrudedAreaSolid", SweptArea=profile,
                           Position=None, ExtrudedDirection=d, Depth=float(depth))

def body_rep(solid):
    return f.create_entity("IfcProductDefinitionShape", Representations=[
        f.create_entity("IfcShapeRepresentation", ContextOfItems=ctx,
                        RepresentationIdentifier="Body", RepresentationType="SweptSolid",
                        Items=[solid])])

def make_elem(cls, name, obj_type, pl, rep, ptype=None):
    e = f.create_entity(cls, GlobalId=_guid(), OwnerHistory=owner_hist,
                        Name=name, Description=None, ObjectType=obj_type,
                        ObjectPlacement=pl, Representation=rep, Tag=None)
    if ptype is not None:
        e.PredefinedType = ptype
    return e

def add_pset(elem, pset_name, props):
    prop_list = []
    for pn, pv in props:
        if isinstance(pv, float):
            val = f.create_entity("IfcReal", wrappedValue=pv)
        elif isinstance(pv, int):
            val = f.create_entity("IfcInteger", wrappedValue=pv)
        elif isinstance(pv, bool):
            val = f.create_entity("IfcBoolean", wrappedValue=pv)
        elif isinstance(pv, str):
            val = f.create_entity("IfcLabel", wrappedValue=pv)
        else:
            val = pv
        prop_list.append(f.create_entity("IfcPropertySingleValue",
                                         Name=pn, Description=None,
                                         NominalValue=val, Unit=None))
    ps = f.create_entity("IfcPropertySet", GlobalId=_guid(), OwnerHistory=owner_hist,
                         Name=pset_name, Description=None, HasProperties=prop_list)
    f.create_entity("IfcRelDefinesByProperties", GlobalId=_guid(),
                    OwnerHistory=owner_hist, RelatedObjects=[elem],
                    RelatingPropertyDefinition=ps)

_all_elements = []
def register(elem):
    _all_elements.append(elem)
    return elem

def vertical_box(cls, name, obj_type, cx, cy, z0, xd, yd, height,
                 ptype=None, axis=(0.,0.,1.), ref=(1.,0.,0.)):
    prof = rect_profile(xd, yd)
    sol = extrude(prof, height)
    rep = body_rep(sol)
    pl = placement(cx, cy, z0, axis, ref)
    e = make_elem(cls, name, obj_type, pl, rep, ptype)
    return register(e)

# ── segment endpoint adjustment for junctions ──
def adjust_endpoints(segments, junctions, half_w):
    """Pull back segment endpoints that coincide with junction points by half_w."""
    result = []
    for name, x1, y1, x2, y2 in segments:
        for jx, jy in junctions:
            if abs(x1 - jx) < 0.5 and abs(y1 - jy) < 0.5:
                if abs(x2 - x1) > 0.5:    # X-dir
                    x1 = x1 + half_w if x2 > x1 else x1 - half_w
                else:                       # Y-dir
                    y1 = y1 + half_w if y2 > y1 else y1 - half_w
            if abs(x2 - jx) < 0.5 and abs(y2 - jy) < 0.5:
                if abs(x2 - x1) > 0.5:    # X-dir
                    x2 = x2 + half_w if x1 > x2 else x2 - half_w
                else:                       # Y-dir
                    y2 = y2 + half_w if y1 > y2 else y2 - half_w
        result.append((name, x1, y1, x2, y2))
    return result

def horiz_rect_segment(cls, name, obj_type, x1, y1, z, x2, y2,
                       width, height, ptype=None):
    dx, dy = x2 - x1, y2 - y1
    if abs(dx) > 0.5 and abs(dy) < 0.5:
        length = abs(dx); sx = min(x1, x2); cy = y1
        axis_d = (1., 0., 0.); ref_d = (0., 1., 0.)
        pl = placement(sx, cy, z, axis_d, ref_d)
    elif abs(dy) > 0.5 and abs(dx) < 0.5:
        length = abs(dy); cx = x1; sy = min(y1, y2)
        axis_d = (0., 1., 0.); ref_d = (1., 0., 0.)
        pl = placement(cx, sy, z, axis_d, ref_d)
    else:
        raise ValueError(f"Segment {name} not axis-aligned: dx={dx} dy={dy}")
    prof = rect_profile(width, height)
    sol = extrude(prof, length)
    rep = body_rep(sol)
    e = make_elem(cls, name, obj_type, pl, rep, ptype)
    add_pset(e, "Pset_DCM_RouteSegment", [
        ("ServiceType", obj_type),
        ("Elevation", float(z)),
        ("Length", float(length)),
        ("UnderFloor", z < 0),
        ("Direction", "X" if abs(dx) > 0.5 else "Y"),
    ])
    return register(e)

def horiz_pipe_segment(name, obj_type, x1, y1, z, x2, y2, outer_dia, ptype=None):
    dx, dy = x2 - x1, y2 - y1
    if abs(dx) > 0.5 and abs(dy) < 0.5:
        length = abs(dx); sx = min(x1, x2); cy = y1
        axis_d = (1., 0., 0.); ref_d = (0., 1., 0.)
        pl = placement(sx, cy, z, axis_d, ref_d)
    elif abs(dy) > 0.5 and abs(dx) < 0.5:
        length = abs(dy); cx = x1; sy = min(y1, y2)
        axis_d = (0., 1., 0.); ref_d = (1., 0., 0.)
        pl = placement(cx, sy, z, axis_d, ref_d)
    else:
        raise ValueError(f"Pipe {name} not axis-aligned")
    prof = circle_profile(outer_dia)
    sol = extrude(prof, length)
    rep = body_rep(sol)
    e = make_elem("IfcPipeSegment", name, obj_type, pl, rep, ptype)
    add_pset(e, "Pset_DCM_RouteSegment", [
        ("ServiceType", obj_type),
        ("Elevation", float(z)),
        ("Length", float(length)),
        ("UnderFloor", z < 0),
        ("OuterDiameter", float(outer_dia)),
        ("InsulationThickness", float(PIPE_INS)),
        ("Direction", "X" if abs(dx) > 0.5 else "Y"),
    ])
    return register(e)

# ────────────────────────── SLABS & FLOOR ──────────────────────────
# Structural slab (plenum floor) — below the access floor
floor_prof = rect_profile(ROOM_X, ROOM_Y)
floor_sol = extrude(floor_prof, PLENUM_DEPTH)
floor_rep = body_rep(floor_sol)
floor_pl = placement(ROOM_X/2, ROOM_Y/2, -PLENUM_DEPTH)
register(make_elem("IfcSlab", "Access Floor", "RaisedAccessFloor",
                   floor_pl, floor_rep, "FLOOR"))
add_pset(_all_elements[-1], "Pset_DCM_Floor", [
    ("PlenumDepth", float(PLENUM_DEPTH)),
    ("FinishedFloorElevation", 0.0),
])

# Ceiling slab
ceil_prof = rect_profile(ROOM_X, ROOM_Y)
ceil_sol = extrude(ceil_prof, 200)
ceil_rep = body_rep(ceil_sol)
ceil_pl = placement(ROOM_X/2, ROOM_Y/2, CEILING_Z)
register(make_elem("IfcSlab", "Ceiling Slab", "Ceiling",
                   ceil_pl, ceil_rep, "ROOF"))
add_pset(_all_elements[-1], "Pset_DCM_Ceiling", [
    ("SoffitElevation", float(CEILING_Z)),
])

# ────────────────────────── WALLS (Z=0 to ceiling) ──────────────────────────
# Front/Back walls span full X; Left/Right walls fit between their inner faces
# to eliminate wall-corner overlaps (>2 mm) while preserving the enclosed room.
_WALL_INNER_Y0 = WALL_T          # 200 — inner face of front wall
_WALL_INNER_Y1 = ROOM_Y - WALL_T  # 20800 — inner face of back wall
_WALL_CY = (_WALL_INNER_Y0 + _WALL_INNER_Y1) / 2  # 10500
_WALL_LEN_Y = _WALL_INNER_Y1 - _WALL_INNER_Y0    # 20600
for wall_name, cx, cy, xd, yd in [
    ("Right Wall", ROOM_X - WALL_T/2, _WALL_CY, WALL_T, _WALL_LEN_Y),
    ("Left Wall",  WALL_T/2,          _WALL_CY, WALL_T, _WALL_LEN_Y),
    ("Front Wall", ROOM_X/2, WALL_T/2,         ROOM_X, WALL_T),
    ("Back Wall",  ROOM_X/2, ROOM_Y - WALL_T/2, ROOM_X, WALL_T),
]:
    vertical_box("IfcWall", wall_name, "Wall",
                 cx, cy, FF_Z, xd, yd, CEILING_Z, "STANDARD")

# ────────────────────────── COLUMNS (Z=0 to ceiling) ──────────────────────────
for i, (cx, cy) in enumerate(COLUMNS):
    c = vertical_box("IfcColumn", f"Column-{i+1:02d}", "StructuralColumn",
                     cx, cy, FF_Z, COL_W, COL_D, CEILING_Z, "COLUMN")
    add_pset(c, "Pset_DCM_Column", [
        ("GridX", float(cx)),
        ("GridY", float(cy)),
    ])

# ────────────────────────── RACKS (128) ──────────────────────────
rack_labels = "ABCDEFGH"
for pair_idx, (yl, yu) in enumerate(PAIRS):
    for row_in_pair, yc in enumerate([yl, yu]):
        row_label = rack_labels[pair_idx * 2 + row_in_pair]
        if row_in_pair == 0:
            ref_dir = (1., 0., 0.); facing = "NORTH"
        else:
            ref_dir = (-1., 0., 0.); facing = "SOUTH"
        for ri in range(N_RACKS):
            xc = RACK_X0 + ri * RACK_DX
            r = vertical_box("IfcFurniture", f"Rack-{row_label}{ri+1:02d}", "Rack",
                             xc, yc, FF_Z, RACK_W, RACK_D, RACK_H,
                             "USERDEFINED", ref=ref_dir)
            add_pset(r, "Pset_DCM_Rack", [
                ("RackID", f"Rack-{row_label}{ri+1:02d}"),
                ("Row", row_label),
                ("PositionX", float(xc)),
                ("PositionY", float(yc)),
                ("Facing", facing),
            ])

# ────────────────────────── CRAHs ──────────────────────────
for i, (cx, cy) in enumerate(CRAHS):
    c = vertical_box("IfcUnitaryEquipment", f"CRAH-{i+1:02d}", "CRAH",
                     cx, cy, FF_Z, CRAH_W, CRAH_D, CRAH_H,
                     "AIRCONDITIONINGUNIT")
    add_pset(c, "Pset_DCM_CRAH", [
        ("CRAHID", f"CRAH-{i+1:02d}"),
        ("PositionX", float(cx)),
        ("PositionY", float(cy)),
    ])

# ────────────────────────── PDUs ──────────────────────────
for i, (cx, cy) in enumerate(PDUS):
    p = vertical_box("IfcElectricDistributionBoard", f"PDU-{i+1:02d}", "PDU",
                     cx, cy, FF_Z, PDU_W, PDU_D, PDU_H,
                     "DISTRIBUTIONBOARD")
    add_pset(p, "Pset_DCM_PDU", [
        ("PDUID", f"PDU-{i+1:02d}"),
        ("PositionX", float(cx)),
        ("PositionY", float(cy)),
        ("DedicatedSpaceAbove", 1800.0),
    ])

# ────────────────────────── SPRINKLERS ──────────────────────────
sprink_x = [2000, 5600, 9200, 12800, 16400, 20000, 23600]
sprink_y = [2000, 5600, 9200, 12800, 16400, 20000]
spr_count = 0
for sx in sprink_x:
    for sy in sprink_y:
        spr_count += 1
        s = vertical_box("IfcFireSuppressionTerminal",
                         f"Sprinkler-C{spr_count:02d}", "Sprinkler",
                         sx, sy, SPRINK_DEFLECTOR_Z - 50, 80, 80, 50,
                         "SPRINKLER")
        add_pset(s, "Pset_DCM_Sprinkler", [
            ("DeflectorElevation", float(SPRINK_DEFLECTOR_Z)),
            ("ClearanceBelow", float(SPRINK_CLEAR_BELOW)),
            ("BelowContainment", False),
        ])

# below-containment sprinklers — BELOW the containment roof
CONT_ROOF_Z = RACK_H        # 2000 — containment roof bottom
CONT_ROOF_THK = 50
BELOW_CONT_SPRINK_Z = CONT_ROOF_Z - 100   # deflector at 1900
cont_sprink_x = [10000, 13000, 16000]
for hay in HOT_AISLE_YS:
    for sx in cont_sprink_x:
        spr_count += 1
        s = vertical_box("IfcFireSuppressionTerminal",
                         f"Sprinkler-H{spr_count:02d}", "Sprinkler",
                         sx, hay, BELOW_CONT_SPRINK_Z - 50, 80, 80, 50,
                         "SPRINKLER")
        add_pset(s, "Pset_DCM_Sprinkler", [
            ("DeflectorElevation", float(BELOW_CONT_SPRINK_Z)),
            ("ClearanceBelow", float(SPRINK_CLEAR_BELOW)),
            ("BelowContainment", True),
        ])

# ────────────────────────── CONTAINMENT ──────────────────────────
for i, hay in enumerate(HOT_AISLE_YS):
    c = vertical_box("IfcCovering", f"Containment-Roof-{i+1}", "ContainmentRoof",
                     (RACK_X_LEFT + RACK_X_RIGHT) / 2, hay,
                     CONT_ROOF_Z,
                     RACK_X_RIGHT - RACK_X_LEFT, 1000, CONT_ROOF_THK,
                     "CEILING")
    add_pset(c, "Pset_DCM_Containment", [
        ("Type", "HotAisleContainment"),
        ("RoofElevation", float(CONT_ROOF_Z)),
    ])

# ────────────────────────── SERVICE ROUTES ──────────────────────────
# Junction points where perpendicular segments of the same service meet
JUNCTIONS = [
    (21000, ENTRY_Y),   # Entry-1 ∩ Entry-2
    (21000, DETOUR_Y),  # Entry-2 ∩ Entry-3
    (HEADER_X, DETOUR_Y),  # Entry-3 ∩ Header
    (HEADER_X, HOT_AISLE_YS[0]),  # Header ∩ Branch1
    (HEADER_X, HOT_AISLE_YS[1]),  # Header ∩ Branch2
    (HEADER_X, HOT_AISLE_YS[2]),  # Header ∩ Branch3
    (HEADER_X, HOT_AISLE_YS[3]),  # Header ∩ Branch4
]
# Additional junctions for CHW CRAH drops
CHW_EXTRA_JUNCTIONS = JUNCTIONS + [
    (RACK_X_LEFT, HOT_AISLE_YS[0]),   # Branch1 ∩ Drop1Y
    (RACK_X_LEFT, 3500),              # Drop1Y ∩ Drop1X
    (RACK_X_LEFT, HOT_AISLE_YS[3]),   # Branch4 ∩ Drop2Y
    (RACK_X_LEFT, 17500),             # Drop2Y ∩ Drop2X
]

raw_segments = [
    ("Entry-1",      ENTRY_X,    ENTRY_Y,       21000,       ENTRY_Y),
    ("Entry-2",      21000,      ENTRY_Y,       21000,       DETOUR_Y),
    ("Entry-3",      21000,      DETOUR_Y,      HEADER_X,    DETOUR_Y),
    ("Header",       HEADER_X,   HOT_AISLE_YS[0], HEADER_X,  HOT_AISLE_YS[3]),
    ("Branch-Pair1", HEADER_X,   HOT_AISLE_YS[0], RACK_X_LEFT, HOT_AISLE_YS[0]),
    ("Branch-Pair2", HEADER_X,   HOT_AISLE_YS[1], RACK_X_LEFT, HOT_AISLE_YS[1]),
    ("Branch-Pair3", HEADER_X,   HOT_AISLE_YS[2], RACK_X_LEFT, HOT_AISLE_YS[2]),
    ("Branch-Pair4", HEADER_X,   HOT_AISLE_YS[3], RACK_X_LEFT, HOT_AISLE_YS[3]),
]

chw_raw = raw_segments + [
    ("CRAH-Drop1Y", RACK_X_LEFT, HOT_AISLE_YS[0], RACK_X_LEFT, 3500),
    ("CRAH-Drop1X", RACK_X_LEFT, 3500,            1500,        3500),
    ("CRAH-Drop2Y", RACK_X_LEFT, HOT_AISLE_YS[3], RACK_X_LEFT, 17500),
    ("CRAH-Drop2X", RACK_X_LEFT, 17500,           1500,        17500),
]

# Tray — half width = 300
tray_segs = adjust_endpoints(raw_segments, JUNCTIONS, TRAY_W / 2)
for sfx, x1, y1, x2, y2 in tray_segs:
    horiz_rect_segment("IfcCableCarrierSegment", f"Tray-{sfx}", "CableTray",
                       x1, y1, TRAY_Z, x2, y2, TRAY_W, TRAY_H, "CABLETRAYSEGMENT")

# Busway — half width = 100
busway_segs = adjust_endpoints(raw_segments, JUNCTIONS, BUSWAY_W / 2)
for sfx, x1, y1, x2, y2 in busway_segs:
    horiz_rect_segment("IfcCableSegment", f"Busway-{sfx}", "Busway",
                       x1, y1, BUSWAY_Z, x2, y2, BUSWAY_W, BUSWAY_H, "BUSBARSEGMENT")

# CHW pipe — half OD ≈ 49.55
pipe_half = PIPE_TOTAL_OD / 2
pipe_segs = adjust_endpoints(chw_raw, CHW_EXTRA_JUNCTIONS, pipe_half)
for sfx, x1, y1, x2, y2 in pipe_segs:
    horiz_pipe_segment(f"CHW-{sfx}", "ChilledWater",
                       x1, y1, PIPE_Z, x2, y2, PIPE_TOTAL_OD, "RIGIDSEGMENT")

# ── junction boxes to fill gaps at segment corners (ensures face contact) ──
def junction_box_rect(cls, name, obj_type, jx, jy, z_center, width, height, ptype=None):
    prof = rect_profile(width, width)
    sol = extrude(prof, height)
    rep = body_rep(sol)
    pl = placement(jx, jy, z_center - height / 2)
    e = make_elem(cls, name, obj_type, pl, rep, ptype)
    add_pset(e, "Pset_DCM_RouteSegment", [
        ("ServiceType", obj_type),
        ("Elevation", float(z_center)),
        ("Length", float(height)),
        ("UnderFloor", z_center < 0),
        ("Direction", "Junction"),
    ])
    return register(e)

def junction_box_pipe(name, obj_type, jx, jy, z_center, outer_dia, ptype=None):
    prof = circle_profile(outer_dia)
    sol = extrude(prof, outer_dia)
    rep = body_rep(sol)
    pl = placement(jx, jy, z_center - outer_dia / 2)
    e = make_elem("IfcPipeSegment", name, obj_type, pl, rep, ptype)
    add_pset(e, "Pset_DCM_RouteSegment", [
        ("ServiceType", obj_type),
        ("Elevation", float(z_center)),
        ("Length", float(outer_dia)),
        ("UnderFloor", z_center < 0),
        ("OuterDiameter", float(outer_dia)),
        ("Direction", "Junction"),
    ])
    return register(e)

# Only create junction boxes at junctions where BOTH meeting segments have endpoints
# (corner junctions). At "through" junctions (header passes through), the stub already
# touches the through segment's face — no junction box needed.
def both_endpoint_junctions(segments, junctions):
    result = []
    for jx, jy in junctions:
        count = 0
        for _, x1, y1, x2, y2 in segments:
            if (abs(x1-jx)<0.5 and abs(y1-jy)<0.5) or (abs(x2-jx)<0.5 and abs(y2-jy)<0.5):
                count += 1
        if count >= 2:
            result.append((jx, jy))
    return result

tray_junc = both_endpoint_junctions(raw_segments, JUNCTIONS)
busway_junc = both_endpoint_junctions(raw_segments, JUNCTIONS)
pipe_junc = both_endpoint_junctions(chw_raw, CHW_EXTRA_JUNCTIONS)

for i, (jx, jy) in enumerate(tray_junc):
    junction_box_rect("IfcCableCarrierSegment", f"Tray-Junction-{i+1}", "CableTray",
                      jx, jy, TRAY_Z, TRAY_W, TRAY_H, "CABLETRAYSEGMENT")
for i, (jx, jy) in enumerate(busway_junc):
    junction_box_rect("IfcCableSegment", f"Busway-Junction-{i+1}", "Busway",
                      jx, jy, BUSWAY_Z, BUSWAY_W, BUSWAY_H, "BUSBARSEGMENT")
for i, (jx, jy) in enumerate(pipe_junc):
    junction_box_pipe(f"CHW-Junction-{i+1}", "ChilledWater",
                      jx, jy, PIPE_Z, PIPE_TOTAL_OD, "RIGIDSEGMENT")

# ────────────────────────── SPATIAL CONTAINMENT ──────────────────────────
batch_size = 200
for i in range(0, len(_all_elements), batch_size):
    batch = _all_elements[i:i+batch_size]
    f.create_entity("IfcRelContainedInSpatialStructure", GlobalId=_guid(),
                    OwnerHistory=owner_hist, RelatedElements=batch,
                    RelatingStructure=space)

# ────────────────────────── WRITE ──────────────────────────
f.write(OUT_PATH)

# ────────────────────────── RECONCILIATION LOG ──────────────────────────
recon_path = os.path.join(os.path.dirname(OUT_PATH), "reconciliation.json")
recon = {
    "room_dimensions": {"X": ROOM_X, "Y": ROOM_Y, "ceiling_z": CEILING_Z, "unit": "mm"},
    "rack_count": 128,
    "service_elevations": {
        "cable_tray_z": TRAY_Z, "chw_pipe_z": PIPE_Z, "busway_z": BUSWAY_Z,
    },
    "clearances": {
        "headroom": TRAY_Z - TRAY_H/2,
        "tray_busway_z_separation": BUSWAY_Z - BUSWAY_H/2 - (TRAY_Z + TRAY_H/2),
        "sprinkler_clear_zone_bottom": SPRINK_DEFLECTOR_Z - SPRINK_CLEAR_BELOW,
        "busway_top_to_clear_zone": SPRINK_DEFLECTOR_Z - SPRINK_CLEAR_BELOW - (BUSWAY_Z + BUSWAY_H/2),
    },
    "code_compliance": {
        "headroom_min_2600": (TRAY_Z - TRAY_H/2) >= HEADROOM_MIN,
        "sprinkler_clear_460": (SPRINK_DEFLECTOR_Z - SPRINK_CLEAR_BELOW) > (BUSWAY_Z + BUSWAY_H/2),
        "tray_busway_sep_300": (BUSWAY_Z - BUSWAY_H/2 - TRAY_Z - TRAY_H/2) >= 300,
        "pipe_insulation": PIPE_INS,
    },
    "notes_from_drawings": [
        {"sheet": "A-101", "note": "Room 27×21 m, 128 cabinets, 8 rows"},
        {"sheet": "A-301", "note": "Access floor plenum 600 mm, ceiling 4200 mm"},
        {"sheet": "A-601", "note": "Cabinet 600×1070×2000 mm, 16 per row"},
        {"sheet": "A-602", "note": "Hot-aisle containment, 1000 mm aisles"},
        {"sheet": "M-101", "note": "CHW enters right wall, serves all CRAHs"},
        {"sheet": "E-101", "note": "Busway enters right wall, serves all rows"},
        {"sheet": "F-101", "note": "Sprinkler grid, deflector 3800 mm"},
    ],
}
try:
    with open(recon_path, "w") as fh:
        json.dump(recon, fh, indent=2)
except Exception:
    pass

print(f"IFC written: {OUT_PATH}  ({len(_all_elements)} elements)")
