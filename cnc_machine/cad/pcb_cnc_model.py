"""
Open-Frame Fixed-Gantry Precision PCB Milling CNC Machine
=========================================================
Parametric Build123d (OpenCASCADE) 3D CAD assembly for dedicated PCB milling & drilling.
Key hardware:
- 4x 45x45 mm (10 mm slot / K10, 500 mm uncut) + 2x 30x30 mm (8 mm slot / K8, 1750 mm stock) extrusions
- 6x 300 mm MGN12 linear rails + 6x MGN12H long carriages (2x Y, 2x X, 2x Z)
- 3x T8 steel leadscrews + 3x spring-loaded anti-backlash nuts + 4x KFL08 pillow-block bearings
- 2x NEMA 17 17HS3401 (42x42x34 mm, Ø5 mm shaft) on X/Y + 1x 17HS4401 5.18:1 geared (Ø8 mm shaft) on Z
- 200W 12-48V (12,000 RPM) Ø52 mm ER11 CNC spindle + 52 mm cast aluminum clamp

Coordinate frame: X = left/right, Y = front(-)/rear(+), Z = up. All units in mm.
"""

import os
import OCP.BRepBuilderAPI
from build123d import *

# ==============================================================================
# 0. CORE DIMENSIONS & PARAMETERS (mm)
# ==============================================================================

PROFILE_45 = 45.0               # 4x 45x45 mm, 500 mm length (uncut)
SLOT_45 = 10.0                  # 45x45 profile: 10 mm slot (K10)
PROFILE_30 = 30.0               # 2x 30x30 mm, cut from 1750 mm stock
SLOT_30 = 8.0                   # 30x30 profile: 8 mm slot (K8)

LEN_45_FULL = 500.0             # 2x base side beams, 2x stacked (90x45 mm) fixed X-gantry
LEN_30_CROSSBAR = 410.0         # Front & rear base crossbars (between 45x45 side beams)
LEN_30_Y_BEAM = 440.0           # Inner longitudinal Y-rail beams (between front/rear crossbars)
LEN_30_COLUMN = 200.0           # Vertical gantry columns (4 pcs)
LEN_30_TOP_LOCK = 52.5          # Upper rear column-to-gantry lock blocks (2 pcs)

BASE_SIDE_45_X = 227.5          # Center X of 45x45 side beams (x: ±205 .. ±250 -> 500 mm width)
Y_INNER_BEAM_X = 95.0           # Center X of Y-axis MGN12 rails (-95 and +95 -> 190 mm pitch)
GANTRY_CENTER_Y = 20.0          # Fixed gantry center Y (y: -2.5 .. +42.5)
GANTRY_BOTTOM_Z = 245.0         # Bottom face of gantry (top of columns)
GANTRY_LOW_Z = 267.5            # Lower gantry profile center = lower X rail center
GANTRY_HIGH_Z = 312.5           # Upper gantry profile center = upper X rail center
COL_FRONT_Y = 20.0              # Front columns directly beneath gantry
COL_REAR_Y = 80.0               # Rear support columns

MGN12_RAIL_LEN = 300.0          # 6x 300 mm MGN12 rails (no cutting required)
T8_SCREW_LEN = 300.0            # X and Y: 300 mm T8 leadscrews (uncut)
Z_T8_LEN = 190.0                # Z: cut to 190 mm from 300 mm T8 stock

# Clearance hole diameters (mm)
D_M3 = 3.4                      # Stepper motor & MGN12H carriage screws
D_M5 = 5.5                      # KFL08 flange & 30x30 K8 slot screws
D_M6 = 6.5                      # 45x45 K10 slot & 52 mm clamp screws
D_SHAFT = 9.0                   # T8 leadscrew pass-through bore
D_MOTOR_BOSS = 22.6             # NEMA 17 pilot boss recess
NEMA_PITCH = 15.5               # NEMA 17 31x31 mm bolt pattern -> ±15.5
KFL08_PITCH = 18.5              # KFL08 37 mm flange bolt spacing -> ±18.5
MGN12H_PITCH = 10.0             # MGN12H 20x20 mm carriage pattern -> ±10.0

