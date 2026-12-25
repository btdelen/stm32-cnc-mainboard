"""
OpenCASCADE B-Rep 2D Engineering Technical Drawing Generator (PDF + PNG + DXF)
==============================================================================
Reads the live 3D B-Rep assembly from pcb_cnc_model.py (45x45 K10 + 30x30 K8) and generates:
1. Sheet 1: General Assembly (Front, Right Side, Top, and Isometric HLR Views + Dimensions + 1:1 DXF)
2. Sheet 2: Aluminum Extrusion Frame Assembly & Visual Cut List Diagram
3. Sheet 3: Custom Plates & 3D-Printable Brackets Fabrication Drawings (+ 1:1 DXF)
4. PCB_CNC_Technical_Drawings.pdf (3-page A3 vector engineering drawing package)
"""

import os
import runpy
import numpy as np
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle as MplRect
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import OCP.BRepMesh
import OCP.TopExp
import OCP.TopAbs
import OCP.BRep
import OCP.TopoDS
import OCP.TopLoc
from build123d import Compound, Vector, ExportDXF, Unit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DRAWING_DIR = os.path.join(BASE_DIR, "technical_drawings")
os.makedirs(DRAWING_DIR, exist_ok=True)

print("1/5: Loading 3D B-Rep assembly...")
ns = runpy.run_path(os.path.join(BASE_DIR, "pcb_cnc_model.py"))
all_parts = ns["all_parts"]
full_assembly = ns["result"]
part_map = {p.label: p for p in all_parts}


def draw_hlr_view(ax, shape, cam_dir, up_dir, title, draw_hidden=False):
    """Projects true OpenCASCADE HLR visible & hidden edges referenced to origin (0,0,0)."""
    cam = Vector(*cam_dir) * 4000.0
    visible, hidden = shape.project_to_viewport(
        viewport_origin=(cam.X, cam.Y, cam.Z),
        viewport_up=up_dir,
        look_at=(0.0, 0.0, 0.0),
    )
    seg_vis = []
    for e in visible:
        gt = e.geom_type.name if hasattr(e, "geom_type") else ""
        n = 2 if gt == "LINE" else 18
        pts = [(e.position_at(float(t)).X, e.position_at(float(t)).Y) for t in np.linspace(0.0, 1.0, n)]
        for i in range(len(pts) - 1):
            seg_vis.append([pts[i], pts[i + 1]])

    if draw_hidden and len(hidden) > 0:
        seg_hid = []
        for e in hidden:
            gt = e.geom_type.name if hasattr(e, "geom_type") else ""
            n = 2 if gt == "LINE" else 12
            pts = [(e.position_at(float(t)).X, e.position_at(float(t)).Y) for t in np.linspace(0.0, 1.0, n)]
            for i in range(len(pts) - 1):
                seg_hid.append([pts[i], pts[i + 1]])
        ax.add_collection(LineCollection(seg_hid, colors="#94a3b8", linewidths=0.35, linestyles="dashed", zorder=1))

    ax.add_collection(LineCollection(seg_vis, colors="#0f172a", linewidths=0.75, zorder=2))
    if seg_vis:
        all_pts = np.array([pt for s in seg_vis for pt in s])
        xmin, ymin = all_pts.min(axis=0)
        xmax, ymax = all_pts.max(axis=0)
        dx = max((xmax - xmin) * 0.08, 10.0)
        dy = max((ymax - ymin) * 0.08, 10.0)
        ax.set_xlim(xmin - dx, xmax + dx)
        ax.set_ylim(ymin - dy, ymax + dy)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10, fontweight="bold", color="#0f172a", pad=8)
    ax.grid(True, linestyle=":", linewidth=0.35, color="#cbd5e1")
    ax.tick_params(labelsize=7, colors="#475569")
    for sp in ax.spines.values():
        sp.set_color("#64748b")
        sp.set_linewidth(0.7)
    return visible, hidden


