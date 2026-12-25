# STM32 CNC Mainboard & Fixed-Gantry Precision PCB Milling CNC

An open-source hardware project combining a custom **STM32F401RE 4-axis CNC controller mainboard** (KiCad) with a **rigid, beltless, fixed-gantry PCB milling & drilling CNC machine** designed around `45×45 mm` (10 mm slot) and `30×30 mm` (8 mm slot) aluminum extrusions, `MGN12H` steel linear rails, `T8` anti-backlash leadscrews, and an isolated `48V 12,000 RPM ER11` spindle.

---

## 1. Visual Overview

### 3D Machine Assembly (`500 × 546 × 450 mm`, `~200 × 200 mm` Work Area)
![3D CNC Machine Views](cnc_machine/cad/pcb_cnc_machine_views.png)

### Custom STM32F401RE Controller Mainboard (`100 × 100 mm`)
![STM32 CNC Mainboard](controller_pcb/mainboard.png)

---

## 2. Engineering Technical Drawings (`PDF` / `PNG` / `1:1 DXF`)

- **Complete 3-Sheet A3 Vector PDF Package:** [`PCB_CNC_Technical_Drawings.pdf`](cnc_machine/cad/technical_drawings/PCB_CNC_Technical_Drawings.pdf)
- **Mainboard Schematic PDF:** [`mainboard.pdf`](controller_pcb/mainboard.pdf)
- **1:1 Scale CAD Vector DXFs:** [`Sheet_1_General_Assembly_3View.dxf`](cnc_machine/cad/technical_drawings/Sheet_1_General_Assembly_3View.dxf) | [`Sheet_3_Plates_1_1_Scale.dxf`](cnc_machine/cad/technical_drawings/Sheet_3_Plates_1_1_Scale.dxf)

### Sheet 1 — General Assembly & Principal Dimensions
![Sheet 1 General Assembly](cnc_machine/cad/technical_drawings/Sheet_1_General_Assembly.png)

### Sheet 2 — Extrusion Frame Assembly & Cut List (`45×45 K10` + `30×30 K8`)
![Sheet 2 Frame and Cut List](cnc_machine/cad/technical_drawings/Sheet_2_Frame_and_Cut_List.png)

### Sheet 3 — Custom Plates & 3D-Printable Brackets Fabrication
![Sheet 3 Custom Parts Fabrication](cnc_machine/cad/technical_drawings/Sheet_3_Custom_Parts_Fabrication.png)

---

## 3. Key Specifications

| Subsystem | Specification |
| :--- | :--- |
| **Frame** | `4 × 500 mm` `45×45 mm` (10 mm slot, uncut) + `2 × 1750 mm` `30×30 mm` (8 mm slot) → `90×45 mm` double-stacked fixed X-gantry |
| **Linear Motion** | `6 × 300 mm` `MGN12` steel linear rails + `6 × MGN12H` long carriages (2 per axis, no cutting required) |
| **Drive Train** | `3 × T8` trapezoidal steel leadscrews + `3 ×` spring-loaded brass anti-backlash nuts + `4 × KFL08` pillow-block bearings |
| **X & Y Motors** | `2 × NEMA 17 17HS3401` (`42×42×34 mm`, `Ø5 mm` shaft, `1.3A`, `28 N·cm`) — direct drive, zero gearbox backlash |
| **Z Motor** | `1 × NEMA 17 17HS4401 + 5.18:1` planetary gearbox (`42×42×40 mm` + `Ø36×28 mm`, `Ø8 mm` shaft, `~1.68 N·m`) |
| **Spindle** | `200W 12–48V DC` (`Ø52 mm`, `12,000 RPM @ 48V`, `ER11` with `3.175 mm` collet) on isolated `48V 7.3A` PSU |
| **Controller** | Custom `100×100 mm` `STM32F401RE` mainboard (`24V 5A` PSU, `TMC2209`/`DRV8825`, `J2 BL_PROBE` copper height-mapping, `OUT2` laser/PWM expansion) |

---

## 4. Repository Structure

```text
.
├── LICENSE                                         # MIT License
├── README.md                                       # Project overview & documentation
├── controller_pcb/                                 # Custom STM32F401RE KiCad PCB project
│   ├── mainboard.kicad_pro / .kicad_sch / .kicad_pcb
│   ├── mainboard.pdf                               # Full schematic PDF
│   ├── mainboard.png                               # PCB render
│   ├── BOM.md / BOM.csv                            # 100-component electronics BOM
│   └── production/                                 # Gerber & fabrication outputs
└── cnc_machine/                                    # Fixed-gantry PCB milling CNC
    ├── MACHINE_BOM.md                              # Complete mechanical/electronics BOM & motor specs
    ├── DESIGN_PLAN.md                              # Architecture & extrusion cut list
    └── cad/
        ├── pcb_cnc_model.py                        # Parametric Build123d (OpenCASCADE) 3D CAD source
        ├── generate_technical_drawings.py          # Automated HLR 2D PDF/PNG/DXF generator
        ├── pcb_cnc_machine.step / .stl             # Full 67-part 3D assembly
        ├── pcb_cnc_machine_views.png               # 4-view shaded assembly render
        ├── pcb_cnc_machine_section_views.png       # Quarter cross-section render
        ├── printable_parts/                        # 10 ready-to-print STL brackets & fixtures (01..10)
        └── technical_drawings/                     # 3-sheet A3 PDF, PNGs, and 1:1 DXFs
```

---

## 5. Bills of Materials & Build Guides

- **CNC Machine Mechanical & Motion BOM (with full motor dimensions):** [`cnc_machine/MACHINE_BOM.md`](cnc_machine/MACHINE_BOM.md)
- **CNC Frame Architecture & Cut List:** [`cnc_machine/DESIGN_PLAN.md`](cnc_machine/DESIGN_PLAN.md)
- **STM32 Controller Electronics BOM:** [`controller_pcb/BOM.md`](controller_pcb/BOM.md) | [`controller_pcb/BOM.csv`](controller_pcb/BOM.csv)
- **3D-Printable Parts (`10 STLs`):** [`cnc_machine/cad/printable_parts/`](cnc_machine/cad/printable_parts/) *(recommended: PETG or PLA+, ≥40% infill, 4 perimeters; rotate `01_XZ_Carriage_Plate.stl` 45° diagonally on a `220×220 mm` print bed)*

---

## 6. License

This project is licensed under the **MIT License** — see the [`LICENSE`](LICENSE) file for details.
