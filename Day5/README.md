# Day 5 · Routing PicoRV32A and measuring post-route timing

[Workshop overview](../README.md) · [Day 4 timing and CTS](../Day4/README.md)

**OpenROAD completed detailed routing with zero reported violations after placement padding.** The padded run used 304 µm more wire and 311 more vias. At a 10 ns clock period, nominal setup slack was −1.65 ns. Timing closure remains open.

## Power grid and routing inputs

I used OpenLane 1.0.2 with SKY130A and the high-density standard cells. The Day 4 floorplan already contained the power grid. The floorplan check found all stripes connected on both VPWR (7,744 nodes, 1.8 V) and VGND (7,818 nodes, 0 V). OpenROAD used three modeled sources per net with default locations and a 140 µm pitch. This check establishes stripe connectivity only.

The baseline run used the Day 4 CTS database, the 10 ns constraint on clk and the custom inverter library. The design contained 379 instances of sky130_vsdinv. Global routing, antenna repair and filler insertion preceded detailed routing.

## Tracing the last spacing violation

The baseline router reduced 19,080 violations to one. The remaining li1 marker spanned (150.370, 333.530) to (150.505, 333.625) µm on nets `_13983_` and `_13984_`. At the routed orientations, the inverter output and the adjacent gate output had the following edges.

| Instance and pin | Computation in µm | X edge in µm |
|---|---|---:|
| `_20704_/Y` on sky130_vsdinv | 149.040 + 1.330 | 150.370 |
| `_20705_/X` on o2bb2a_1 | 150.420 + 0.085 | 150.505 |

The resulting 0.135 µm separation was 0.035 µm below the general 0.170 µm LI spacing rule. An isolated inverter check cannot reveal this interaction with a neighbouring cell.

I loaded the placement database in OpenROAD and applied one site of padding on each side of the inverter master before legalizing placement.

```tcl
set_placement_padding -masters sky130_vsdinv -left 1 -right 1
detailed_placement
check_placement -verbose
```

The inverter moved left from 149.040 to 148.580 µm. All 379 inverters remained in the padded placement. The neighbour changed orientation during CTS, so the final router report provides the evidence for the fix.

![Comparison of the original and padded routing results](graphs/padding.png)

## Clock tree and detailed routing

Both clock trees served 1,613 sinks with a depth of 3 to 4. The new tree needed nine additional buffers.

![Clock tree comparison](graphs/cts.png)

After an interruption, I restored the Step 10 fill database, DEF and netlist from `day5_padding_fix`, along with `7-global.guide` and `5-picorv32a.sdc`. I ran `detailed_routing` in `day5_drt_recovery`. The router reported zero violations and wrote an empty drt.drc file.

![Detailed routing convergence](graphs/convergence.png)

| Metric | Original | Padded |
|---|---:|---:|
| Detailed-routing violations | 1 | 0 |
| Wire length (µm) | 839,919 | 840,223 |
| Vias | 137,148 | 137,459 |

Metal 2 carried 317,227 µm of wire. The layer values and totals are quoted independently from the router log and differ slightly when summed.

![Wire length by layer](graphs/wire.png)
![Up-vias by lower layer](graphs/vias.png)

## SPEF extraction and static timing

I used `run_parasitics_sta` to extract interconnect resistance and capacitance and run timing checks. File sizes below are rounded.

![SPEF file sizes](graphs/spef.png)

| Analysis | Setup WNS (ns) | Setup TNS (ns) | Worst hold slack (ns) |
|---|---:|---:|---:|
| Single-corner nominal | −1.65 | −18.02 | +0.21 |
| Multi-corner, minimum RC | −12.23 | −1494.12 | −0.02 |
| Multi-corner, nominal RC | −12.71 | −1612.15 | −0.17 |
| Multi-corner, maximum RC | −13.17 | −1748.89 | −0.29 |

The single-corner run met hold timing. The multi-corner checks showed setup and hold violations at all three RC corners. Nominal RC specifies the extraction condition. The multi-corner run also evaluates multiple timing libraries, so its nominal RC row is a separate result.