def draw_dim(ax, p1, p2, offset, text, axis="x", color="#b91c1c", fontsize=8.0):
    """Draws an engineering dimension line with extension lines and arrows."""
    x1, y1 = p1
    x2, y2 = p2
    if axis == "x":
        yd = max(y1, y2) + offset if offset >= 0 else min(y1, y2) + offset
        ax.plot([x1, x1], [y1, yd], color=color, lw=0.55, alpha=0.75)
        ax.plot([x2, x2], [y2, yd], color=color, lw=0.55, alpha=0.75)
        ax.annotate("", xy=(x2, yd), xytext=(x1, yd),
                    arrowprops=dict(arrowstyle="<|-|>", color=color, lw=0.9, mutation_scale=8))
        yt = yd + (6.0 if offset >= 0 else -11.0)
        ax.text((x1 + x2) / 2.0, yt, text, color=color, fontsize=fontsize,
                fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.88))
    else:
        xd = max(x1, x2) + offset if offset >= 0 else min(x1, x2) + offset
        ax.plot([x1, xd], [y1, y1], color=color, lw=0.55, alpha=0.75)
        ax.plot([x2, xd], [y2, y2], color=color, lw=0.55, alpha=0.75)
        ax.annotate("", xy=(xd, y2), xytext=(xd, y1),
                    arrowprops=dict(arrowstyle="<|-|>", color=color, lw=0.9, mutation_scale=8))
        xt = xd + (8.0 if offset >= 0 else -8.0)
        ax.text(xt, (y1 + y2) / 2.0, text, color=color, fontsize=fontsize,
                fontweight="bold", ha="center", va="center", rotation=90,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.88))


def draw_title_block(fig, sheet_no, sheet_title, scale_text):
    """Draws an A3 border frame and ISO engineering title block."""
    frame = fig.add_axes([0.015, 0.02, 0.97, 0.96], frameon=False)
    frame.set_xlim(0, 420)
    frame.set_ylim(0, 297)
    frame.set_xticks([])
    frame.set_yticks([])
    frame.add_patch(MplRect((2, 2), 416, 293, fill=False, ec="#0f172a", lw=1.6))
    frame.add_patch(MplRect((5, 5), 410, 287, fill=False, ec="#334155", lw=0.7))

    ax_x, ax_y, ax_w, ax_h = 235, 5, 180, 27
    frame.add_patch(MplRect((ax_x, ax_y), ax_w, ax_h, fc="#f8fafc", ec="#0f172a", lw=1.1))
    frame.plot([ax_x, ax_x + ax_w], [ax_y + 15, ax_y + 15], color="#0f172a", lw=0.8)
    frame.plot([ax_x + 115, ax_x + 115], [ax_y, ax_y + ax_h], color="#0f172a", lw=0.8)
    frame.plot([ax_x + 150, ax_x + 150], [ax_y, ax_y + 15], color="#0f172a", lw=0.8)

    frame.text(ax_x + 4, ax_y + 21, "PROJECT: FIXED-GANTRY PRECISION PCB MILLING CNC", fontsize=8.3, fontweight="bold", color="#0f172a", va="center")
    frame.text(ax_x + 4, ax_y + 8, sheet_title, fontsize=8.0, fontweight="bold", color="#1d4ed8", va="center")
    frame.text(ax_x + 118, ax_y + 21, "FRAME: 45x45 K10 & 30x30 K8", fontsize=7.2, color="#334155", va="center")
    frame.text(ax_x + 118, ax_y + 8, f"SCALE: {scale_text}  |  UNIT: mm", fontsize=7.2, fontweight="bold", color="#0f172a", va="center")
    frame.text(ax_x + 165, ax_y + 8, f"SHEET\n{sheet_no}/3", fontsize=8.0, fontweight="bold", color="#b91c1c", ha="center", va="center")