# Visual colors
COLOR_ALUMINUM = Color(0.77, 0.80, 0.83)
COLOR_STEEL_RAIL = Color(0.55, 0.59, 0.64)
COLOR_MGN_BLOCK = Color(0.18, 0.48, 0.24)
COLOR_DARK_METAL = Color(0.28, 0.30, 0.34)
COLOR_PRINTED = Color(0.15, 0.42, 0.73)
COLOR_STEPPER = Color(0.16, 0.17, 0.20)
COLOR_SPINDLE = Color(0.70, 0.73, 0.77)
COLOR_BRASS_CLAMP = Color(0.84, 0.68, 0.16)
COLOR_MDF = Color(0.74, 0.58, 0.38)
COLOR_FR4_COPPER = Color(0.80, 0.46, 0.22)
COLOR_MAINBOARD = Color(0.06, 0.46, 0.22)

all_parts = []
printable_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "printable_parts")
os.makedirs(printable_dir, exist_ok=True)


def add_part(solid_obj, part_name, color):
    """Assigns label and color to a single solid and appends it to the assembly."""
    solids = solid_obj.solids()
    assert len(solids) == 1, f"ERROR: {part_name} produced {len(solids)} solids!"
    part = solids[0]
    part.label = part_name
    part.color = color
    all_parts.append(part)
    return part


def save_printable_stl(part, filename):
    """Exports a 3D-printable STL from an independent B-Rep copy."""
    copy_solid = Solid(OCP.BRepBuilderAPI.BRepBuilderAPI_Copy(part.wrapped, True, False).Shape())
    export_stl(copy_solid, os.path.join(printable_dir, filename))


def drill_hole(x, y, z, diameter, length, axis):
    """Subtracts a cylindrical hole along the given axis inside an active BuildPart."""
    rot = {"x": (0, 90, 0), "y": (90, 0, 0), "z": (0, 0, 0)}[axis]
    with Locations((x, y, z)):
        Cylinder(radius=diameter / 2.0, height=length, rotation=rot, mode=Mode.SUBTRACT)


def make_extrusion(size, length, slot_width):
    """Creates a slotted aluminum T-slot extrusion (45x45 K10 or 30x30 K8)."""
    slot_depth = 6.0 if size >= 45.0 else 4.5
    bore_r = 4.2 if size >= 45.0 else 3.4
    with BuildPart() as bp:
        with BuildSketch():
            Rectangle(size, size)
            for ang in [0, 90, 180, 270]:
                with Locations(Rot(0, 0, ang) * Pos(size / 2.0 - slot_depth / 2.0, 0)):
                    Rectangle(slot_depth, slot_width, mode=Mode.SUBTRACT)
            Circle(bore_r, mode=Mode.SUBTRACT)
        extrude(amount=length)
    return bp.part.move(Location((0, 0, -length / 2.0)))


def make_corner_bracket():
    """Standard 30x30 K8 L-corner gusset bracket (28x28 mm, 18 mm wide)."""
    with BuildPart() as bp:
        with BuildSketch(Plane.YZ):
            Polygon([(0, 0), (28, 0), (28, 5), (5, 28), (0, 28)], align=None)
        extrude(amount=9.0, both=True)
    return bp.part


def make_kfl08_bearing():
    """KFL08 8 mm flanged pillow-block bearing (48 x 27 x 13 mm, bore along Z)."""
    with BuildPart() as bp:
        with BuildSketch(Plane.XY):
            SlotOverall(48.0, 16.0)
            Circle(13.5)
            make_hull()
        extrude(amount=13.0)
        with Locations((0, 0, 6.5)):
            Cylinder(radius=4.2, height=16.0, mode=Mode.SUBTRACT)
    return bp.part.move(Location((0, 0, -6.5)))


def make_nema17_34mm():
    """Direct-drive NEMA 17 17HS3401 (42x42x34 mm, Ø5 mm shaft). Front face at z=0."""
    with BuildPart() as bp:
        with Locations((0, 0, -17.0)):
            Box(42.0, 42.0, 34.0)
        with Locations((0, 0, 1.0)):
            Cylinder(radius=11.0, height=2.0)
        with Locations((0, 0, 12.0)):
            Cylinder(radius=2.5, height=24.0)
    return bp.part


def make_geared_nema17():
    """Z-axis 5.18:1 planetary geared NEMA 17 17HS4401 (Ø36 mm gearbox, Ø8 mm shaft). Front face at z=0."""
    with BuildPart() as bp:
        with Locations((0, 0, -14.0)):
            Cylinder(radius=18.0, height=28.0)
        with Locations((0, 0, -48.0)):
            Box(42.0, 42.0, 40.0)
        with Locations((0, 0, 1.0)):
            Cylinder(radius=11.0, height=2.0)
        with Locations((0, 0, 15.0)):
            Cylinder(radius=4.0, height=30.0)
    return bp.part


