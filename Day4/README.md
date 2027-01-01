# Day 4 – Pre-layout Timing Analysis and Importance of a Good Clock Tree

## Objective

Integrate a custom SKY130 CMOS inverter into PicoRV32A, investigate timing violations, perform engineering change order experiments and evaluate clock tree synthesis.

## Tools

- OpenLane 1.0.2
- OpenROAD
- Magic VLSI
- OpenSTA 3.2.0
- SKY130A PDK
- Python and Matplotlib

## Custom Standard Cell Integration

| Parameter | Result |
|---|---:|
| Custom cell | sky130_vsdinv |
| Cell width | 1.38 µm |
| Cell height | 2.72 µm |
| Cell area | 3.7536 µm² |
| X pitch | 0.46 µm |
| Y pitch | 0.34 µm |
| Total standard cells | 16983 |
| Flip-flops | 1613 |
| Custom inverter instances | 379 |
| Clock period | 10 ns |
| Frequency | 100 MHz |

The workshop Liberty model was used for integration. Independent characterization of the modified transistor geometry remains necessary.

## Timing Analysis

| Stage | Setup WNS (ns) | Setup TNS (ns) | Hold slack (ns) |
|---|---:|---:|---:|
| Synthesis | -0.35 | -1.81 | 0.18 |
| Initial placement | -1.37 | -15.67 | 0.19 |
| Global placement | -1.44 | -17.09 | 0.19 |
| Detailed placement | -0.35 | -1.41 | 0.2 |
| Original CTS | -0.43 | -2.14 | 0.07 |
| Larger buffers | -0.43 | -2.14 | 0.07 |

![WNS](graphs/day4_wns.png)

![TNS](graphs/day4_tns.png)

![Hold](graphs/day4_hold.png)

## Timing ECO Experiments

Two OR4 gates were independently and jointly resized from strength 1 to strength 2.

| Experiment | Setup slack (ns) | Hold slack (ns) |
|---|---:|---:|
| Baseline | 0.4668 | 0.1743 |
| ECO 1 | 0.3174 | 0.1743 |
| ECO 2 | 0.3088 | 0.1743 |
| ECO 3 | 0.1596 | 0.1743 |

![ECO](graphs/day4_eco.png)

The original configuration provided the best standalone setup slack. These standalone results exclude placement-estimated interconnect parasitics.

## Clock Tree Synthesis

| Parameter | Original CTS | Larger buffers |
|---|---:|---:|
| Allowed buffer strengths | 8, 4, 2 | 8, 4 |
| Root buffer strength | 16 | 16 |
| Clock sinks | 1613 | 1613 |
| Clusters | 204 | 204 |
| Buffers inserted | 213 | 213 |
| Clock subnets | 213 | 213 |
| Clock tree depth | 3–4 | 3–4 |
| Clock skew | 0.29 ns | 0.29 ns |
| Setup WNS | -0.43 ns | -0.43 ns |
| Setup TNS | -2.14 ns | -2.14 ns |
| Hold slack | 0.07 ns | 0.07 ns |

![CTS](graphs/day4_cts_skew.png)

Removing the smallest eligible buffer produced no measurable change in the reported timing summary.

The original CTS measurements came from steps 15 and 16. A repeated CTS execution subsequently overwrote the original DEF.

## Debugging and Observations

- Restored missing effective clock constraints by executing synthesis and placement sequentially.
- Verified 379 custom inverter instances after placement.
- Observed 41 unconstrained endpoints requiring further review.
- Recorded Magic spacing and overlap markers in the imported LEF/DEF representation.
- Post-CTS setup timing remains violated.
- The timing tables and graphs use recorded workshop measurements.

## Reports

- [Timing results](reports/timing.csv)
- [ECO results](reports/eco.csv)
- [CTS results](reports/cts.csv)
- [Saved DEF buffer distribution](reports/buffer_mix.csv)

## Experimental Screenshots


### 01 inverter port verification

![01 inverter port verification](screenshots/01_inverter_port_verification.png)

### 02 sky130 routing tracks

![02 sky130 routing tracks](screenshots/02_sky130_routing_tracks.png)

### 03 inverter before grid

![03 inverter before grid](screenshots/03_inverter_before_grid.png)

### 04 inverter routing grid

![04 inverter routing grid](screenshots/04_inverter_routing_grid.png)

### 05 port and drc verification

![05 port and drc verification](screenshots/05_port_and_drc_verification.png)

### 06 custom inverter layout

![06 custom inverter layout](screenshots/06_custom_inverter_layout.png)

### 07 lef generation

![07 lef generation](screenshots/07_lef_generation.png)

### 08 generated lef verification

![08 generated lef verification](screenshots/08_generated_lef_verification.png)

### 09 sky130 timing libraries

![09 sky130 timing libraries](screenshots/09_sky130_timing_libraries.png)

### 10 custom inverter liberty

![10 custom inverter liberty](screenshots/10_custom_inverter_liberty.png)

### 11 day4 design setup

![11 day4 design setup](screenshots/11_day4_design_setup.png)

### 14 custom lef configuration

![14 custom lef configuration](screenshots/14_custom_lef_configuration.png)

### 15 synthesis library verification

![15 synthesis library verification](screenshots/15_synthesis_library_verification.png)

### 16 custom liberty generation