# ==============================================================================
# SHADED 4-VIEW 3D RENDER (pcb_cnc_machine_views.png)
# ==============================================================================
print("2/5: Rendering full-resolution shaded 4-view 3D preview...")
fig3d = plt.figure(figsize=(12, 9), dpi=160, facecolor="#f1f5f9")
views_3d = [
    ("Front View (X-Z)", 0, -90),
    ("Top View (X-Y)", 90, -90),
    ("Right Side View (Y-Z)", 0, 0),
    ("Isometric 3D Assembly (45x45 K10 + 30x30 K8)", 24, -48),
]
all_tris = []
all_colors = []
light = np.array([-0.45, -0.65, 0.61])
light /= np.linalg.norm(light)

for p in all_parts:
    OCP.BRepMesh.BRepMesh_IncrementalMesh(p.wrapped, 0.6)
    if p.color is not None:
        rgb_ocp = p.color.wrapped.GetRGB()
        c = (rgb_ocp.Red(), rgb_ocp.Green(), rgb_ocp.Blue())
    else:
        c = (0.75, 0.78, 0.82)
    base_rgb = np.array(c[:3])
    exp = OCP.TopExp.TopExp_Explorer(p.wrapped, OCP.TopAbs.TopAbs_FACE)
    while exp.More():
        face = OCP.TopoDS.TopoDS.Face_s(exp.Current())
        loc = OCP.TopLoc.TopLoc_Location()
        tri = OCP.BRep.BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            trsf = loc.Transformation()
            rev = (face.Orientation() == OCP.TopAbs.TopAbs_REVERSED)
            nodes = []
            for i in range(1, tri.NbNodes() + 1):
                pt = tri.Node(i).Transformed(trsf)
                nodes.append((pt.X(), pt.Y(), pt.Z()))
            for i in range(1, tri.NbTriangles() + 1):
                n1, n2, n3 = tri.Triangle(i).Get()
                if rev:
                    n2, n3 = n3, n2
                v0, v1, v2 = np.array(nodes[n1 - 1]), np.array(nodes[n2 - 1]), np.array(nodes[n3 - 1])
                nrm = np.cross(v1 - v0, v2 - v0)
                nl = np.linalg.norm(nrm)
                shade = 0.58 + 0.42 * abs(np.dot(nrm / nl, light)) if nl > 1e-9 else 0.75
                all_tris.append([v0, v1, v2])
                all_colors.append(np.clip(base_rgb * shade, 0, 1))
        exp.Next()

for idx, (title, elev, azim) in enumerate(views_3d, start=1):
    ax3 = fig3d.add_subplot(2, 2, idx, projection="3d", facecolor="#f1f5f9")
    poly = Poly3DCollection(all_tris, facecolors=all_colors, edgecolors="none", linewidths=0.0)
    ax3.add_collection3d(poly)
    ax3.set_xlim(-270, 270)
    ax3.set_ylim(-270, 300)
    ax3.set_zlim(0, 460)
    ax3.set_box_aspect((540, 570, 460))
    ax3.view_init(elev=elev, azim=azim)
    ax3.set_proj_type("ortho")
    ax3.set_axis_off()
    ax3.set_title(title, fontsize=11, fontweight="bold", color="#0f172a", pad=2)

plt.tight_layout()
fig3d.savefig(os.path.join(BASE_DIR, "pcb_cnc_machine_views.png"), dpi=160)
plt.close(fig3d)


# ==============================================================================
# SHEET 1: GENERAL ASSEMBLY (FRONT, RIGHT SIDE, TOP, ISOMETRIC + 1:1 DXF)
# ==============================================================================
print("3/5: Generating Sheet 1 (General Assembly + 1:1 DXF)...")

fig1 = plt.figure(figsize=(16.53, 11.69), dpi=200, facecolor="white")
draw_title_block(fig1, 1, "GENERAL ASSEMBLY VIEWS & PRINCIPAL DIMENSIONS", "1:5")

