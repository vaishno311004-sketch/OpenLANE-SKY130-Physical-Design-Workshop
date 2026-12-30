# Day 1 – Inception of Open-Source EDA, OpenLANE and SKY130 PDK

## Overview

This experiment demonstrates the setup of an open-source ASIC design environment and the synthesis of the PicoRV32A RISC-V processor using OpenLANE, Yosys, OpenROAD and the SKY130 Process Design Kit.

## Objectives

- Understand the open-source RTL-to-GDSII design flow.
- Install and verify OpenLANE and the SKY130 PDK.
- Explore the OpenLANE directory structure.
- Prepare and synthesize the PicoRV32A processor.
- Analyse mapped standard-cell statistics.
- Calculate the flip-flop ratio.
- Perform post-synthesis static timing and power analysis.

## 1. Introduction to ASIC Physical Design

Application-Specific Integrated Circuits (ASICs) are integrated
circuits designed for a specific application.

OpenLANE automates multiple stages of ASIC implementation,
using open-source Electronic Design Automation (EDA) tools.

```mermaid
flowchart TD
    A[Verilog RTL] --> B[Logic Synthesis - Yosys]
    B --> C[Floorplanning]
    C --> D[Placement]
    D --> E[Clock Tree Synthesis]
    E --> F[Routing]
    F --> G[Physical Verification]
    G --> H[GDSII Layout]
    B --> I[Post-Synthesis STA]
```

The PicoRV32A experiment in Day 1 was completed up to
synthesis and post-synthesis STA. A separate SPM design
was used to verify the complete RTL-to-GDSII environment.

## 2. Software Environment

| Component | Version |
|---|---|
| Operating system | Ubuntu Linux |
| Docker | 29.1.3 |
| OpenLANE | 1.0.2 |
| Yosys | 0.30+48 |
| OpenROAD | 41a51eaf |
| PDK | SKY130A |
| Standard-cell library | sky130_fd_sc_hd |
| Python | 3.14 |
| Ciel | 2.6.1 |
| Matplotlib | 3.10.7 |

**OpenLANE commit:** `ff5509f65b17bfa4068d5336495ab1718987ff69`

**PDK revision:** `0fe599b2afb6708d281543108caf8310912f54af`

## 3. Docker Installation and Verification

Docker provides a reproducible environment for running
OpenLANE and its compatible EDA tools.

```bash
docker --version
docker info --format '{{.ServerVersion}}'
docker run --rm hello-world
```

### Docker version

![Docker version](screenshots/01_docker_version.png)

### Docker verification

![Docker verification](screenshots/02_docker_hello_world.png)

## 4. SKY130 PDK

A Process Design Kit provides technology-specific information
required for circuit design, simulation and physical implementation.

Important PDK files include:

| File type | Purpose |
|---|---|
| Liberty | Timing and power characterization |
| LEF | Physical abstracts of standard cells |
| GDSII | Physical layout geometry |
| Verilog | Digital simulation models |
| SPICE | Transistor-level circuit models |
| Technology LEF | Technology and routing layer information |

### Existing PDK installation

![SKY130 PDK](screenshots/03_sky130_pdk.png)

### Standard-cell library verification

![SKY130 libraries](screenshots/07_sky130_library_verification.png)

## 5. OpenLANE Installation

The traditional Tcl-based OpenLANE 1 flow was selected
for compatibility with the workshop exercises.

```bash
git clone --depth 1 --branch 1.0.2 \
https://github.com/The-OpenROAD-Project/OpenLane.git

cd OpenLane
make pull-openlane

export PDK_ROOT="$HOME/.ciel"
export PDK=sky130A

make pdk
make test
```

### Repository verification

![OpenLANE repository](screenshots/04_openlane_clone.png)

### Directory structure

![OpenLANE directory](screenshots/05_openlane_directory.png)

### Prerequisites

![Prerequisites](screenshots/08_openlane_prerequisites.png)

### Docker image

![OpenLANE Docker image](screenshots/09_openlane_docker_image.png)

### Compatible PDK installation

![PDK installation](screenshots/10_openlane_pdk_setup.png)

## 6. RTL-to-GDSII Environment Verification

The built-in SPM design was used to test the complete
OpenLANE environment.

```bash
make test
```

The flow generated GDSII and reported `Basic test passed`.

This confirms the functionality of the installed environment,
although fanout and other warnings were reported.

![SPM flow test](screenshots/11_openlane_environment_test.png)

![SPM generated results](screenshots/12_spm_generated_results.webp)