![16 custom liberty generation](screenshots/16_custom_liberty_generation.png)

### 17 liberty compatibility check

![17 liberty compatibility check](screenshots/17_liberty_compatibility_check.png)

### 19 new opensta validation

![19 new opensta validation](screenshots/19_new_opensta_validation.png)

### 20 custom cell integration files

![20 custom cell integration files](screenshots/20_custom_cell_integration_files.png)

### 21 custom timing library configuration

![21 custom timing library configuration](screenshots/21_custom_timing_library_configuration.png)

### 22 openlane custom design preparation

![22 openlane custom design preparation](screenshots/22_openlane_custom_design_preparation.png)

### 23 custom inverter synthesis

![23 custom inverter synthesis](screenshots/23_custom_inverter_synthesis.png)

### 24 custom inverter instance count

![24 custom inverter instance count](screenshots/24_custom_inverter_instance_count.png)

### 25 custom synthesis statistic

![25 custom synthesis statistic](screenshots/25_custom_synthesis_statistic.png)

### 26 pre layout timing results

![26 pre layout timing results](screenshots/26_pre_layout_timing_results.png)

### 27 synthesis netlist recovery

![27 synthesis netlist recovery](screenshots/27_synthesis_netlist_recovery.png)

### 28 custom inverter floorplanning

![28 custom inverter floorplanning](screenshots/28_custom_inverter_floorplanning.png)

### 29 floorplan dimensions and results

![29 floorplan dimensions and results](screenshots/29_floorplan_dimensions_and_results.png)

### 30 custom inverter floorplan verification

![30 custom inverter floorplan verification](screenshots/30_custom_inverter_floorplan_verification.png)

### 31 custom inverter placement

![31 custom inverter placement](screenshots/31_custom_inverter_placement.png)

### 32 placed custom inverter instances

![32 placed custom inverter instances](screenshots/32_placed_custom_inverter_instances.png)

### 33 picorv32a placement magic

![33 picorv32a placement magic](screenshots/33_picorv32a_placement_magic.png)

### 34 custom inverter location

![34 custom inverter location](screenshots/34_custom_inverter_location.png)

### 35 custom inverter expanded

![35 custom inverter expanded](screenshots/35_custom_inverter_expanded.png)

### 38 post placement timing analysis

![38 post placement timing analysis](screenshots/38_post_placement_timing_analysis.png)

### 39 missing clock constraints debug

![39 missing clock constraints debug](screenshots/39_missing_clock_constraints_debug.png)

### 40 complete flow synthesis verification

![40 complete flow synthesis verification](screenshots/40_complete_flow_synthesis_verification.png)

### 41 complete flow floorplan

![41 complete flow floorplan](screenshots/41_complete_flow_floorplan.png)

### 43 complete flow placement

![43 complete flow placement](screenshots/43_complete_flow_placement.png)

### 44 corrected post placement timing

![44 corrected post placement timing](screenshots/44_corrected_post_placement_timing.png)

### 45 critical setup path

![45 critical setup path](screenshots/45_critical_setup_path.png)

### 45 critical setup path\

![45 critical setup path\](screenshots/45b_critical_setup_path.png)

### 47 standalone sta setup

![47 standalone sta setup](screenshots/47_standalone_sta_setup.png)

### 50 critical path delay analysis

![50 critical path delay analysis](screenshots/50_critical_path_delay_analysis.png)

### 51 eco cell selection

![51 eco cell selection](screenshots/51_eco_cell_selection.png)

### 51 timing eco comparison

![51 timing eco comparison](screenshots/51_timing_eco_comparison.png)

### 52 cts configuration

![52 cts configuration](screenshots/52_cts_configuration.png)

### 54 original cts statistics

![54 original cts statistics](screenshots/54_original_cts_statistics.png)

### 55 original post cts timing

![55 original post cts timing](screenshots/55_original_post_cts_timing.png)

### 56 original cts baseline

![56 original cts baseline](screenshots/56_original_cts_baseline.png)

### 57 larger cts buffer configuration

![57 larger cts buffer configuration](screenshots/57_larger_cts_buffer_configuration.png)

### 58 larger buffer cts execution

![58 larger buffer cts execution](screenshots/58_larger_buffer_cts_execution.png)

### 60 larger buffer timing and skew

![60 larger buffer timing and skew](screenshots/60_larger_buffer_timing_and_skew.png)

### 61 clock buffer distribution

![61 clock buffer distribution](screenshots/61_clock_buffer_distribution.png)


## Actual Clock Buffer Distribution

| Buffer | Original Run Final DEF | Larger Buffer DEF |
|---|---:|---:|
| clkbuf_2 | 0 | 0 |
| clkbuf_4 | 0 | 0 |
| clkbuf_8 | 4 | 4 |
| clkbuf_16 | 209 | 209 |
| Total | 213 | 213 |

Both saved DEF files contain the same additional clock buffer distribution.
The absence of newly added clkbuf_2 instances is consistent with the
unchanged timing results observed after restricting the buffer list.

## Conclusion

The custom inverter was successfully incorporated into the synthesis and placement flow. The experiments demonstrated the importance of timing constraints, cell sizing, placement optimization and clock distribution in ASIC physical design.

## Author

**S. Vidhya Shree**

Electrical and Electronics Engineering

[GitHub Profile](https://github.com/vaishno311004-sketch)