ax_front = fig1.add_axes([0.055, 0.53, 0.43, 0.39])
vis_front, _ = draw_hlr_view(ax_front, full_assembly, (0, -1, 0), (0, 0, 1), "FRONT VIEW (X - Z)")
draw_dim(ax_front, (-250, 0), (250, 0), -42, "500.0 (Main Frame & Gantry Width)", "x")
draw_dim(ax_front, (-205, 0), (205, 0), -22, "410.0 (Front/Rear 30x30 Crossbar)", "x", color="#1d4ed8")
draw_dim(ax_front, (-95, 38), (95, 38), 76, "190.0 (Y Rail Pitch)", "x", color="#047857")
draw_dim(ax_front, (-150, 318.5), (150, 318.5), 32, "300.0 (X MGN12 Rail Length)", "x", color="#047857")
draw_dim(ax_front, (250, 0), (250, 45), 26, "45.0", "y", color="#1d4ed8")
draw_dim(ax_front, (250, 45), (250, 245), 26, "200.0 (Column)", "y", color="#1d4ed8")
draw_dim(ax_front, (250, 245), (250, 335), 26, "90.0 (2x 45x45 Gantry)", "y", color="#b91c1c")
draw_dim(ax_front, (-250, 0), (-250, 450), -34, "450.0 (Max Z Height)", "y", color="#b91c1c")
ax_front.set_xlim(-320, 315)
ax_front.set_ylim(-68, 485)
ax_front.set_xlabel("X [mm]", fontsize=8)
ax_front.set_ylabel("Z [mm]", fontsize=8)

ax_side = fig1.add_axes([0.535, 0.53, 0.42, 0.39])
vis_side, _ = draw_hlr_view(ax_side, full_assembly, (1, 0, 0), (0, 0, 1), "RIGHT SIDE VIEW (Y - Z)")
draw_dim(ax_side, (-250, 0), (250, 0), -25, "500.0 (45x45 Base Beam - Uncut)", "x", color="#1d4ed8")
draw_dim(ax_side, (-250, 0), (296, 0), -48, "546.0 (Overall Depth incl. Electronics)", "x", color="#b91c1c")
draw_dim(ax_side, (-150, 38), (150, 38), 75, "300.0 (Y MGN12 Rail)", "x", color="#047857")
draw_dim(ax_side, (-2.5, 335), (42.5, 335), 22, "45.0", "x", color="#1d4ed8")
draw_dim(ax_side, (42.5, 275), (95.0, 275), 108, "52.5 (Top Lock)", "x", color="#047857")
draw_dim(ax_side, (-148.5, 0), (-148.5, 99.6), -35, "99.6 (PCB Top)", "y", color="#047857")
ax_side.set_xlim(-310, 340)
ax_side.set_ylim(-68, 485)
ax_side.set_xlabel("Y [mm]", fontsize=8)
ax_side.set_ylabel("Z [mm]", fontsize=8)

ax_top = fig1.add_axes([0.055, 0.07, 0.43, 0.40])
vis_top, _ = draw_hlr_view(ax_top, full_assembly, (0, 0, 1), (0, 1, 0), "TOP VIEW (X - Y)")
draw_dim(ax_top, (-115, -125), (115, -125), -35, "230.0 (Moving Bed)", "x", color="#047857")
draw_dim(ax_top, (-115, -125), (-115, 85), -32, "210.0 (Bed)", "y", color="#047857")
draw_dim(ax_top, (-250, -250), (-250, 250), -36, "500.0 (Frame)", "y", color="#1d4ed8")
ax_top.set_xlim(-320, 315)
ax_top.set_ylim(-300, 330)
ax_top.set_xlabel("X [mm]", fontsize=8)
ax_top.set_ylabel("Y [mm]", fontsize=8)

ax_iso = fig1.add_axes([0.535, 0.14, 0.42, 0.34])
vis_iso, _ = draw_hlr_view(ax_iso, full_assembly, (1.0, -1.15, 0.82), (0, 0, 1), "ISOMETRIC HLR TECHNICAL VIEW")
ax_iso.set_axis_off()

