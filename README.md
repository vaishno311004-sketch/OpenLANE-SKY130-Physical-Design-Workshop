# OpenLANE SKY130 Physical Design Workshop

Hands-on ASIC physical design using open-source Electronic Design Automation (EDA) tools and the SkyWater 130 nm Process Design Kit (PDK).

This repository documents my practical learning journey through the RTL-to-GDSII design flow, including synthesis, floorplanning, placement, transistor-level simulation, standard-cell design and physical verification.

## Workshop Progress

| Day | Topic | Status |
|---|---|---|
| [Day 1](Day1/README.md) | Open-source EDA, OpenLANE, SKY130 and PicoRV32A synthesis | ✅ Completed |
| [Day 2](Day2/README.md) | Floorplanning, placement, STA and standard-cell characterization | ✅ Completed |
| [Day 3](Day3/README.md) | Custom CMOS inverter layout, ngspice characterization and DRC verification | ✅ Completed |
| [Day 4](Day4/README.md) | Custom cell integration, OpenSTA, timing ECO and clock tree synthesis | ✅ Completed |
| [Day 5](Day5/README.md) | Routing, placement padding, SPEF and post-route STA | ✅ Completed |
| [sky130_vidyashree_inv](sky130_vidyashree_inv/README.md) | Additional inverter · Wn / Wp = 0.64 / 0.80 µm | ✅ Cell DRC and characterization |

## Tools and Technologies

| Tool | Application |
|---|---|
| OpenLANE | RTL-to-GDSII automation |
| Yosys | Logic synthesis |
| OpenROAD | Physical design implementation |
| OpenSTA | Static timing analysis |
| Magic VLSI | Layout design, extraction and DRC |
| Ngspice | Transistor-level circuit simulation |
| SKY130A PDK | Process technology and device models |
| Python | Data analysis and visualization |
| Docker | Reproducible design environment |

## Day 1 – Synthesis and ASIC Design Flow

### Key Results

| Parameter | Result |
|---|---:|
| Total standard cells | 16,983 |
| Flip-flops | 1,613 |
| Flip-flop percentage | 9.50% |
| Synthesized cell area | 0.161240 mm² |
| Clock period | 10 ns |
| WNS | -0.45 ns |
| TNS | -2.46 ns |
| Hold slack | +0.18 ns |
| Estimated power | 71.4 mW |

![Synthesis analysis](Day1/graphs/standard_cell_utilization.png)

[View complete Day 1 documentation](Day1/README.md)

---

## Day 2 – Floorplanning and Placement

### Experiments Performed

- Floorplanning at different core utilization values
- Core and die area analysis
- Standard-cell placement
- Placement visualization using Magic
- Static timing analysis
- Standard-cell library characterization

### Key Results

| Parameter | Result |
|---|---:|
| Core utilization experiments | 50% and 65% |
| Placement utilization setting | 50% |
| Clock period | 10 ns |
| Setup WNS | -0.45 ns |
| Setup TNS | -2.13 ns |
| Hold slack | +0.19 ns |

The timing analysis showed an improvement in total negative slack compared with Day 1. Setup timing violations remained for further optimization.

[View complete Day 2 documentation](Day2/README.md)

---

## Day 3 – Custom Standard Cell Design and Characterization

### Experiments Performed

- CMOS inverter layout visualization using Magic
- NMOS and PMOS geometry analysis
- Transistor width violation correction
- Parasitic extraction
- Post-layout SPICE netlist generation
- Transient and DC simulations
- Propagation delay characterization
- Voltage transfer characteristic analysis
- Noise margin calculation
- SKY130 technology file investigation
- Metal 3, VIA2, Poly.9 and Nwell.4 verification
- Incorrect design rule identification and restoration

### CMOS Inverter Specifications

| Parameter | Value |
|---|---:|
| Technology | SKY130A |
| Supply voltage | 1.8 V |
| Process corner | TT |
| Temperature | 27°C |
| NMOS width | 0.43 µm |
| PMOS width | 0.43 µm |
| Channel length | 0.23 µm |
| External load capacitance | 10 fF |

### Post-Layout Timing Results

| Parameter | Measured Value |
|---|---:|
| Rise time | 276.038 ps |
| Fall time | 83.284 ps |
| High-to-low propagation delay | 95.007 ps |
| Low-to-high propagation delay | 241.090 ps |
| Average propagation delay | 168.048 ps |