![Single-corner setup slack](graphs/setup.png)
![Single-corner hold slack](graphs/hold.png)
![Multi-corner timing](graphs/corners.png)

## Verification limits

OpenSTA reported 41 unconstrained endpoints and black boxes for physical tap, filler and decap cells. The inverter timing model came from the workshop reference libraries. Independent characterization of the modified geometry remains outstanding. Magic displayed the merged LEF and routed DEF with automatic DRC disabled. Full-chip signoff DRC, LVS and timing closure remain unverified.

## Reproduce the plots

Run `python3 Day5/scripts/plot_day5.py` from the repository root with Matplotlib and NumPy installed. The script uses values transcribed from the workshop logs and produces nine figures and six [CSV tables](reports/). It does not rerun OpenLane.

## Lab screenshots

<details>
<summary>Power grid (7)</summary>

![01 day5 workspace](screenshots/01_day5_workspace.png)

![02 pdn generation](screenshots/02_pdn_generation.png)

![03 pdn connectivity](screenshots/03_pdn_connectivity.png)

![04 pdn configuration](screenshots/04_pdn_configuration.png)

![05 pdn specialnets](screenshots/05_pdn_specialnets.png)

![06 post cts verification](screenshots/06_post_cts_verification.png)

![07 routing commands](screenshots/07_routing_commands.png)

</details>

<details>
<summary>Baseline routing and spacing diagnosis (9)</summary>

![08 routing inputs](screenshots/08_routing_inputs.png)

![09 day5 openlane initialization](screenshots/09_day5_openlane_initialization.png)

![10 routing configuration](screenshots/10_routing_configuration.png)

![11 post cts netlist generation](screenshots/11_post_cts_netlist_generation.png)

![12 routing execution](screenshots/12_routing_execution.png)

![15 remaining drc violation](screenshots/15_remaining_drc_violation.png)

![16 drc affected nets](screenshots/16_drc_affected_nets.png)

![17 drc cell identification](screenshots/17_drc_cell_identification.png)

![18 drc pin geometry](screenshots/18_drc_pin_geometry.png)

</details>

<details>
<summary>Padding and CTS (7)</summary>

![19 placement padding investigation](screenshots/19_placement_padding_investigation.png)

![20 custom padding script](screenshots/20_custom_padding_script.png)

![21 padding experiment](screenshots/21_padding_experiment.png)

![22 padding before after comparison](screenshots/22_padding_before_after_comparison.png)

![23 corrected routing initialization](screenshots/23_corrected_routing_initialization.png)

![24 corrected cts execution](screenshots/24_corrected_cts_execution.png)

![25 corrected cts verification](screenshots/25_corrected_cts_verification.png)

</details>

<details>
<summary>Recovery and final routing (7)</summary>

![29 routing recovery checkpoint](screenshots/29_routing_recovery_checkpoint.png)

![30 recovery input files](screenshots/30_recovery_input_files.png)

![31 restored routing checkpoint](screenshots/31_restored_routing_checkpoint.png)

![32 timing constraints restored](screenshots/32_timing_constraints_restored.png)

![34 zero drc routing](screenshots/34_zero_drc_routing.png)

![35 final routing statistics](screenshots/35_final_routing_statistics.png)

![37 wirelength via statistics](screenshots/37_wirelength_via_statistics.png)

</details>

<details>
<summary>Extraction and timing (3)</summary>

![39 generated spef files](screenshots/39_generated_spef_files.png)

![40 spef verification](screenshots/40_spef_verification.png)

![42 final timing summary](screenshots/42_final_timing_summary.png)

</details>

<details>
<summary>Magic layout views (3)</summary>

![43 final routed layout](screenshots/43_final_routed_layout.png)

![44 routing metal layers](screenshots/44_routing_metal_layers.png)

![45 corrected inverter region](screenshots/45_corrected_inverter_region.png)

</details>