dxf1 = ExportDXF(version=ezdxf.const.DXF2013, unit=Unit.MM)
dxf1.add_layer("VISIBLE_EDGES")
for edges, dx, dy in [(vis_front, 0.0, 0.0), (vis_side, 700.0, 0.0), (vis_top, 0.0, -700.0), (vis_iso, 700.0, -700.0)]:
    moved = [e.moved(ns["Location"]((dx, dy, 0.0))) for e in edges]
    dxf1.add_shape(moved, layer="VISIBLE_EDGES")
dxf1.write(os.path.join(DRAWING_DIR, "Sheet_1_General_Assembly_3View.dxf"))

fig1.savefig(os.path.join(DRAWING_DIR, "Sheet_1_General_Assembly.png"), dpi=200)


# ==============================================================================
# SHEET 2: STRUCTURAL FRAME ASSEMBLY & EXTRUSION CUT LIST
# ==============================================================================
print("4/5: Generating Sheet 2 (Structural Frame & Cut List Diagram)...")

frame_labels = [
    "Base_45x45_Left_500mm", "Base_45x45_Right_500mm",
    "Base_30x30_Front_410mm", "Base_30x30_Rear_410mm",
    "Base_Inner_Y_Beam_Left_440mm", "Base_Inner_Y_Beam_Right_440mm",
    "Gantry_Front_Column_200mm_Left", "Gantry_Rear_Column_200mm_Left", "Gantry_Top_Lock_52_5mm_Left",
    "Gantry_Front_Column_200mm_Right", "Gantry_Rear_Column_200mm_Right", "Gantry_Top_Lock_52_5mm_Right",
    "Bracket_Column_Front_Left", "Bracket_Column_Rear_Left", "Bracket_Column_Front_Right", "Bracket_Column_Rear_Right",
    "Fixed_Gantry_Lower_45x45_500mm", "Fixed_Gantry_Upper_45x45_500mm",
    "Gantry_Rear_Tie_Plate_Left", "Gantry_Rear_Tie_Plate_Right",
]
frame_asm = Compound(children=[part_map[k] for k in frame_labels])

fig2 = plt.figure(figsize=(16.53, 11.69), dpi=200, facecolor="white")
draw_title_block(fig2, 2, "ALUMINUM EXTRUSION FRAME ASSEMBLY & CUT LIST", "1:5")

ax2_top = fig2.add_axes([0.055, 0.50, 0.42, 0.42])
draw_hlr_view(ax2_top, frame_asm, (0, 0, 1), (0, 1, 0), "FRAME TOP VIEW (500 x 500 mm)")
draw_dim(ax2_top, (-250, 250), (250, 250), 32, "500.0 (Overall Width)", "x", color="#b91c1c")
draw_dim(ax2_top, (-205, -250), (205, -250), -32, "410.0 (30x30 K8 Crossbar)", "x", color="#1d4ed8")
draw_dim(ax2_top, (-95, -220), (95, -220), 50, "190.0 (Inner Beam Pitch)", "x", color="#047857")
draw_dim(ax2_top, (250, -220), (250, 220), 28, "440.0 (Inner Y Beam)", "y", color="#047857")
ax2_top.set_xlim(-300, 315)
ax2_top.set_ylim(-305, 310)

ax2_iso = fig2.add_axes([0.52, 0.50, 0.44, 0.42])
draw_hlr_view(ax2_iso, frame_asm, (1.05, -1.15, 0.85), (0, 0, 1), "FRAME ISOMETRIC ASSEMBLY VIEW")
ax2_iso.set_axis_off()

ax_cut = fig2.add_axes([0.055, 0.14, 0.89, 0.30])
ax_cut.set_xlim(0, 1880)
ax_cut.set_ylim(0, 105)
ax_cut.set_axis_off()
ax_cut.set_title("ALUMINUM EXTRUSION STOCK CUT LIST (4x 500 mm 45x45 K10 + 2x 1750 mm 30x30 K8)", fontsize=10, fontweight="bold", color="#0f172a", loc="left")