### Transient Response

![Transient waveform](Day3/graphs/day3_transient.png)

### Timing Characterization

![Timing characterization](Day3/graphs/day3_timing.png)

### DC Characterization Results

| Parameter | Measured Value |
|---|---:|
| Switching threshold (VM) | 0.795633 V |
| VIL | 0.708456 V |
| VIH | 0.852145 V |
| VOH | 1.751551 V |
| VOL | 0.050454 V |
| Low noise margin | 0.658002 V |
| High noise margin | 0.899406 V |
| Minimum voltage gain | -38.8343 V/V |

### Voltage Transfer Characteristics

![Voltage transfer characteristics](Day3/graphs/day3_vtc.png)

### Voltage Gain

![Voltage gain](Day3/graphs/day3_gain.png)

### Noise Margin Analysis

![Noise margin analysis](Day3/graphs/day3_noise.png)

### Design Rule Checking Results

| Experiment | Initial Condition | Final Result |
|---|---|---|
| CMOS inverter | 4 DRC errors | 0 errors |
| Metal 3 spacing | 2 DRC errors | 0 errors |
| VIA2 contact verification | Contact generation | 0 errors |
| Poly.9 spacing | Multiple violations | 0 errors |
| Nwell.4 tap verification | 1 full DRC error | 0 errors |

### Technology File Challenge

An isolated copy of the SKY130A technology file was deliberately modified to reduce the Metal 3 minimum spacing requirement from 0.30 µm to 0.15 µm.

The experiment demonstrated how an incorrect technology rule can allow an invalid layout to pass DRC.

| Minimum Rule | Actual Spacing | DRC Errors |
|---|---|---:|
| 0.15 µm | 0.20 µm | 0 |
| 0.30 µm | 0.20 µm | 2 |
| 0.30 µm | 0.40 µm | 0 |

![DRC comparison](Day3/graphs/day3_drc.png)

The original installed PDK was preserved throughout the experiment.

[View complete Day 3 documentation](Day3/README.md)

---


## Day 4 – Pre-layout Timing Analysis and Clock Tree Synthesis

### Experiments Performed

- Routing grid alignment and standard-cell pin verification
- Custom CMOS inverter LEF generation
- Liberty timing library preparation
- Custom inverter integration into PicoRV32A
- Logic synthesis, floorplanning and placement
- Static timing analysis using OpenSTA
- Critical path identification
- Timing Engineering Change Order (ECO)
- Clock Tree Synthesis (CTS)
- Post-CTS setup and hold timing analysis
- Impact of larger clock buffers on timing

### Custom Inverter Integration

| Parameter | Result |
|---|---:|
| Technology | SKY130A |
| OpenLane version | 1.0.2 |
| Custom cell | sky130_vsdinv |
| Total standard cells | 16,983 |
| Flip-flops | 1,613 |
| Custom inverter instances | 379 |
| Custom inverter retention after placement | 100% |
| Synthesized area | 0.161240 mm² |
| Clock period | 10 ns |
| Target frequency | 100 MHz |

### Timing Analysis Results

| Design Stage | Setup WNS (ns) | Setup TNS (ns) | Hold Slack (ns) |
|---|---:|---:|---:|
| Synthesis | -0.35 | -1.81 | +0.18 |
| Initial global placement | -1.37 | -15.67 | +0.19 |
| Global placement | -1.44 | -17.09 | +0.19 |
| Detailed placement | -0.35 | -1.41 | +0.20 |
| Original CTS | -0.43 | -2.14 | +0.07 |
| Larger CTS buffers | -0.43 | -2.14 | +0.07 |

### Worst Negative Slack Analysis

![Day 4 WNS](Day4/graphs/day4_wns.png)

### Total Negative Slack Analysis

![Day 4 TNS](Day4/graphs/day4_tns.png)

### Hold Timing Analysis

![Day 4 Hold](Day4/graphs/day4_hold.png)

### Timing ECO Experiments

Standalone timing analysis was performed using OpenSTA 3.2.0.
Two OR4 gates on the critical path were resized individually and
jointly to evaluate the influence of drive strength on timing.