# ==============================================================================
# SECTION 1: OPEN-GRID BASE FRAME & DOUBLE-STACKED (90x45 mm) FIXED GANTRY
# ==============================================================================

p45_long = Rot(90, 0, 0) * make_extrusion(PROFILE_45, LEN_45_FULL, SLOT_45)
add_part(Pos(-BASE_SIDE_45_X, 0.0, 22.5) * p45_long, "Base_45x45_Left_500mm", COLOR_ALUMINUM)
add_part(Pos(+BASE_SIDE_45_X, 0.0, 22.5) * p45_long, "Base_45x45_Right_500mm", COLOR_ALUMINUM)

p30_cross = Rot(0, 90, 0) * make_extrusion(PROFILE_30, LEN_30_CROSSBAR, SLOT_30)
add_part(Pos(0.0, -235.0, 15.0) * p30_cross, "Base_30x30_Front_410mm", COLOR_ALUMINUM)
add_part(Pos(0.0, +235.0, 15.0) * p30_cross, "Base_30x30_Rear_410mm", COLOR_ALUMINUM)

p30_y_beam = Rot(90, 0, 0) * make_extrusion(PROFILE_30, LEN_30_Y_BEAM, SLOT_30)
add_part(Pos(-Y_INNER_BEAM_X, 0.0, 15.0) * p30_y_beam, "Base_Inner_Y_Beam_Left_440mm", COLOR_ALUMINUM)
add_part(Pos(+Y_INNER_BEAM_X, 0.0, 15.0) * p30_y_beam, "Base_Inner_Y_Beam_Right_440mm", COLOR_ALUMINUM)

p30_col = make_extrusion(PROFILE_30, LEN_30_COLUMN, SLOT_30)
p30_lock = Rot(90, 0, 0) * make_extrusion(PROFILE_30, LEN_30_TOP_LOCK, SLOT_30)
bracket = make_corner_bracket()

for sx, side_name in [(-1, "Left"), (+1, "Right")]:
    dx = sx * BASE_SIDE_45_X
    add_part(Pos(dx, COL_FRONT_Y, 145.0) * p30_col, f"Gantry_Front_Column_200mm_{side_name}", COLOR_ALUMINUM)
    add_part(Pos(dx, COL_REAR_Y, 145.0) * p30_col, f"Gantry_Rear_Column_200mm_{side_name}", COLOR_ALUMINUM)
    add_part(Pos(dx, 68.75, 260.0) * p30_lock, f"Gantry_Top_Lock_52_5mm_{side_name}", COLOR_ALUMINUM)
    add_part(Pos(dx, COL_FRONT_Y - 15.0, 45.0) * mirror(bracket, Plane.XZ), f"Bracket_Column_Front_{side_name}", COLOR_DARK_METAL)
    add_part(Pos(dx, COL_REAR_Y + 15.0, 45.0) * bracket, f"Bracket_Column_Rear_{side_name}", COLOR_DARK_METAL)

p45_gantry = Rot(0, 90, 0) * make_extrusion(PROFILE_45, LEN_45_FULL, SLOT_45)
add_part(Pos(0.0, GANTRY_CENTER_Y, GANTRY_LOW_Z) * p45_gantry, "Fixed_Gantry_Lower_45x45_500mm", COLOR_ALUMINUM)
add_part(Pos(0.0, GANTRY_CENTER_Y, GANTRY_HIGH_Z) * p45_gantry, "Fixed_Gantry_Upper_45x45_500mm", COLOR_ALUMINUM)

# Rear gantry tie plates: lock both 45x45 bridge beams together using 4x M6 K10 T-nuts (no tapping)
for sx, side_name in [(-1, "Left"), (+1, "Right")]:
    bx = sx * 120.0
    with BuildPart() as rear_tie:
        with Locations((bx, 47.5, 290.0)):
            Box(50.0, 10.0, 86.0)
        for ddx in [-15.0, 15.0]:
            for hz in [GANTRY_LOW_Z, GANTRY_HIGH_Z]:
                drill_hole(bx + ddx, 47.5, hz, D_M6, 12.0, "y")
    add_part(rear_tie.part, f"Gantry_Rear_Tie_Plate_{side_name}", COLOR_PRINTED)
    if side_name == "Left":
        save_printable_stl(rear_tie.part, "09_Gantry_Rear_Tie_Plate_x2.stl")