ax_cut.text(0, 92, "1) 4 pcs x 45x45 mm (10 mm Slot / K10, Length: 500 mm)  -->  UNCUT", fontsize=8.5, fontweight="bold", color="#0f172a")
for i, (label, col) in enumerate([
    ("Base Left Side Beam (500 mm)", "#bfdbfe"),
    ("Base Right Side Beam (500 mm)", "#bfdbfe"),
    ("Fixed Gantry Lower (500 mm)", "#93c5fd"),
    ("Fixed Gantry Upper (500 mm)", "#93c5fd"),
]):
    bx = i * 460
    ax_cut.add_patch(MplRect((bx, 73), 435, 14, fc=col, ec="#1e3a8a", lw=1.0))
    ax_cut.text(bx + 217, 80, label, fontsize=7.8, fontweight="bold", ha="center", va="center", color="#0f172a")

ax_cut.text(0, 58, "2) Bar 1: 30x30 mm (8 mm Slot / K8, Stock: 1750 mm)  -->  Used: 1660 mm (~75 mm offcut)", fontsize=8.5, fontweight="bold", color="#0f172a")
xc = 0.0
for length, label, col in [
    (410, "Front Crossbar\n410 mm", "#bbf7d0"),
    (410, "Rear Crossbar\n410 mm", "#bbf7d0"),
    (440, "Left Y-Rail Beam\n440 mm", "#86efac"),
    (200, "Left Front Col\n200 mm", "#fde68a"),
    (200, "Left Rear Col\n200 mm", "#fde68a"),
    (90, "Offcut\n~75mm", "#e2e8f0"),
]:
    ax_cut.add_patch(MplRect((xc, 38), length - 3, 15, fc=col, ec="#14532d", lw=0.9))
    ax_cut.text(xc + (length - 3) / 2, 45.5, label, fontsize=7.3, fontweight="bold", ha="center", va="center", color="#0f172a")
    xc += length

ax_cut.text(0, 23, "3) Bar 2: 30x30 mm (8 mm Slot / K8, Stock: 1750 mm)  -->  Used: 945 mm (~790 mm SPARE)", fontsize=8.5, fontweight="bold", color="#0f172a")
xc = 0.0
for length, label, col in [
    (440, "Right Y-Rail Beam\n440 mm", "#86efac"),
    (200, "Right Front Col\n200 mm", "#fde68a"),
    (200, "Right Rear Col\n200 mm", "#fde68a"),
    (52.5, "Lock\n52.5", "#fca5a5"),
    (52.5, "Lock\n52.5", "#fca5a5"),
    (805, "SPARE EXTRUSION REMAINING (~790 mm)", "#f1f5f9"),
]:
    ax_cut.add_patch(MplRect((xc, 3), length - 3, 15, fc=col, ec="#334155", lw=0.9))
    ax_cut.text(xc + (length - 3) / 2, 10.5, label, fontsize=7.2, fontweight="bold", ha="center", va="center", color="#0f172a")
    xc += length

fig2.savefig(os.path.join(DRAWING_DIR, "Sheet_2_Frame_and_Cut_List.png"), dpi=200)


# ==============================================================================
# SHEET 3: CUSTOM PLATES & 3D-PRINTABLE BRACKETS FABRICATION + 1:1 DXF
# ==============================================================================
print("5/5: Generating Sheet 3 (Fabrication Drawings + 1:1 DXF) and PDF package...")

fig3 = plt.figure(figsize=(16.53, 11.69), dpi=200, facecolor="white")
draw_title_block(fig3, 3, "CUSTOM PLATES & 3D-PRINTABLE BRACKETS — HOLE PATTERNS", "1:2")