## 7. Exploring OpenLANE Interactive Mode

```bash
make mount
```

Inside the Docker container:

```bash
yosys -V
openroad -version
./flow.tcl -interactive
```

At the Tcl prompt:

```tcl
package require openlane
```

### Tool versions

![Tool versions](screenshots/13_openlane_tool_versions.webp)

### Interactive mode

![Interactive mode](screenshots/14_openlane_interactive_mode.png)

## 8. PicoRV32A RISC-V Processor

PicoRV32 is a compact RISC-V processor implementation.
The original PicoRV32A workshop design was retrieved
from the OpenLANE rc2 release.

```bash
git clone --depth 1 --branch rc2 \
https://github.com/The-OpenROAD-Project/OpenLane.git \
OpenLane_rc2_reference
```

The original design was copied into the working OpenLANE
1.0.2 installation.

![Original design](screenshots/06_picorv32a_design.webp)

![Design import](screenshots/15_picorv32a_design_import.webp)

The original Verilog source is available in
[rtl/picorv32a.v](rtl/picorv32a.v).

The original design configurations are preserved under
[scripts/original_config](scripts/original_config).

## 9. Configuration Adaptation

The older Tcl configuration was adapted to JSON for
OpenLANE 1.0.2.

The original main configuration and SDC specified 5 ns,
while the SKY130 HD configuration overrode the clock
period to 10 ns.

A consistent 10 ns clock period and the flow-generated
timing constraints were selected for this experiment.

| Parameter | Value |
|---|---|
| Design | picorv32a |
| Clock port | clk |
| Clock period | 10 ns |
| Target frequency | 100 MHz |
| Core utilization setting | 50% |
| Placement density setting | 60% |
| Synthesis strategy | AREA 2 |
| Maximum fanout constraint | 6 |

The placement and utilization values are configuration
settings, not measured physical implementation results.

![Configuration](screenshots/16_picorv32a_configuration.webp)

[View the adapted configuration](scripts/config.json)

## 10. Design Preparation

```tcl
prep -design picorv32a -tag day1_synthesis
```

The preparation stage loads the design configuration,
technology library and required LEF files and creates
the run directory.

![Design preparation](screenshots/17_picorv32a_design_preparation.webp)

## 11. Logic Synthesis

```tcl
run_synthesis
```

Yosys performs RTL elaboration, logic optimization and
technology mapping to SKY130 HD standard cells.

OpenLANE also performs single-corner post-synthesis
static timing analysis.

![Synthesis](screenshots/18_picorv32a_synthesis.webp)

## 12. Final Synthesis Statistics

| Parameter | Result |
|---|---:|
| Number of wires | 16,703 |
| Number of wire bits | 17,085 |
| Number of public wires | 1,475 |
| Public wire bits | 1,857 |
| Remaining memories | 0 |
| Remaining RTL processes | 0 |
| Total standard cells | 16,983 |
| D flip-flops | 1,613 |
| Flip-flop type | dfxtp_2 |
| Buffers | 3,252 |
| Multiplexers | 1,462 |
| Synthesized cell area | 161,239.641600 µm² |
| Synthesized cell area | 0.161240 mm² |

The synthesized cell area represents the sum of mapped
standard-cell areas, not the final physical die area.

![Yosys statistics](screenshots/19_yosys_cell_statistics.webp)

[Complete synthesis statistics](reports/synthesis/1-synthesis.AREA_2.stat.rpt)

## 13. Flip-Flop Ratio Calculation

The flip-flop ratio represents the proportion of mapped
standard cells that are flip-flops.

$$
\text{Flip-flop ratio}=\frac{\text{Number of flip-flops}}{\text{Total cells}}
$$

$$
\frac{1613}{16983}\approx0.094977
$$

$$
\text{Flip-flop percentage}\approx9.50\%
$$

### Comparison with workshop reference

| Parameter | Instructor (rc2) | This experiment (1.0.2) |
|---|---:|---:|
| Total cells | 17,323 | 16,983 |
| Flip-flop type | dfxtp_4 | dfxtp_2 |
| Flip-flops | 1,634 | 1,613 |
| Flip-flop percentage | 9.43% | 9.50% |

Differences in synthesis tool versions, library revisions
and configurations may explain the variation. This is not
a controlled comparison of implementation quality.

![Flip-flop calculation](screenshots/20_flip_flop_ratio.webp)

## 14. Graphical Analysis

### Total cell count comparison

![Cell count comparison](graphs/cell_count_comparison.png)

### Flip-flop count comparison

![Flip-flop count](graphs/flip_flop_comparison.png)

