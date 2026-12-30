# Day 2 – Good Floorplan vs. Bad Floorplan and Introduction to Library Cells

## Overview

Day 2 explores ASIC floorplanning, standard-cell placement,
physical-only cells, power distribution and standard-cell
characterization using OpenLANE and the SKY130 PDK.

The PicoRV32A processor synthesized during Day 1 was used
for the physical design experiments.

## Objectives

- Understand core utilization and aspect ratio.
- Calculate die and core dimensions.
- Generate and visualize a floorplan using Magic.
- Understand I/O placement, tap cells and endcaps.
- Generate the power distribution network.
- Perform global and detailed placement.
- Compare floorplans at 50% and 65% target utilization.
- Analyse post-placement static timing results.
- Explore standard-cell circuit design and characterization.

## 1. Experimental Environment

| Component | Configuration |
|---|---|
| Design | PicoRV32A |
| OpenLANE | 1.0.2 |
| PDK | SKY130A |
| Standard-cell library | sky130_fd_sc_hd |
| Synthesis strategy | AREA 2 |
| Clock period | 10 ns |
| Target frequency | 100 MHz |
| Floorplan trials | 50% and 65% utilization |
| Placement trial | 50% utilization |
| Layout viewer | Magic |

## 2. Physical Design Flow

```mermaid
flowchart TD
    A[RTL Synthesis] --> B[Initial Floorplanning]
    B --> C[IO Placement]
    C --> D[Tap and Endcap Insertion]
    D --> E[Power Distribution Network]
    E --> F[Global Placement]
    F --> G[Timing Analysis]
    G --> H[Resizer Optimization]
    H --> I[Detailed Placement]
    I --> J[Post-Placement STA]
    E --> K[Magic Floorplan Visualization]
    I --> L[Magic Placement Visualization]
```

## 3. Floorplanning Theory

Floorplanning determines the physical dimensions and basic
organization of a chip before standard-cell placement.

The die is the complete physical design region, while the
core is the region available for placement and implementation.

The utilization factor is the ratio of total cell area to
available core area.

$$
U = \frac{A_{cells}}{A_{core}}\times100
$$

Higher utilization may reduce chip area but can increase
routing congestion and make timing optimization difficult.

A good floorplan must balance area, timing, routing resources,
power delivery and pin accessibility.

## 4. Floorplan Execution

```tcl
prep -design picorv32a -tag day2_floorplan_50
run_synthesis
run_floorplan
```

The floorplanning stage completed initial floorplan generation,
I/O placement, tap-cell and endcap insertion, and PDN generation.

For the second experiment, the core utilization was changed
in the active interactive session.

```tcl
prep -design picorv32a -tag day2_floorplan_65
set ::env(FP_CORE_UTIL) 65
run_synthesis
run_floorplan
```

The interactive override was necessary because the attempted
alternative configuration selection initially loaded the
default 50% configuration.

The original experiment was preserved in a separate run.

## 5. Die and Core Area Comparison

| Parameter | 50% utilization | 65% utilization |
|---|---:|---:|
| Die width (um) | 578.910 | 509.095 |
| Die height (um) | 589.630 | 519.815 |
| Core width (um) | 567.640 | 497.720 |
| Core height (um) | 565.760 | 497.760 |
| Die area (um2) | 341342.7033 | 264635.217425 |
| Core area (um2) | 321148.0064 | 247745.1072 |
| Tap cells | 4515 | 3515 |
| Endcaps | 416 | 366 |

### Die area calculation

$$
A_{die}=W_{die}\times H_{die}
$$

The die area reduced by approximately 22.47%.

![Die area comparison](graphs/die_area_comparison.png)

### Core area comparison

The core area reduced by approximately 22.86% when the
target utilization increased from 50% to 65%.

![Core area comparison](graphs/core_area_comparison.png)

## 6. Tap Cells and Endcaps

Tap cells provide electrical connections to wells and
substrate regions, helping prevent latch-up.

Endcap cells are placed at standard-cell row boundaries
to satisfy physical implementation requirements.

| Physical cell | 50% | 65% |
|---|---:|---:|
| Tap cells | 4515 | 3515 |
| Endcaps | 416 | 366 |

![Physical cell comparison](graphs/physical_cell_comparison.png)

## 7. Power Distribution Network

The power distribution network provides power and ground
connections throughout the design.

The PicoRV32A floorplan used VPWR and VGND power nets.

A VSRC warning indicated that default voltage-source
locations were assumed. Accurate IR-drop verification
requires appropriate source-location information.

## 8. Magic Layout Visualization

The generated merged LEF and floorplan DEF were imported
into Magic using the SKY130A technology configuration.

The floorplan was inspected for:

- Physical design boundaries
- I/O pin locations
- Tap cells and endcaps
- Power grid structures
- Standard-cell placement regions