p_xz = part_map["XZ_Carriage_Plate"]
ax3_1 = fig3.add_axes([0.055, 0.52, 0.27, 0.40])
vis_xz, _ = draw_hlr_view(ax3_1, p_xz, (0, -1, 0), (0, 0, 1), "01 - XZ CARRIAGE PLATE (Front)", draw_hidden=True)
draw_dim(ax3_1, (-52, 145), (52, 145), -18, "104.0", "x", color="#b91c1c")
draw_dim(ax3_1, (-38, 375), (38, 375), 14, "76.0 (Z Rail Pitch)", "x", color="#047857")
draw_dim(ax3_1, (52, 145), (52, 375), 16, "230.0", "y", color="#b91c1c")
draw_dim(ax3_1, (-52, 267.5), (-52, 312.5), -16, "45.0 (X Rail)", "y", color="#1d4ed8")
ax3_1.set_xlim(-85, 85)
ax3_1.set_ylim(105, 405)

p_zpl = part_map["Z_Spindle_Plate"]
ax3_2 = fig3.add_axes([0.365, 0.52, 0.27, 0.40])
vis_zpl, _ = draw_hlr_view(ax3_2, p_zpl, (0, -1, 0), (0, 0, 1), "02 - Z SPINDLE PLATE (104x140x12)", draw_hidden=True)
draw_dim(ax3_2, (-52, 140), (52, 140), -16, "104.0", "x", color="#b91c1c")
draw_dim(ax3_2, (-35, 155), (35, 155), -32, "70.0 (4x Ø6.5 Clamp)", "x", color="#1d4ed8")
draw_dim(ax3_2, (-38, 280), (38, 280), 14, "76.0 (8x Ø3.4 Blocks)", "x", color="#047857")
draw_dim(ax3_2, (52, 140), (52, 280), 16, "140.0", "y", color="#b91c1c")
draw_dim(ax3_2, (-35, 155), (-35, 175), -28, "20.0", "y", color="#1d4ed8")
ax3_2.set_xlim(-85, 85)
ax3_2.set_ylim(95, 310)

p_tie = part_map["Gantry_Rear_Tie_Plate_Right"]
ax3_3 = fig3.add_axes([0.675, 0.55, 0.27, 0.37])
vis_tie, _ = draw_hlr_view(ax3_3, p_tie, (0, -1, 0), (0, 0, 1), "09 - GANTRY REAR TIE PLATE (x2)", draw_hidden=True)
draw_dim(ax3_3, (95, 247), (145, 247), -12, "50.0", "x", color="#b91c1c")
draw_dim(ax3_3, (105, 312.5), (135, 312.5), 28, "30.0 (4x Ø6.5 M6)", "x", color="#1d4ed8")
draw_dim(ax3_3, (145, 247), (145, 333), 12, "86.0", "y", color="#b91c1c")
draw_dim(ax3_3, (95, 267.5), (95, 312.5), -12, "45.0 (K10)", "y", color="#047857")
ax3_3.set_xlim(70, 170)
ax3_3.set_ylim(218, 355)

p_xbr = part_map["X_KFL08_Motor_Bracket"]
ax3_4 = fig3.add_axes([0.055, 0.08, 0.27, 0.36])
draw_hlr_view(ax3_4, p_xbr, (1, 0, 0), (0, 0, 1), "03 - RIGHT X KFL08 & MOTOR BRACKET", draw_hidden=True)
draw_dim(ax3_4, (-49.5, 258), (-2.5, 258), -12, "47.0", "x", color="#b91c1c")
draw_dim(ax3_4, (-2.5, 258), (-2.5, 322), 10, "64.0", "y", color="#b91c1c")
draw_dim(ax3_4, (-43.0, 274.5), (-12.0, 274.5), 55, "31.0 (NEMA17 4xØ3.4)", "x", color="#1d4ed8")
ax3_4.set_xlim(-65, 22)
ax3_4.set_ylim(230, 342)

