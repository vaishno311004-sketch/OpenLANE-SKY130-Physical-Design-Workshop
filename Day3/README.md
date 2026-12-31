# Day 3 · SKY130 inverter layout and characterization

Magic 8.3 and ngspice 45.2 · SKY130A · TT · 27 °C · 1.8 V

The extracted inverter switches at **0.7956 V** with an average delay of **168.05 ps** at 10 fF external load. The output rise takes 3.31 times as long as the fall. This asymmetry is consistent with weaker effective pull-up drive at equal device widths.

## Layout and extraction

The [reference inverter](https://github.com/nickson-jose/vsdstdcelldesign) produced four diff/tap.2 error tiles. The NMOS and PMOS widths changed from 0.35 and 0.37 µm to 0.43 µm each. The layout also adjusts diffusion, poly and the N-well boundary. Both channel lengths remain 0.23 µm. Magic reported zero errors after correction.

[Original layout](layout/sky130_inv_original.mag) · [Revised layout](layout/sky130_inv_w043.mag) · [Extracted netlist](netlists/sky130_inv_w043.spice)

Both gates connect to A and both drains to Y. The NMOS source and body connect to VGND, the PMOS source and body to VPWR. Magic extracted six explicit capacitors. The testbench adds a separate output load. The waveform verifies inversion under the tested conditions. No LVS result is claimed.

## Electrical measurements

![Transient response](graphs/day3_transient.png)

Input edges take 100 ps and repeat every 4 ns. Delays use 0.9 V crossings on opposite edges. The first output rise and fall use the 0.36 V and 1.44 V thresholds.

![Timing](graphs/day3_timing.png)

The DC sweep runs from 0 to 1.8 V in 1 mV steps. Linear interpolation locates VM where A = Y and VIL and VIH where gain crosses −1. VOH = Y(VIL) and VOL = Y(VIH). NML = VIL − VOL and NMH = VOH − VIH.

![VTC](graphs/day3_vtc.png)
![Gain](graphs/day3_gain.png)
![Static noise margins](graphs/day3_noise.png)

| Metric | Value | Unit |
|---|---:|---|
| Rise (20–80%) | 276.038276 | ps |
| Fall (80–20%) | 83.283903 | ps |
| TPHL | 95.006688 | ps |
| TPLH | 241.089742 | ps |
| Average delay | 168.048215 | ps |
| VM | 0.795633 | V |
| VIL | 0.708456 | V |
| VIH | 0.852145 | V |
| VOH | 1.751551 | V |
| VOL | 0.050454 | V |
| NML | 0.658002 | V |
| NMH | 0.899406 | V |
| Input at minimum gain | 0.794000 | V |
| Minimum gain | -38.834306 | V/V |

[CSV measurements](reports/day3_metrics.csv) · [Transient bench](netlists/inverter_postlayout_tran.spice) · [DC bench](netlists/inverter_postlayout_vtc.spice)

## Design rule tests

These observations come from the Magic workshop console. The plotting script does not rerun DRC.

| Test | Initial check | After correction |
|---|---|---|
| Metal 3 spacing | 0.20 µm gap, two error tiles | 0.40 µm gap, zero |
| VIA2 | Contact area between Metal 2 and Metal 3 | Zero errors reported |
| Poly.9 | 0.30 µm gap triggered poly.9 and precision resistor checks | 0.60 µm gap, zero |
| Nwell.4 | Untapped well passed fast DRC and failed full DRC with one error | Added N+ tap, contact, local interconnect, via and Metal 1. Full DRC reported zero |

The N-well experiment tests contact geometry in an isolated cell. It does not establish a connection to a supply rail.

### Final challenge · Detecting a missed violation

Only the isolated test copy changed. The [rule diff](reports/technology_rule_difference.txt) records the met3.2 minimum changing from 300 to 150 nm. The same 0.20 µm gap passed with the relaxed threshold. Restoring 300 nm exposed two error tiles. The corrected 0.40 µm gap then passed full DRC.

![Metal 3 rule comparison](graphs/day3_drc.png)

[DRC test cells](drc_labs/) · [Raw transient data](graphs/postlayout_tran.dat) · [Raw sweep](graphs/postlayout_vtc.dat)

## Reproduce the analysis

From Day3, run `python3 scripts/day3_report.py` with NumPy and Matplotlib installed. The script reads the two exported data files. To repeat simulation, check the .lib paths against your local PDK, then run each testbench from netlists/ using ngspice. For Magic, export PDK_ROOT pointing to the directory containing sky130A before using its magicrc.

## Workshop screenshots

![pmos identification](screenshots/03_pmos_identification.png)

![parasitic extraction](screenshots/07_parasitic_extraction.png)

![extracted spice netlist](screenshots/08_extracted_spice_netlist.png)

![postlayout testbench](screenshots/09_postlayout_testbench.png)

![ngspice transient](screenshots/10_ngspice_transient.png)

![inverter waveform](screenshots/11_inverter_waveform.png)

![timing measurements](screenshots/12_timing_measurements.png)

![postlayout vtc](screenshots/13_postlayout_vtc.png)

![met3 spacing corrected](screenshots/17_met3_spacing_corrected.png)

![via2 contact generation](screenshots/18_via2_contact_generation.png)

![via2 drc verification](screenshots/19_via2_drc_verification.png)

![poly9 drc violation](screenshots/20_poly9_drc_violation.png)

![poly9 drc corrected](screenshots/21_poly9_drc_corrected.png)

![nwell full drc violation](screenshots/23_nwell_full_drc_violation.png)

![nwell drc corrected](screenshots/24_nwell_drc_corrected.png)

![incorrect technology rule](screenshots/25_incorrect_technology_rule.png)

![incorrect rule drc result](screenshots/26_incorrect_rule_drc_result.png)