The imported floorplan displayed preliminary DRC markers.
Final DRC and LVS verification were not completed in this
experiment.

## 9. Global and Detailed Placement

A separate run preserved the original floorplan experiment.

```tcl
prep -design picorv32a -tag day2_placement_50
run_synthesis
run_floorplan
run_placement
```

Global placement determines approximate standard-cell positions
with consideration of wirelength, density and other objectives.

Detailed placement assigns cells to legal placement sites
and resolves placement overlaps.

The OpenLANE placement stage also executed resizer design
optimizations and static timing analysis.

## 10. Post-Placement Static Timing Analysis

| Parameter | Synthesis | Global placement | Detailed placement |
|---|---:|---:|---:|
| WNS (ns) | -0.45 | -1.40 | -0.45 |
| TNS (ns) | -2.46 | -17.14 | -2.13 |
| Worst setup slack (ns) | -0.45 | -1.40 | -0.45 |
| Worst hold slack (ns) | 0.18 | 0.19 | 0.19 |
| Setup status | Violated | Violated | Violated |
| Hold status | MET | MET | MET |

### Worst Negative Slack

![WNS comparison](graphs/wns_comparison.png)

### Total Negative Slack

![TNS comparison](graphs/tns_comparison.png)

### Hold timing

![Hold slack comparison](graphs/hold_slack_comparison.png)

Global placement initially degraded the reported setup timing.
Subsequent resizer optimization and detailed placement improved
the reported total negative slack.

The magnitude of TNS decreased by approximately 87.57% between
global and detailed placement.

Setup timing remains violated at the 10 ns target clock period.
Final timing closure has not been achieved.

## 11. Standard-Cell Design Flow

```mermaid
flowchart TD
    A[Circuit Design] --> B[SPICE Simulation]
    B --> C[Layout Design]
    C --> D[DRC and LVS]
    D --> E[Parasitic Extraction]
    E --> F[Timing and Power Characterization]
    F --> G[Standard-Cell Library Models]
```

Standard-cell libraries contain predefined logic cells
such as inverters, buffers, NAND gates, NOR gates,
multiplexers and flip-flops.

| File format | Purpose |
|---|---|
| SPICE | Transistor-level description |
| Liberty | Timing and power characterization |
| LEF | Physical cell abstract |
| GDSII | Physical layout geometry |
| Verilog | Functional simulation |

## 12. CMOS Inverter Circuit Design

The SKY130 HD inverter `sky130_fd_sc_hd__inv_1` was
selected for library investigation.

A CMOS inverter uses a PMOS pull-up network and an
NMOS pull-down network.

| Input | PMOS | NMOS | Output |
|---|---|---|---|
| 0 | ON | OFF | 1 |
| 1 | OFF | ON | 0 |

## 13. Inverter Physical Area Verification

The inverter LEF definition specifies:

- Width: 1.380 um
- Height: 2.720 um

$$
A=1.380\times2.720=3.7536\,\mu m^2
$$

| Source | Cell area |
|---|---:|
| Calculated from LEF | 3.7536 um2 |
| Liberty model | 3.7536 um2 |
| Difference | 0% |

Both library representations agree exactly.

## 14. Liberty Characterization Analysis

The inverter was examined using the existing Liberty
characterization model at the typical process corner,
25 degrees Celsius and 1.80 V.

| Parameter | Value |
|---|---:|
| Cell area | 3.7536 um2 |
| Input capacitance | 2.302 fF |
| Rise capacitance | 2.390 fF |
| Fall capacitance | 2.214 fF |
| Maximum capacitance | 181.284 fF |
| Cell leakage power | 5.326682 pW |
| Timing sense | Negative unate |
| Logic function | NOT A |

The Liberty file provides 7 x 7 lookup tables for
rising and falling output propagation delays.

Each delay table contains 49 characterization points.

### Propagation delay curves

![Inverter delay curves](graphs/inverter_delay_curves.png)

### Timing lookup table heatmaps

![Inverter delay heatmaps](graphs/inverter_delay_heatmaps.png)

Propagation delays increase with capacitive loading.
For the corresponding tabulated conditions, output rise
delay is greater than output fall delay.

These values were extracted from an existing characterized
library rather than independently measured using SPICE.

## 15. Experimental Data and Reproducibility

The analysis graphs were generated using Python and Matplotlib.

```bash
python3 scripts/plot_results.py
```

- [Floorplan summary](graphs/floorplan_summary.csv)
- [Timing summary](graphs/timing_summary.csv)
- [Inverter characterization data](graphs/inverter_characterization.csv)
- [Plotting script](scripts/plot_results.py)
- [Experimental reports](reports/)
- [Physical design outputs](results/)
- [Configuration files](scripts/)

## 16. Troubleshooting

