# Mainboard Electronics Bill of Materials (BOM)

Source schematic: `mainboard.kicad_sch`  
Total components: **100**

---

## 1. ICs & Voltage Regulators

| Done | Reference | Value / Part | Qty | Footprint | Description |
| :---: | :--- | :--- | :---: | :--- | :--- |
| [ ] | `U4` | **STM32F401RETx** | 1 | `LQFP-64_10x10mm_P0.5mm` | ARM Cortex-M4 MCU (SMD) |
| [ ] | `U5` | **LM2575-12BT** | 1 | `TO-220-5_Vertical` | 12V 1A Buck Regulator (THT) |
| [ ] | `U1` | **L7805** | 1 | `TO-252-3_TabPin2` (DPAK) | 5V 1.5A Linear Regulator (SMD) |
| [ ] | `U2` | **AMS1117-3.3** | 1 | `SOT-223-3_TabPin2` | 3.3V 1A LDO Regulator (SMD) |
| [ ] | `U3` | **USBLC6-2SC6** | 1 | `SOT-23-6_Handsoldering` | USB ESD Protection (SMD) |
| [ ] | `U6` | **TC4427xOA** | 1 | `SOIC-8_3.9x4.9mm_P1.27mm` | Dual 1.5A MOSFET Driver (SMD) |

## 2. MOSFETs, Diodes & LEDs

| Done | Reference | Value / Part | Qty | Footprint | Description |
| :---: | :--- | :--- | :---: | :--- | :--- |
| [ ] | `Q1–Q3` | **IRLZ44NS** *(TO-263 SMD)* | 3 | `TO-263-2` (D²PAK) | N-Channel Logic-Level MOSFET (SMD) |
| [ ] | `D2–D6` | **1N5819W** *(SOD-123)* | 5 | `D_SOD-123` | 40V 1A Schottky Diode (SMD) |
| [ ] | `D1, D7, D8` | **LED** | 3 | `LED_0805` | Status Indicator LED (SMD) |

## 3. Stepper Motor Driver Sockets

| Done | Reference | Value / Part | Qty | Footprint | Description |
| :---: | :--- | :--- | :---: | :--- | :--- |
| [ ] | `A1–A4` | **X / Y / Z / E_STEP** | 4 | `Pololu_Breakout-16_15.2x20.3mm` | A4988 / DRV8825 / TMC2208 / TMC2209 compatible *(requires 8× `1x8 2.54mm` female headers for pluggable drivers)* |

## 4. Crystal & Inductors

| Done | Reference | Value / Part | Qty | Footprint | Description |
| :---: | :--- | :--- | :---: | :--- | :--- |
| [ ] | `Y2` | **Crystal (8 MHz or 25 MHz)** | 1 | `Crystal_HC49-4H_Vertical` | External MCU Crystal (THT) |
| [ ] | `L1` | **330uH** | 1 | `L_7.3x7.3_H4.5` | LM2575 Buck Inductor (SMD) |
| [ ] | `L2` | **100uH or 120R @100MHz** | 1 | `L_0805` | Ferrite Bead / Inductor (SMD) |

## 5. Resistors (All `0805` SMD)

| Done | Reference | Value | Qty | Footprint |
| :---: | :--- | :--- | :---: | :--- |
| [ ] | `R4, R5, R13, R15–R18, R23, R26, R27, R39` | **10K** | 11 | `R_0805` |
| [ ] | `R19, R20, R24, R25, R37, R38` | **4.7K** | 6 | `R_0805` |
| [ ] | `R10, R14, R21, R22` | **1K** | 4 | `R_0805` |
| [ ] | `R1, R2, R28` | **1.5K** | 3 | `R_0805` |
| [ ] | `R6, R7` | **10Ω** | 2 | `R_0805` |
| [ ] | `R12` | **100Ω** | 1 | `R_0805` |
| [ ] | `R29` | **330Ω** | 1 | `R_0805` |

## 6. Capacitors

| Done | Reference | Value | Qty | Footprint | Description |
| :---: | :--- | :--- | :---: | :--- | :--- |
| [ ] | `C7–C10, C13, C14, C20, C23–C25, C31` | **100nF** | 11 | `C_0805` | Ceramic (SMD) |
| [ ] | `C4–C6, C11, C17, C18, C32, C33` | **10uF** | 8 | `C_0805` | Ceramic (SMD) |
| [ ] | `C26–C30, C34, C35` | **100uF** | 7 | `CP_Elec_6.3x7.7` | Aluminum Electrolytic (SMD, Ø6.3×7.7mm, ≥35V) |
| [ ] | `C15, C16` | **22pF** | 2 | `C_0805` | Crystal Load Capacitor (SMD) |
| [ ] | `C12` | **1uF** | 1 | `C_0805` | Ceramic (SMD) |
| [ ] | `C21` | **4.7uF** | 1 | `C_0805` | Ceramic (SMD) |

## 7. Connectors & Switch

| Done | Reference | Value / Function | Qty | Footprint |
| :---: | :--- | :--- | :---: | :--- |
| [ ] | `J3` | **USB-C (USB 2.0, 16-Pin)** | 1 | `USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal` |
| [ ] | `J9` | **DC_IN (24V Power Terminal)** | 1 | `TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal` |
| [ ] | `J15–J17` | **OUT1 (BED/SPINDLE), OUT2 (HOTEND/LASER), OUT3 (FAN/COOLANT)** | 3 | `PhoenixContact_MCV_1,5_2-G-5.08_1x02_P5.08mm_Vertical` |
| [ ] | `J5, J8, J20, J23` | **motor_out_x / y / z / e** | 4 | `JST_EH_B4B-EH-A_1x04_P2.50mm_Vertical` |
| [ ] | `J1` | **Display / SD Card Header** | 1 | `PinHeader_1x12_P2.54mm_Vertical` |
| [ ] | `J2` | **Auxiliary / Probe Header (`BL_PROBE`)** | 1 | `PinHeader_1x08_P2.54mm_Vertical` |
| [ ] | `J4` | **SWD (Programming)** | 1 | `PinSocket_1x04_P2.54mm_Vertical` |
| [ ] | `J10–J14` | **X/Y/Z_MIN Endstops, TEMP_1/2_TH** | 5 | `PinHeader_1x02_P2.54mm_Vertical` |
| [ ] | `SW2` | **Push Button** | 1 | `SW_PUSH_6mm_H5mm` (6×6mm, 5mm height, THT) |

---

## Sourcing Notes

1. **`Q1–Q3` (`IRLZ44N` → `IRLZ44NS`)**: The PCB footprint is SMD **`TO-263-2` (D²PAK)**; order **`IRLZ44NS`**.
2. **`D2–D6` (`1N5819WS` → `1N5819W`)**: The PCB footprint is **`SOD-123`**; order **`1N5819W`**.
3. **`Y2` Crystal Frequency**: Select **8 MHz** or **25 MHz** (`HC49-4H`) to match your target firmware clock config (grblHAL / Marlin / Klipper).
4. **Capacitor Voltage Rating**: Because `DC_IN` is +24V, use **≥35V** (preferably 50V) for `100uF` electrolytics (`C26–C30, C34, C35`) and power-rail ceramics.