# K10 (10 mm slot) M3 nut carrier bar for mounting X-axis MGN12 rails with standard M3 hex nuts (print 4 pcs)
with BuildPart() as k10_m3_carrier:
    with Locations((0.0, 0.0, 2.25)):
        Box(148.0, 15.6, 4.5)
    with Locations((0.0, 0.0, 5.75)):
        Box(148.0, 9.8, 2.5)
    for k in range(6):
        hx = -62.5 + 25.0 * k
        drill_hole(hx, 0.0, 3.5, D_M3, 10.0, "z")
        with Locations((hx, 0.0, 1.3)):
            Cylinder(radius=3.25, height=2.6, mode=Mode.SUBTRACT)
save_printable_stl(k10_m3_carrier.part.solids()[0], "10_K10_Slot_M3_Nut_Carrier_150mm_x4.stl")


# ==============================================================================
# SECTION 2: Y-AXIS (2x 300 mm MGN12H + 300 mm T8 ANTI-BACKLASH + 2x KFL08)
# ==============================================================================

for sx, side_name in [(-1, "Left"), (+1, "Right")]:
    cx = sx * Y_INNER_BEAM_X
    with BuildPart() as y_rail:
        with Locations((cx, 0.0, 34.0)):
            Box(12.0, MGN12_RAIL_LEN, 8.0)
    add_part(y_rail.part, f"Y_MGN12_Rail_300mm_{side_name}", COLOR_STEEL_RAIL)

    with BuildPart() as y_block:
        with Locations((cx, -20.0, 43.0)):
            Box(27.0, 46.0, 10.0)
    add_part(y_block.part, f"Y_MGN12H_Carriage_{side_name}", COLOR_MGN_BLOCK)

    with BuildPart() as y_riser:
        with Locations((cx, -20.0, 59.0)):
            Box(30.0, 110.0, 22.0)
        for ddx in [-MGN12H_PITCH, MGN12H_PITCH]:
            for ddy in [-MGN12H_PITCH, MGN12H_PITCH]:
                drill_hole(cx + ddx, -20.0 + ddy, 59.0, D_M3, 24.0, "z")
        for ddy in [-45.0, 45.0]:
            drill_hole(cx, -20.0 + ddy, 59.0, D_M3, 24.0, "z")
    add_part(y_riser.part, f"Y_Bed_Riser_{side_name}", COLOR_PRINTED)
    if side_name == "Left":
        save_printable_stl(y_riser.part, "07_Y_Bed_Riser_x2.stl")

Y_SCREW_Z = 55.0
kfl_y = Rot(90, 0, 0) * make_kfl08_bearing()

with BuildPart() as y_front_bridge:
    with Locations((0.0, -133.0, 15.0)):
        Box(160.0, 18.0, 30.0)
    with Locations((0.0, -137.5, 47.5)):
        Box(56.0, 9.0, 35.0)
    drill_hole(0.0, -137.5, Y_SCREW_Z, D_SHAFT, 12.0, "y")
    for ddx in [-KFL08_PITCH, KFL08_PITCH]:
        drill_hole(ddx, -137.5, Y_SCREW_Z, D_M5, 12.0, "y")
    for sx in [-1, 1]:
        drill_hole(sx * 75.0, -133.0, 15.0, D_M5, 10.2, "x")
        with Locations((sx * 60.0, -133.0, 20.05)):
            Box(20.0, 10.0, 20.1, mode=Mode.SUBTRACT)
add_part(y_front_bridge.part, "Y_Front_KFL08_Bridge", COLOR_PRINTED)
save_printable_stl(y_front_bridge.part, "06_Y_Front_KFL08_Bridge.stl")
add_part(Pos(0.0, -126.5, Y_SCREW_Z) * kfl_y, "Y_KFL08_Bearing_Front", COLOR_DARK_METAL)

with BuildPart() as y_rear_bracket:
    with Locations((0.0, 175.0, 25.0)):
        Box(70.0, 90.0, 10.0)
    with Locations((0.0, 189.0, 32.0)):
        Box(70.0, 118.0, 4.0)
    with Locations((0.0, 149.0, 51.0)):
        Box(56.0, 8.0, 34.0)
    with Locations((0.0, 208.0, 55.0)):
        Box(56.0, 8.0, 42.0)
    drill_hole(0.0, 149.0, Y_SCREW_Z, D_SHAFT, 12.0, "y")
    for ddx in [-KFL08_PITCH, KFL08_PITCH]:
        drill_hole(ddx, 149.0, Y_SCREW_Z, D_M5, 12.0, "y")
    drill_hole(0.0, 210.75, Y_SCREW_Z, D_MOTOR_BOSS, 2.5, "y")
    drill_hole(0.0, 208.0, Y_SCREW_Z, D_SHAFT, 12.0, "y")
    for ddx in [-NEMA_PITCH, NEMA_PITCH]:
        for ddz in [-NEMA_PITCH, NEMA_PITCH]:
            drill_hole(ddx, 208.0, Y_SCREW_Z + ddz, D_M3, 12.0, "y")
    for ddx in [-20.0, 20.0]:
        drill_hole(ddx, 235.0, 32.0, D_M5, 6.0, "z")
