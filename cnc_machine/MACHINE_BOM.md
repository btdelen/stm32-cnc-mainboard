# Precision PCB Milling CNC — Bill of Materials (BOM)

Complete mechanical, motion, spindle, and electronics parts list for the open-frame fixed-gantry PCB milling CNC machine (`500 × 500 mm` footprint, `~200 × 200 mm` working area). All parts are standard off-the-shelf international metric components with no vendor lock-in.

---

## 1. Structural Aluminum Extrusions

| Qty | Profile Spec | Stock Length | Role / Cut Breakdown |
| :---: | :--- | :---: | :--- |
| **4** | **45×45 mm T-Slot (10 mm Slot / Series 10)** | `500 mm` | **Uncut:** `2×` left/right base beams, `2×` stacked `90×45 mm` fixed X-gantry bridge |
| **2** | **30×30 mm T-Slot (8 mm Slot / Series 8)** | `1750 mm` | Cut into: `2× 410 mm` front/rear base crossbars, `2× 440 mm` inner Y-rail beams, `4× 200 mm` dual gantry columns, `2× 52.5 mm` upper column locks *(~790 mm spare remains)* |

---

## 2. Stepper Motors (Dimensions & Axis Assignment)

| Qty | Axis | Model / Type | Body Dimensions | Shaft | Electrical & Torque Specs | Notes |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| **2** | **X & Y** | **NEMA 17 `17HS3401`** (Direct Drive, 4-lead) | `42 × 42 × 34 mm` (NEMA 17, `31×31 mm` M3 bolt pattern, `Ø22 mm` pilot boss) | `Ø5 mm × 24 mm` | `1.3A`, `28 N·cm` holding torque, `1.8°/step` | Zero gearbox backlash for high-precision XY isolation milling |
| **1** | **Z** | **NEMA 17 `17HS4401` + `5.18:1` Planetary Gearbox** (4-lead) | Motor `42 × 42 × 40 mm` + Cylindrical Gearbox `Ø36 × 28 mm` (total body `68 mm`) | `Ø8 mm × 30 mm` (D-shaft) | `1.7A`, `~1.68 N·m` output torque, `~0.35°/step` | Gravity preloads gear teeth to zero vertical backlash and prevents spindle drop on power-off |
| *1* | *Spare / Future E* | *NEMA 17 `17HS4401` + `5.18:1` Planetary Gearbox* | `42 × 42 × 40 mm` + `Ø36 × 28 mm` gearbox | `Ø8 mm` | `1.7A`, `~1.68 N·m` | Optional future 3D printer extruder |
| *1* | *Spare* | *NEMA 17 `42BYG` + `5.18:1` Planetary Gearbox* | `42 × 42 × 40 mm` + `Ø36 × 28 mm` gearbox | `Ø8 mm` | `5.18:1` planetary gearhead | Spare geared motor |
| *1* | *Spare* | *STEPPERONLINE `17HS15-0404S` NEMA 17* | `42 × 42 × 39 mm` | `Ø5 mm` | `12V`, `0.4A`, `40 N·cm` (`56.6 oz·in`) | Spare ungeared motor |

---

## 3. Linear Motion & Leadscrew Drive

| Qty | Component | Specification | Usage |
| :---: | :--- | :--- | :--- |
| **6** | **MGN12 Linear Rail + MGN12H Carriage** | `300 mm` steel rail (`12 × 8 mm`, `25 mm` M3 hole pitch) + `MGN12H` long block (`27 × 46 × 10 mm`, `20×20 mm` M3 pattern) | `2×` Y-axis, `2×` X-axis, `2×` Z-axis (no rail cutting required) |
| **3** | **T8 Trapezoidal Steel Leadscrew** | `Ø8 mm`, `300 mm` length (`2 mm` pitch; `T8×8` 4-start or `T8×2` 1-start) | `1×` X (`300 mm`), `1×` Y (`300 mm`), `1×` Z (cut to `190 mm`) |
| **3** | **T8 Spring-Loaded Anti-Backlash Nut** | Brass, matching leadscrew lead (`8 mm` or `2 mm`) | X, Y, and Z zero-backlash leadscrew drive |
| **4** | **KFL08 Flanged Pillow-Block Bearing** | `Ø8 mm` bore, `48 × 27 × 13 mm` flange, `37 mm` M5 bolt spacing | `2×` X-axis + `2×` Y-axis leadscrew end supports |
| **2** | **Flexible Shaft Coupler `5 × 8 mm`** | `Ø19 × 25 mm` aluminum | X & Y (`Ø5 mm` motor shaft → `Ø8 mm` T8 leadscrew) |
| **1** | **Flexible Shaft Coupler `8 × 8 mm`** | `Ø19 × 25 mm` aluminum | Z (`Ø8 mm` geared motor shaft → `Ø8 mm` T8 leadscrew) |