p_ybr = part_map["Y_Front_KFL08_Bridge"]
ax3_5 = fig3.add_axes([0.365, 0.08, 0.27, 0.36])
vis_ybr, _ = draw_hlr_view(ax3_5, p_ybr, (0, -1, 0), (0, 0, 1), "06 - FRONT Y KFL08 SUPPORT BRIDGE", draw_hidden=True)
draw_dim(ax3_5, (-80, 0), (80, 0), -14, "160.0 (Between Y Beams)", "x", color="#b91c1c")
draw_dim(ax3_5, (-18.5, 65), (18.5, 65), 10, "37.0 (KFL08 2xØ5.5)", "x", color="#1d4ed8")
draw_dim(ax3_5, (80, 0), (80, 65), 14, "65.0", "y", color="#b91c1c")
draw_dim(ax3_5, (-80, 0), (-80, 55), -14, "55.0 (Screw Z)", "y", color="#047857")
ax3_5.set_xlim(-108, 108)
ax3_5.set_ylim(-32, 88)

ax_tbl = fig3.add_axes([0.665, 0.14, 0.295, 0.33])
ax_tbl.set_axis_off()
ax_tbl.set_title("3D-PRINTABLE PARTS LIST (PETG / PLA+, >=40% Infill, 4 Walls)", fontsize=8.0, fontweight="bold", color="#0f172a", loc="left")
rows = [
    ["STL #", "Part Name", "Qty", "Envelope (mm)"],
    ["01", "XZ_Carriage_Plate", "1", "104 x 62 x 230"],
    ["02", "Z_Spindle_Plate", "1", "104 x 12 x 140"],
    ["03", "X_KFL08_Motor_Bracket", "1", "55 x 47 x 64"],
    ["04", "Y_KFL08_Motor_Bracket", "1", "70 x 118 x 56"],
    ["05", "X_Left_KFL08_Bracket", "1", "45 x 38 x 64"],
    ["06", "Y_Front_KFL08_Bridge", "1", "160 x 18 x 65"],
    ["07", "Y_Bed_Riser", "2", "30 x 110 x 22"],
    ["08", "Z_Carriage_Spacer", "2", "26 x 7 x 120"],
    ["09", "Gantry_Rear_Tie_Plate", "2", "50 x 10 x 86"],
    ["10", "K10_Slot_M3_Nut_Carrier", "4", "148 x 15.6 x 7"],
]
tbl = ax_tbl.table(cellText=rows[1:], colLabels=rows[0], loc="center", cellLoc="left", colWidths=[0.14, 0.46, 0.12, 0.28])
tbl.auto_set_font_size(False)
tbl.set_fontsize(7.0)
tbl.scale(1.0, 1.18)
for (r, c), cell in tbl.get_celld().items():
    cell.set_edgecolor("#cbd5e1")
    if r == 0:
        cell.set_facecolor("#1e293b")
        cell.get_text().set_color("white")
        cell.get_text().set_weight("bold")
    elif r % 2 == 0:
        cell.set_facecolor("#f8fafc")

dxf3 = ExportDXF(version=ezdxf.const.DXF2013, unit=Unit.MM)
dxf3.add_layer("PLATES_1_1_MM")
for edges, dx, dy in [(vis_xz, 0.0, 0.0), (vis_zpl, 160.0, 0.0), (vis_tie, 220.0, 0.0), (vis_ybr, 0.0, -120.0)]:
    moved = [e.moved(ns["Location"]((dx, dy, 0.0))) for e in edges]
    dxf3.add_shape(moved, layer="PLATES_1_1_MM")
dxf3.write(os.path.join(DRAWING_DIR, "Sheet_3_Plates_1_1_Scale.dxf"))

fig3.savefig(os.path.join(DRAWING_DIR, "Sheet_3_Custom_Parts_Fabrication.png"), dpi=200)

pdf_path = os.path.join(DRAWING_DIR, "PCB_CNC_Technical_Drawings.pdf")
with PdfPages(pdf_path) as pdf:
    pdf.savefig(fig1)
    pdf.savefig(fig2)
    pdf.savefig(fig3)

plt.close(fig1)
plt.close(fig2)
plt.close(fig3)
print("DONE:", pdf_path)