add_part(y_rear_bracket.part, "Y_KFL08_Motor_Bracket", COLOR_PRINTED)
save_printable_stl(y_rear_bracket.part, "04_Y_KFL08_Motor_Bracket.stl")
add_part(Pos(0.0, 138.5, Y_SCREW_Z) * kfl_y, "Y_KFL08_Bearing_Rear", COLOR_DARK_METAL)

with BuildPart() as y_t8:
    with Locations((0.0, 22.0, Y_SCREW_Z)):
        Cylinder(radius=4.0, height=T8_SCREW_LEN, rotation=(90, 0, 0))
    with Locations((0.0, 131.0, Y_SCREW_Z)):
        Cylinder(radius=5.5, height=2.0, rotation=(90, 0, 0))
    with Locations((0.0, 166.0, Y_SCREW_Z)):
        Cylinder(radius=5.5, height=2.0, rotation=(90, 0, 0))
add_part(y_t8.part, "Y_T8_Leadscrew_300mm", COLOR_STEEL_RAIL)

with BuildPart() as y_coupler:
    with Locations((0.0, 179.5, Y_SCREW_Z)):
        Cylinder(radius=9.5, height=25.0, rotation=(90, 0, 0))
    with Locations((0.0, 179.5, Y_SCREW_Z)):
        Cylinder(radius=4.15, height=26.0, rotation=(90, 0, 0), mode=Mode.SUBTRACT)
add_part(y_coupler.part, "Y_Coupler_5x8mm", COLOR_ALUMINUM)
add_part(Pos(0.0, 212.0, Y_SCREW_Z) * Rot(90, 0, 0) * make_nema17_34mm(), "Y_Stepper_17HS3401", COLOR_STEPPER)

with BuildPart() as y_nut:
    with Locations((0.0, -20.0, 57.5)):
        Box(42.0, 34.0, 25.0)
    drill_hole(0.0, -20.0, Y_SCREW_Z, 8.3, 36.0, "y")
add_part(y_nut.part, "Y_AntiBacklash_T8_Nut_Block", COLOR_BRASS_CLAMP)

BED_CENTER_Y = -20.0
with BuildPart() as y_bed_plate:
    with Locations((0.0, BED_CENTER_Y, 75.0)):
        Box(230.0, 210.0, 10.0)
add_part(y_bed_plate.part, "Y_Bed_Base_Plate_230x210", COLOR_ALUMINUM)

with BuildPart() as mdf_spoilboard:
    with Locations((0.0, BED_CENTER_Y, 89.0)):
        Box(230.0, 210.0, 18.0)
add_part(mdf_spoilboard.part, "MDF_Spoilboard_230x210x18mm", COLOR_MDF)

with BuildPart() as fr4_pcb:
    with Locations((0.0, -75.0, 98.8)):
        Box(100.0, 100.0, 1.6)
add_part(fr4_pcb.part, "FR4_Copper_PCB_100x100mm", COLOR_FR4_COPPER)


# ==============================================================================
# SECTION 3: X-AXIS (2x 300 mm MGN12H ON 90x45 GANTRY + 300 mm T8 + 2x KFL08)
# ==============================================================================

for rail_z, pos_name in [(GANTRY_LOW_Z, "Lower"), (GANTRY_HIGH_Z, "Upper")]:
    with BuildPart() as x_rail:
        with Locations((0.0, -6.5, rail_z)):
            Box(MGN12_RAIL_LEN, 8.0, 12.0)
    add_part(x_rail.part, f"X_MGN12_Rail_300mm_{pos_name}", COLOR_STEEL_RAIL)

    with BuildPart() as x_block:
        with Locations((0.0, -15.5, rail_z)):
            Box(46.0, 10.0, 27.0)
    add_part(x_block.part, f"X_MGN12H_Carriage_{pos_name}", COLOR_MGN_BLOCK)