---

## 4. Spindle, Tooling & Workholding

| Qty | Component | Specification | Notes |
| :---: | :--- | :--- | :--- |
| **1** | **200W CNC Spindle Motor (ER11)** | `12–48V DC`, `Ø52 mm` body, **12,000 RPM @ 48V**, integrated ground ER11 shaft | Recommended over set-screw ER11 adapters to keep runout `< 0.02 mm` |
| **1** | **52 mm Aluminum Spindle Clamp** | Cast aluminum, `70 × 20 mm` 4× M6 mounting pattern | Bolts directly to `02_Z_Spindle_Plate` |
| **1** | **ER11 `3.175 mm` (1/8") Precision Collet** | Standard ER11 spring collet | Holds standard `1/8"` PCB V-bits and micro drills |
| **1** | **48V 7.3A (350W) Switch-Mode PSU** | Metal case, isolated from controller logic PSU | Dedicated spindle power prevents EMI/brownouts on MCU |
| **1** | **PWM DC Motor Speed Controller** | `9V–60V`, `20A` rated | Manual/PWM RPM adjustment for 48V spindle |
| **1** | **PCB Engraving V-Bit Set** | `3.175 mm` shank, carbide `0.1 mm` tip, `20°` (fine SMD) / `60°` (power traces) | Isolation milling |
| **1** | **PCB Micro Drill Bit Set (10 pcs)** | `3.175 mm` shank, carbide `0.3 mm – 1.2 mm` | Through-hole & via drilling |
| **1** | **Moving Bed Plate + Spoilboard** | `230 × 210 × 10 mm` aluminum/composite base + `230 × 210 × 18 mm` MDF spoilboard | Supports up to `~200 × 200 mm` FR4 copper-clad boards |

---

## 5. Controller & Motion Electronics

| Qty | Component | Specification | Notes |
| :---: | :--- | :--- | :--- |
| **1** | **STM32F401RE Custom CNC Mainboard** | `100 × 100 mm`, 24V input, `J2 BL_PROBE` copper height-mapping | See [`controller_pcb/BOM.md`](../controller_pcb/BOM.md) |
| **3** | **TMC2209 V2.0 Stepper Drivers** | StepStick format (or `DRV8825` budget alternative) | X, Y, Z silent low-vibration microstepping |
| **1** | **24V 5A (120W) Switch-Mode PSU** | Metal case | Dedicated power for STM32 mainboard + 3 stepper motors |
| **3** | **Mechanical Limit Switches** | Microswitch endstops (X, Y, Z homing) | Connects to `J10–J12` on mainboard |

---

## 6. Frame Hardware & Fasteners (`45×45 K10` + `30×30 K8`)

| Qty | Component | Specification | Usage |
| :---: | :--- | :--- | :--- |
| **16** | **30×30 Corner Bracket (8 mm Slot)** | Standard 2-hole narrow L-bracket (`~28 mm` wide) | Base corners, inner Y-beams, lower columns, upper locks |
| **4** | **45×45 Corner Bracket (10 mm Slot)** | Standard 2-hole L-bracket | Secures `90×45 mm` fixed X-gantry to vertical columns |
| **35** | **M5 T-Slot Nut (30×30 / 8 mm Slot)** | Sliding or spring-ball T-nut | All `30×30` brackets and Y-axis mounts |
| **30** | **M5 or M6 T-Slot Nut (45×45 / 10 mm Slot)** | Sliding or spring-ball T-nut | `45×45` base, X-axis brackets, and rear gantry tie plates |
| **14** | **M3 T-Slot Nut (30×30 / 8 mm Slot)** | Knurled / sliding M3 T-nut | Secures `2×` Y-axis MGN12 rails to `30×30` inner beams |
| **1** | **Assorted Socket-Head Cap Screws & Nuts** | `M5×10`, `M5×16`, `M6×12`, `M3×8..25` + standard `M3` hex nuts | Standard `M3` hex nuts drop into `10_K10_Slot_M3_Nut_Carrier_150mm_x4.stl` to mount X-axis MGN12 rails into `10 mm` K10 slots |
