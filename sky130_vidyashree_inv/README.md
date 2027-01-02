# sky130_vidyashree_inv

[Workshop overview](../README.md) · [Day 3 baseline](../Day3/README.md) · [Measurements](reports/characterization.csv)

The assigned inverter reached a mean propagation delay of **116.522 ps**, a **30.66% reduction** relative to the Day 3 reference. The low-to-high delay remained the slower direction at 160.840 ps. The switching point shifted by -11.20 mV.

## Cell design and verification

| Cell | Wn / Wp (µm) | Ln / Lp (µm) | Footprint (µm) |
|---|---|---|---|
| sky130_vidyashree_inv | 0.64 / 0.80 | 0.23 / 0.23 | 1.38 × 2.72 |

The layout adapts the [Day 3 design](../Day3/layout/sky130_inv_w043.mag), based on [Nickson Jose’s reference inverter](https://github.com/nickson-jose/vsdstdcelldesign). A drives the transistor gates. Y is the shared drain output. VPWR and VGND connect the supply and ground.

Magic initially flagged poly contact spacing to diffusion. Resizing and moving the contact to a 0.17 × 0.17 µm square left 0.20 µm to NMOS diffusion and 0.24 µm to PMOS diffusion. The full cell DRC reported zero errors after correction. Extracted dimensions, device connections and the four LEF pins were checked. Independent LVS remains unverified.

[Magic layout](layout/sky130_vidyashree_inv.mag) · [LEF](lef/sky130_vidyashree_inv.lef) · [Extracted SPICE](netlists/sky130_vidyashree_inv.spice) · [Magic log](verified/magic.log)

## Characterization

Both designs used TT models, 1.8 V, 27 °C and a 10 fF load. The assigned netlist includes six explicit parasitic capacitors. The transient stimulus used 100 ps edges, a 2 ns high pulse and a 4 ns period. Rise and fall times use 20% and 80% thresholds. Delays use 50% crossings. Results describe these two layouts under the stated conditions. The geometry and parasitics changed along with transistor widths.

| Metric | Unit | Day 3 | Assigned |
|---|---|---:|---:|
| Rise 20–80% | ps | 276.038 | 165.205 |
| Fall 80–20% | ps | 83.284 | 54.644 |
| tPHL | ps | 95.007 | 72.205 |
| tPLH | ps | 241.090 | 160.840 |
| Mean delay | ps | 168.048 | 116.522 |
| VM | V | 0.795633 | 0.784438 |
| VIL | V | 0.708456 | 0.702755 |
| VIH | V | 0.852145 | 0.839674 |
| VOH | V | 1.751551 | 1.752771 |
| VOL | V | 0.050454 | 0.047684 |
| NML | V | 0.658002 | 0.655070 |
| NMH | V | 0.899406 | 0.913097 |
| Minimum gain | V/V | -38.834300 | -39.517820 |

VIL and VIH are the two points where the DC gain crosses −1. Linear interpolation gives VOH at VIL and VOL at VIH. The low margin is VIL − VOL and the high margin is VOH − VIH.

## Waveforms and timing

![Input and output waveforms](graphs/01_transient.png)

![Rise and fall times](graphs/02_edges.png)

![Propagation delay](graphs/03_delay.png)

## DC response and comparison

![DC transfer curve](graphs/04_vtc.png)

![Switching point](graphs/05_threshold.png)

![DC gain](graphs/06_gain.png)

![Static noise margins](graphs/07_margins.png)

![Timing comparison](graphs/08_comparison.png)

## Reproducing the measurements

From this directory, adjust the SKY130 model path in both simulation decks if needed. Use ngspice with the SKY130 PDK, then Python 3 with NumPy and Matplotlib. The plotting script reads the assigned measurements from the logs and waveforms and uses the documented Day 3 baseline.

    ngspice -b simulations/inverter_tran.spice > reports/transient.log 2>&1
    ngspice -b simulations/inverter_vtc.spice > reports/vtc.log 2>&1
    python3 build_vidyashree.py

This is a standalone cell study. Days 4 and 5 used the earlier inverter.


---

## Practical Implementation Screenshots

### 1. Custom Cell Workspace

![Custom Cell Workspace](screenshots/01_custom_cell_workspace.png)

### 2. Assigned Transistor Dimensions

![Assigned Transistor Dimensions](screenshots/02_assigned_transistor_dimensions.png)

### 3. Initial DRC Violations

![Initial DRC Violations](screenshots/03_initial_drc_verification.png)

### 4. Corrected Layout and Zero DRC Verification

![Corrected Layout and Zero DRC Verification](screenshots/04_corrected_drc_verification.png)

### 5. Personalized Inverter Layout in Magic

![Personalized Inverter Layout in Magic](screenshots/05_sky130_vidyashree_inv_layout.png)

### 6. Extracted SPICE Netlist and LEF Verification

![Extracted SPICE Netlist and LEF Verification](screenshots/06_extracted_spice_lef.png)

### 7. Parasitic Capacitance Extraction

![Parasitic Capacitance Extraction](screenshots/07_parasitic_extraction.png)

### 8. Transient Simulation Results

![Transient Simulation Results](screenshots/08_transient_simulation.png)

### 9. Voltage Transfer Characteristic Simulation

![Voltage Transfer Characteristic Simulation](screenshots/09_vtc_simulation.png)

