# Open-Frame Fixed-Gantry Precision PCB Milling CNC — Design Plan

This document summarizes the mechanical architecture, extrusion cut list, and verification specs for the dedicated PCB milling & drilling CNC machine built around `45×45 mm` (10 mm slot) and `30×30 mm` (8 mm slot) aluminum extrusions.

---

## 1. Mechanical Architecture

1. **Double-Stacked `90 × 45 mm` Fixed X-Gantry:**
   - Two uncut `45×45 mm (500 mm)` extrusions form the left/right base beams, and the remaining two `45×45 mm (500 mm)` extrusions are stacked vertically and locked together via rear tie plates (`09_Gantry_Rear_Tie_Plate_x2.stl`) to form a rigid `90 × 45 mm` fixed bridge—no end-tapping required.
2. **Short Dual Vertical Columns (`4 × 200 mm`, `30×30 mm`):**
   - Keeping the open-frame PCB gantry low (`200 mm` column height, `z: 45 .. 245 mm`) with front-and-rear paired columns and `52.5 mm` upper tie blocks minimizes overhang flex and chatter during fine `0.1 mm` isolation milling.
3. **Full Steel Linear Rails on All 3 Axes (`6 × 300 mm MGN12H`):**
   - Two `300 mm MGN12` rails with `MGN12H` long carriages on each axis (X, Y, Z) provide a `~200 × 200 mm` usable PCB work envelope with zero rail cutting.
   - **10 mm Slot (`K10`) M3 Rail Mounting:** Because commercial M3 T-nuts for `10 mm` industrial slots are uncommon, `10_K10_Slot_M3_Nut_Carrier_150mm_x4.stl` holds standard M3 hex nuts inside the `45×45` slot while self-centering the `12 mm` MGN12 rails.
4. **Zero-Belt Leadscrew Drive (`3 × T8` + Anti-Backlash Nuts + `4 × KFL08`):**
   - X and Y use direct-drive `17HS3401` (`42×42×34 mm`, `Ø5 mm` shaft) motors for `0°` gearbox backlash.
   - Z uses a `17HS4401 + 5.18:1` planetary geared motor (`Ø8 mm` shaft) for micron-level depth control and zero spindle drop on power-off.
5. **Isolated 48V 12,000 RPM ER11 Spindle + Copper Height-Mapping:**
   - The `200W Ø52 mm` spindle runs on a dedicated `48V 350W` PSU isolated from the `24V 5A` controller PSU.
   - Mainboard header `J2 (BL_PROBE + GND)` clips to the copper clad and V-bit for automatic surface height-mapping prior to milling.

---

## 2. Aluminum Extrusion Cut List (`500 × 500 mm` Base Frame)

- **`4 × 500 mm` (`45×45 mm`, 10 mm Slot) — Uncut:**
  - `2 × 500 mm`: Left & right main base beams (`x: ±205 .. ±250 mm`)
  - `2 × 500 mm`: Lower & upper fixed X-gantry bridge (`90 × 45 mm`, `z: 245 .. 335 mm`)
- **Bar 1 — `1750 mm` (`30×30 mm`, 8 mm Slot) — Total used: `1660 mm` (`~75 mm` offcut):**
  - `2 × 410 mm`: Front & rear base crossbars (`500 - 2×45 = 410 mm`)
  - `1 × 440 mm`: Left inner Y-rail support beam (`500 - 2×30 = 440 mm`)
  - `2 × 200 mm`: Left front & rear gantry columns
- **Bar 2 — `1750 mm` (`30×30 mm`, 8 mm Slot) — Total used: `945 mm` (`~790 mm` spare):**
  - `1 × 440 mm`: Right inner Y-rail support beam
  - `2 × 200 mm`: Right front & rear gantry columns
  - `2 × 52.5 mm`: Left & right upper rear column lock blocks

---

## 3. CAD & Fabrication Files

- **Machine BOM:** [`MACHINE_BOM.md`](./MACHINE_BOM.md)
- **Controller Electronics BOM:** [`controller_pcb/BOM.md`](../controller_pcb/BOM.md)
- **Parametric 3D CAD Script (Build123d):** [`cad/pcb_cnc_model.py`](./cad/pcb_cnc_model.py)
- **3D Assembly (`STEP` / `STL`):** [`cad/pcb_cnc_machine.step`](./cad/pcb_cnc_machine.step) | [`cad/pcb_cnc_machine.stl`](./cad/pcb_cnc_machine.stl)
- **2D Technical Drawings (`PDF` / `PNG` / `DXF`):** [`cad/technical_drawings/PCB_CNC_Technical_Drawings.pdf`](./cad/technical_drawings/PCB_CNC_Technical_Drawings.pdf)
- **3D Printable Brackets & Fixtures (`10 STLs`):** [`cad/printable_parts/`](./cad/printable_parts/)