| Issue | Resolution |
|---|---|
| Magic cell could not be read | Corrected design name to picorv32a |
| Placement command not found | Switched from Magic or Bash to OpenLANE Tcl |
| Missing runtime variables | Created a fresh placement run |
| Existing run could not be resumed | Preserved existing output and used a new run tag |
| Container manifest not found | Entered the Docker environment |
| 65% configuration was not selected | Applied FP_CORE_UTIL as an interactive override |

## 17. Conclusion

Day 2 successfully demonstrated floorplanning, physical-cell
insertion, power distribution, standard-cell placement,
static timing analysis and standard-cell library investigation.

Increasing the target utilization from 50% to 65% reduced
the die area by 22.47% and core area by 22.86%.

The 50% utilization design completed global and detailed
placement. The final reported WNS was -0.45 ns, TNS was
-2.13 ns and worst hold slack was +0.19 ns.

The 65% case was evaluated at floorplan level only.
Its placement congestion and timing performance remain
unverified.

Clock tree synthesis, routing and physical signoff remain
for subsequent workshop stages.

## References

- [VLSI System Design](https://www.vlsisystemdesign.com/)
- [OpenLANE](https://github.com/The-OpenROAD-Project/OpenLane)
- [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD)
- [SkyWater PDK](https://github.com/google/skywater-pdk)
- [Magic VLSI](https://opencircuitdesign.com/magic/)

**Documented by S. Vidhya Shree**


## 18. Practical Screenshot Gallery

### 01 Openlane Configuration Directory

![01 Openlane Configuration Directory](screenshots/01_openlane_configuration_directory.png)

### 02 Floorplan Parameters

![02 Floorplan Parameters](screenshots/02_floorplan_parameters.png)

### 03 Picorv32A Floorplan Configuration

![03 Picorv32A Floorplan Configuration](screenshots/03_picorv32a_floorplan_configuration.png)

### 04 Floorplan Execution

![04 Floorplan Execution](screenshots/04_floorplan_execution.png)

### 05 Floorplan Generated Files

![05 Floorplan Generated Files](screenshots/05_floorplan_generated_files.png)

### 07 Floorplan Configuration Results

![07 Floorplan Configuration Results](screenshots/07_floorplan_configuration_results.png)

### 08 Tapcell Endcap Insertion

![08 Tapcell Endcap Insertion](screenshots/08_tapcell_endcap_insertion.png)

### 09 Magic Floorplan Full View

![09 Magic Floorplan Full View](screenshots/09_magic_floorplan_full_view.png)

### 12 Standard Cell Placement

![12 Standard Cell Placement](screenshots/12_standard_cell_placement.png)

### 13 Placement Generated Files

![13 Placement Generated Files](screenshots/13_placement_generated_files.png)

### 14 Global Placement Analysis

![14 Global Placement Analysis](screenshots/14_global_placement_analysis.png)

### 15 Detailed Placement Analysis

![15 Detailed Placement Analysis](screenshots/15_detailed_placement_analysis.png)

### 16 Magic Placement Full View

![16 Magic Placement Full View](screenshots/16_magic_placement_full_view.png)

### 17 Magic Placement Standard Cells

![17 Magic Placement Standard Cells](screenshots/17_magic_placement_standard_cells.png)

### 18 Placement Timing Comparison

![18 Placement Timing Comparison](screenshots/18_placement_timing_comparison.png)

### 19 Floorplan 65 Configuration

![19 Floorplan 65 Configuration](screenshots/19_floorplan_65_configuration.png)

### 20 Floorplan 65 Execution

![20 Floorplan 65 Execution](screenshots/20_floorplan_65_execution.png)

### 21 Floorplan Utilization Comparison

![21 Floorplan Utilization Comparison](screenshots/21_floorplan_utilization_comparison.png)

### 22 Magic Floorplan 65

![22 Magic Floorplan 65](screenshots/22_magic_floorplan_65.png)

### 23 Sky130 Inverter Library Files

![23 Sky130 Inverter Library Files](screenshots/23_sky130_inverter_library_files.png)

### 24 Standard Cell Library Models

![24 Standard Cell Library Models](screenshots/24_standard_cell_library_models.png)

### 25 Inverter Spice Circuit

![25 Inverter Spice Circuit](screenshots/25_inverter_spice_circuit.png)

### 26 Inverter Lef Definition

![26 Inverter Lef Definition](screenshots/26_inverter_lef_definition.png)

### 27 Inverter Liberty Characterization

![27 Inverter Liberty Characterization](screenshots/27_inverter_liberty_characterization.png)

### 28 Liberty Library Units

![28 Liberty Library Units](screenshots/28_liberty_library_units.png)

### 29 Inverter Delay Lookup Tables

![29 Inverter Delay Lookup Tables](screenshots/29_inverter_delay_lookup_tables.png)

### 30 Generated Day2 Graphs

![30 Generated Day2 Graphs](screenshots/30_generated_day2_graphs.png)