X_SCREW_Y = -27.5
X_SCREW_Z = 290.0
kfl_x = Rot(0, 90, 0) * make_kfl08_bearing()

with BuildPart() as x_left_bracket:
    with Locations((-172.5, -6.5, X_SCREW_Z)):
        Box(45.0, 8.0, 64.0)
    with Locations((-161.0, -23.5, X_SCREW_Z)):
        Box(22.0, 34.0, 52.0)
    drill_hole(-161.0, X_SCREW_Y, X_SCREW_Z, D_SHAFT, 26.0, "x")
    for ddz in [-KFL08_PITCH, KFL08_PITCH]:
        drill_hole(-161.0, X_SCREW_Y, X_SCREW_Z + ddz, D_M5, 26.0, "x")
    for hz in [GANTRY_LOW_Z, GANTRY_HIGH_Z]:
        drill_hole(-185.0, -6.5, hz, D_M6, 10.0, "y")
add_part(x_left_bracket.part, "X_Left_KFL08_Bracket", COLOR_PRINTED)
save_printable_stl(x_left_bracket.part, "05_X_Left_KFL08_Bracket.stl")
add_part(Pos(-143.5, X_SCREW_Y, X_SCREW_Z) * kfl_x, "X_KFL08_Bearing_Left", COLOR_DARK_METAL)

with BuildPart() as x_right_bracket:
    with Locations((177.5, -6.5, X_SCREW_Z)):
        Box(55.0, 8.0, 64.0)
    with Locations((154.0, -25.5, X_SCREW_Z)):
        Box(8.0, 30.0, 54.0)
    with Locations((201.0, -30.0, X_SCREW_Z)):
        Box(8.0, 39.0, 54.0)
    drill_hole(154.0, X_SCREW_Y, X_SCREW_Z, D_SHAFT, 12.0, "x")
    for ddz in [-KFL08_PITCH, KFL08_PITCH]:
        drill_hole(154.0, X_SCREW_Y, X_SCREW_Z + ddz, D_M5, 12.0, "x")
    drill_hole(203.75, X_SCREW_Y, X_SCREW_Z, D_MOTOR_BOSS, 2.5, "x")
    drill_hole(201.0, X_SCREW_Y, X_SCREW_Z, D_SHAFT, 12.0, "x")
    for ddy in [-NEMA_PITCH, NEMA_PITCH]:
        for ddz in [-NEMA_PITCH, NEMA_PITCH]:
            drill_hole(201.0, X_SCREW_Y + ddy, X_SCREW_Z + ddz, D_M3, 12.0, "x")
    for hz in [GANTRY_LOW_Z, GANTRY_HIGH_Z]:
        drill_hole(175.0, -6.5, hz, D_M6, 10.0, "y")
add_part(x_right_bracket.part, "X_KFL08_Motor_Bracket", COLOR_PRINTED)
save_printable_stl(x_right_bracket.part, "03_X_KFL08_Motor_Bracket.stl")
add_part(Pos(143.5, X_SCREW_Y, X_SCREW_Z) * kfl_x, "X_KFL08_Bearing_Right", COLOR_DARK_METAL)

with BuildPart() as x_t8:
    with Locations((13.0, X_SCREW_Y, X_SCREW_Z)):
        Cylinder(radius=4.0, height=T8_SCREW_LEN, rotation=(0, 90, 0))
    with Locations((136.0, X_SCREW_Y, X_SCREW_Z)):
        Cylinder(radius=5.5, height=2.0, rotation=(0, 90, 0))
    with Locations((161.0, X_SCREW_Y, X_SCREW_Z)):
        Cylinder(radius=5.5, height=2.0, rotation=(0, 90, 0))
add_part(x_t8.part, "X_T8_Leadscrew_300mm", COLOR_STEEL_RAIL)

with BuildPart() as x_coupler:
    with Locations((174.5, X_SCREW_Y, X_SCREW_Z)):
        Cylinder(radius=9.5, height=25.0, rotation=(0, 90, 0))
    with Locations((174.5, X_SCREW_Y, X_SCREW_Z)):
        Cylinder(radius=4.15, height=26.0, rotation=(0, 90, 0), mode=Mode.SUBTRACT)
add_part(x_coupler.part, "X_Coupler_5x8mm", COLOR_ALUMINUM)
add_part(Pos(205.0, X_SCREW_Y, X_SCREW_Z) * Rot(0, -90, 0) * make_nema17_34mm(), "X_Stepper_17HS3401", COLOR_STEPPER)