| Experiment | Setup Slack (ns) | Hold Slack (ns) | Setup Change (ps) |
|---|---:|---:|---:|
| Baseline | 0.4668 | 0.1743 | 0.00 |
| ECO 1 | 0.3174 | 0.1743 | -149.40 |
| ECO 2 | 0.3088 | 0.1743 | -158.00 |
| ECO 3 | 0.1596 | 0.1743 | -307.20 |

![Timing ECO](Day4/graphs/day4_eco.png)

The original configuration provided the best standalone setup slack.
These experiments demonstrated that increasing cell drive strength
does not guarantee improved timing.

The standalone analysis excluded placement-estimated interconnect
parasitics and was evaluated separately from the OpenLane timing results.

### Clock Tree Synthesis Results

| Parameter | Original CTS | Larger Buffer CTS |
|---|---:|---:|
| Allowed buffer strengths | 8, 4, 2 | 8, 4 |
| Root buffer strength | 16 | 16 |
| Clock sinks | 1,613 | 1,613 |
| Clock clusters | 204 | 204 |
| Clock buffers inserted | 213 | 213 |
| Clock subnets | 213 | 213 |
| Clock tree depth | 3–4 | 3–4 |
| Clock skew | 0.29 ns | 0.29 ns |
| Setup WNS | -0.43 ns | -0.43 ns |
| Hold slack | +0.07 ns | +0.07 ns |

![Clock Skew Comparison](Day4/graphs/day4_cts_skew.png)

### Key Engineering Observations

- Successfully integrated 379 custom inverter instances.
- Reduced setup WNS violation magnitude by 75.69% between global and detailed placement.
- Reduced setup TNS violation magnitude by 91.75% during the same stages.
- Maintained positive worst hold slack throughout the measured stages.
- Investigated and resolved missing effective clock constraints.
- Demonstrated the influence of cell sizing on timing performance.
- Observed identical reported timing after restricting CTS buffer strengths.
- Identified 41 unconstrained endpoints requiring further investigation.
- Post-CTS setup timing closure remains outstanding.

The custom inverter integration used the workshop reference Liberty
model. Independent timing characterization of the modified transistor
geometry remains necessary.

[View complete Day 4 documentation](Day4/README.md)

---

## Day 5 — Routing and post-route timing

[Day 5 report and screenshots](Day5/README.md)

One site of padding on each side of the custom inverter helped resolve the remaining li1 spacing violation. Detailed routing finished with zero reported violations, 840,223 µm of wire and 137,459 vias. Nominal setup slack was −1.65 ns and hold slack was +0.21 ns. Multi-corner timing violations remain open.

![Detailed routing convergence](Day5/graphs/convergence.png)

## Repository Structure

```text
OpenLANE-SKY130-Physical-Design-Workshop/
├── Day1/
├── Day2/
├── Day3/
│   ├── drc_labs/
│   ├── graphs/
│   ├── layout/
│   ├── netlists/
│   ├── reports/
│   ├── screenshots/
│   ├── scripts/
│   ├── Day5/
└── README.md
├── Day4/
│   ├── config/
│   ├── graphs/
│   ├── lef/
│   ├── reports/
│   ├── screenshots/
│   ├── scripts/
│   ├── sta/
│   └── README.md
└── README.md
```

## Key Learning Outcomes

- RTL-to-GDSII physical design methodology
- Logic synthesis and static timing analysis
- Floorplanning and placement optimization
- CMOS inverter design and characterization
- Post-layout parasitic extraction
- Propagation delay and noise margin analysis
- Design rule checking and technology file verification
- Custom standard-cell integration into OpenLane
- Static timing analysis using OpenSTA
- Critical path analysis and timing ECO
- Clock tree synthesis and clock skew analysis
- Post-CTS setup and hold timing verification

## References and Acknowledgements

- [VLSI System Design](https://www.vlsisystemdesign.com/)
- [OpenLANE](https://github.com/The-OpenROAD-Project/OpenLane)
- [SkyWater PDK](https://github.com/google/skywater-pdk)
- [Magic VLSI](http://opencircuitdesign.com/magic/)
- [Ngspice](https://ngspice.sourceforge.io/)
- [Reference Standard Cell Design](https://github.com/nickson-jose/vsdstdcelldesign)

## Author

**S. Vidhya Shree**

Electrical and Electronics Engineering

[GitHub Profile](https://github.com/vaishno311004-sketch)