### Flip-flop percentage comparison

![Flip-flop percentage](graphs/flip_flop_percentage.png)

### Functional cell distribution

![Cell distribution](graphs/cell_distribution.png)

### Standard-cell utilization

![Standard-cell utilization](graphs/standard_cell_utilization.png)

Graphs were generated directly from the synthesis statistics
report using Python and Matplotlib.

```bash
python3 scripts/plot_results.py
```

![Generated graphs](screenshots/21_generated_analysis_graphs.webp)

- [Synthesis summary CSV](graphs/synthesis_summary.csv)
- [Standard-cell counts CSV](graphs/standard_cell_counts.csv)
- [Python plotting script](scripts/plot_results.py)

## 15. Post-Synthesis Static Timing Analysis

Static Timing Analysis (STA) verifies timing constraints
without requiring input simulation vectors.

- **Setup slack:** Timing margin before the capture clock edge.
- **Hold slack:** Timing margin associated with the minimum
  data arrival requirement.
- **WNS:** Worst Negative Slack.
- **TNS:** Sum of negative endpoint slacks reported by the analyser.

### Measured timing results

| Parameter | Result | Status |
|---|---:|---|
| Clock period | 10 ns | Configured |
| Target frequency | 100 MHz | Target |
| WNS | -0.45 ns | Violated |
| TNS | -2.46 ns | Violated |
| Worst setup slack | -0.45 ns | Violated |
| Worst hold slack | +0.18 ns | Met |

The setup timing target has not yet been achieved.
The reported hold slack is positive.

These results are from single-corner post-synthesis
analysis and do not establish final post-routing timing closure.

![Post-synthesis STA](screenshots/22_post_synthesis_sta.png)

[Complete STA report](reports/2-sta.log)

## 16. Post-Synthesis Power Analysis

| Power component | Estimated value |
|---|---:|
| Internal power | 43.2 mW |
| Switching power | 28.3 mW |
| Leakage power | 61.3 nW |
| Total power | 71.4 mW |
| Sequential power | 10.9 mW |
| Combinational power | 60.6 mW |

Internal power accounts for approximately 60.4% and
switching power accounts for approximately 39.6%
of the reported total power.

Minor differences in summed values arise from report rounding.

These values are pre-layout estimates and depend on
timing, library and switching activity assumptions.

![Power analysis](screenshots/23_post_synthesis_power.webp)

## 17. Troubleshooting

| Issue | Resolution |
|---|---|
| Docker permission denied | Configured Docker group membership and activated the session |
| Missing newgrp command | Installed util-linux-extra |
| PDK download timeout | Retried Ciel PDK installation |
| PicoRV32A design not found | Imported design from OpenLANE rc2 |
| Legacy configuration compatibility | Adapted Tcl configuration to JSON |
| Accidental entry into OpenROAD console | Returned to OpenLANE interactive mode |

## 18. Repository Structure

```text
Day1/
├── README.md
├── graphs/
├── reports/
│   ├── 1-synthesis.log
│   ├── 2-sta.log
│   └── synthesis/
├── results/
│   └── synthesis/
│       ├── picorv32a.v
│       └── picorv32a.sdf
├── rtl/
│   └── picorv32a.v
├── screenshots/
└── scripts/
    ├── config.json
    ├── original_config/
    └── plot_results.py
```

## 19. Conclusion

The OpenLANE 1.0.2 environment and compatible SKY130 PDK
were successfully configured and verified using the SPM design.

The PicoRV32A RISC-V processor was successfully synthesized
into 16,983 mapped standard cells, including 1,613
D flip-flops, corresponding to a flip-flop percentage of 9.50%.

Post-synthesis timing analysis reported a worst setup slack
of -0.45 ns and a worst hold slack of +0.18 ns.
The estimated total power was 71.4 mW.

Further physical implementation and timing optimization
are required before claiming timing closure or tapeout readiness.

## References and Acknowledgements

- [VLSI System Design](https://www.vlsisystemdesign.com/)
- [OpenLANE](https://github.com/The-OpenROAD-Project/OpenLane)
- [OpenLANE rc2 reference](https://github.com/The-OpenROAD-Project/OpenLane/tree/rc2)
- [PicoRV32](https://github.com/YosysHQ/picorv32)
- [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD)
- [Yosys](https://github.com/YosysHQ/yosys)
- [SkyWater PDK](https://github.com/google/skywater-pdk)

Upstream RTL and configuration files retain their original
copyright and license notices.

**Documented by S. Vidhya Shree**