with BuildPart() as x_nut:
    with Locations((0.0, -28.0, X_SCREW_Z)):
        Box(36.0, 15.0, 16.0)
    drill_hole(0.0, X_SCREW_Y, X_SCREW_Z, 8.3, 40.0, "x")
add_part(x_nut.part, "X_AntiBacklash_T8_Nut_Block", COLOR_BRASS_CLAMP)


# ==============================================================================
# SECTION 4: Z-AXIS (2x 300 mm MGN12H + 190 mm T8 + 5.18:1 MOTOR + 200W SPINDLE)
# ==============================================================================

Z_SCREW_Y = -58.5
Z_BLOCK_Z = 215.0

with BuildPart() as xz_plate:
    for foot_z in [GANTRY_LOW_Z, GANTRY_HIGH_Z]:
        with Locations((0.0, -28.0, foot_z)):
            Box(96.0, 15.0, 27.0)
    with Locations((0.0, -40.5, 260.0)):
        Box(104.0, 10.0, 230.0)
    with Locations((0.0, -59.0, 370.0)):
        Box(52.0, 47.0, 10.0)
    drill_hole(0.0, Z_SCREW_Y, 373.75, D_MOTOR_BOSS, 2.5, "z")
    drill_hole(0.0, Z_SCREW_Y, 370.0, 8.6, 14.0, "z")
    for foot_z in [GANTRY_LOW_Z, GANTRY_HIGH_Z]:
        for ddx in [-MGN12H_PITCH, MGN12H_PITCH]:
            for ddz in [-MGN12H_PITCH, MGN12H_PITCH]:
                drill_hole(ddx, -33.0, foot_z + ddz, D_M3, 28.0, "y")
    for zx in [-38.0, 38.0]:
        for k in range(12):
            rz = 150.0 + 12.5 + 25.0 * k
            in_foot = (253.0 <= rz <= 282.0) or (298.0 <= rz <= 327.0)
            if 150.0 <= rz <= 360.0 and not in_foot:
                drill_hole(zx, -40.5, rz, D_M3, 11.0, "y")
add_part(xz_plate.part, "XZ_Carriage_Plate", COLOR_PRINTED)
save_printable_stl(xz_plate.part, "01_XZ_Carriage_Plate.stl")

for sx, side_name in [(-1, "Left"), (+1, "Right")]:
    zx = sx * 38.0
    with BuildPart() as z_rail:
        with Locations((zx, -49.5, 300.0)):
            Box(12.0, 8.0, MGN12_RAIL_LEN)
    add_part(z_rail.part, f"Z_MGN12_Rail_300mm_{side_name}", COLOR_STEEL_RAIL)

    with BuildPart() as z_block:
        with Locations((zx, -58.5, Z_BLOCK_Z)):
            Box(27.0, 10.0, 46.0)
    add_part(z_block.part, f"Z_MGN12H_Carriage_{side_name}", COLOR_MGN_BLOCK)

    with BuildPart() as z_spacer:
        with Locations((zx, -67.0, Z_BLOCK_Z)):
            Box(26.0, 7.0, 120.0)
        for ddx in [-MGN12H_PITCH, MGN12H_PITCH]:
            for ddz in [-MGN12H_PITCH, MGN12H_PITCH]:
                drill_hole(zx + ddx, -67.0, Z_BLOCK_Z + ddz, 3.6, 8.0, "y")
    add_part(z_spacer.part, f"Z_Carriage_Spacer_{side_name}", COLOR_PRINTED)
    if side_name == "Left":
        save_printable_stl(z_spacer.part, "08_Z_Carriage_Spacer_x2.stl")

add_part(Pos(0.0, Z_SCREW_Y, 375.0) * Rot(180, 0, 0) * make_geared_nema17(), "Z_Stepper_17HS4401_5_18_Geared", COLOR_STEPPER)

with BuildPart() as z_coupler:
    with Locations((0.0, Z_SCREW_Y, 347.0)):
        Cylinder(radius=9.5, height=24.0)
    with Locations((0.0, Z_SCREW_Y, 347.0)):
        Cylinder(radius=4.15, height=26.0, mode=Mode.SUBTRACT)
add_part(z_coupler.part, "Z_Coupler_8x8mm", COLOR_ALUMINUM)

with BuildPart() as z_t8:
    with Locations((0.0, Z_SCREW_Y, 249.0)):
        Cylinder(radius=4.0, height=Z_T8_LEN)
    with Locations((0.0, Z_SCREW_Y, 334.0)):
        Cylinder(radius=5.5, height=2.0)
    with Locations((0.0, Z_SCREW_Y, 209.0)):
        Cylinder(radius=5.5, height=2.0)
add_part(z_t8.part, "Z_T8_Leadscrew_190mm", COLOR_STEEL_RAIL)

with BuildPart() as z_nut:
    with Locations((0.0, -59.5, 223.0)):
        Box(36.0, 22.0, 26.0)
    drill_hole(0.0, Z_SCREW_Y, 223.0, 8.3, 28.0, "z")
add_part(z_nut.part, "Z_AntiBacklash_T8_Nut", COLOR_BRASS_CLAMP)

with BuildPart() as z_spindle_plate:
    with Locations((0.0, -76.5, 210.0)):
        Box(104.0, 12.0, 140.0)
    for kx in [-35.0, 35.0]:
        for kz in [155.0, 175.0]:
            drill_hole(kx, -76.5, kz, D_M6, 16.0, "y")
    for zx in [-38.0, 38.0]:
        for ddx in [-MGN12H_PITCH, MGN12H_PITCH]:
            for ddz in [-MGN12H_PITCH, MGN12H_PITCH]:
                drill_hole(zx + ddx, -76.5, Z_BLOCK_Z + ddz, D_M3, 16.0, "y")
add_part(z_spindle_plate.part, "Z_Spindle_Plate", COLOR_PRINTED)
save_printable_stl(z_spindle_plate.part, "02_Z_Spindle_Plate.stl")

SPINDLE_Y = -116.5
with BuildPart() as clamp_52:
    with Locations((0.0, -115.5, 165.0)):
        Box(88.0, 66.0, 40.0)
    with Locations((0.0, SPINDLE_Y, 165.0)):
        Cylinder(radius=26.2, height=44.0, mode=Mode.SUBTRACT)
    with Locations((0.0, -144.5, 165.0)):
        Box(4.0, 10.0, 44.0, mode=Mode.SUBTRACT)
add_part(clamp_52.part, "Aluminum_52mm_Spindle_Clamp", COLOR_BRASS_CLAMP)

with BuildPart() as spindle_200w:
    with Locations((0.0, SPINDLE_Y, 190.0)):
        Cylinder(radius=26.0, height=110.0)
    with Locations((0.0, SPINDLE_Y, 187.0)):
        Cylinder(radius=27.8, height=4.0)
    with Locations((0.0, SPINDLE_Y, 125.0)):
        Cylinder(radius=9.5, height=20.0)
    with Locations((0.0, SPINDLE_Y, 110.0)):
        Cone(bottom_radius=0.15, top_radius=1.58, height=10.0)
add_part(spindle_200w.part, "Spindle_200W_48V_52mm_ER11", COLOR_SPINDLE)


# ==============================================================================
# SECTION 5: REAR OPEN ELECTRONICS PANEL (STM32 MAINBOARD + 24V PSU + 48V PSU)
# ==============================================================================

with BuildPart() as rear_panel:
    with Locations((0.0, 253.0, 65.0)):
        Box(340.0, 6.0, 120.0)
    for ax in [-145.0, -65.0]:
        for az in [25.0, 105.0]:
            with Locations((ax, 260.0, az)):
                Cylinder(radius=4.0, height=8.0, rotation=(90, 0, 0))
add_part(rear_panel.part, "Rear_Electronics_Mounting_Panel", COLOR_MDF)

with BuildPart() as mainboard:
    with Locations((-105.0, 264.8, 65.0)):
        Box(100.0, 1.6, 100.0)
    for sz in [-25.0, 0.0, +25.0]:
        with Locations((-120.0, 271.6, 65.0 + sz)):
            Box(20.3, 12.0, 15.2)
add_part(mainboard.part, "STM32_Mainboard_100x100mm", COLOR_MAINBOARD)

with BuildPart() as psu_24v:
    with Locations((5.0, 273.0, 65.0)):
        Box(85.0, 34.0, 110.0)
add_part(psu_24v.part, "PSU_24V_5A_Controller", COLOR_ALUMINUM)

with BuildPart() as psu_48v:
    with Locations((115.0, 276.0, 65.0)):
        Box(95.0, 40.0, 110.0)
add_part(psu_48v.part, "PSU_48V_7_3A_Spindle", COLOR_ALUMINUM)

# Assemble all 67 solids into a single OpenCASCADE Compound
result = Compound(children=all_parts)
