from pathlib import Path
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv
import re
import shutil

root = Path.home() / "OpenLANE_Workshop"
day = root / "Day4"
out = root / "Day4_ready/Day4"
runs = root / "OpenLane/designs/picorv32a_day4/runs"

for folder in ["graphs","reports","screenshots","scripts","lef","config","sta"]:
    (out/folder).mkdir(parents=True,exist_ok=True)

timing = [
    ["Synthesis",-0.35,-1.81,0.18],
    ["Initial placement",-1.37,-15.67,0.19],
    ["Global placement",-1.44,-17.09,0.19],
    ["Detailed placement",-0.35,-1.41,0.20],
    ["Original CTS",-0.43,-2.14,0.07],
    ["Larger buffers",-0.43,-2.14,0.07]
]

eco = [
    ["Baseline",0.4668,0.1743],
    ["ECO 1",0.3174,0.1743],
    ["ECO 2",0.3088,0.1743],
    ["ECO 3",0.1596,0.1743]
]

def savecsv(name,header,rows):
    with open(out/"reports"/name,"w",newline="") as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

savecsv("timing.csv",
        ["Stage","WNS_ns","TNS_ns","Hold_ns"],timing)

savecsv("eco.csv",
        ["Experiment","Setup_ns","Hold_ns"],eco)

savecsv("cts.csv",
        ["Configuration","Buffers","Sinks","Skew_ns","WNS_ns","TNS_ns","Hold_ns"],
        [["Original",213,1613,0.29,-0.43,-2.14,0.07],
         ["Larger",213,1613,0.29,-0.43,-2.14,0.07]])

def graph(name,title,labels,values,color):
    fig,ax=plt.subplots(figsize=(10,5))
    bars=ax.bar(labels,values,color=color,width=0.58)
    ax.axhline(0,color="black",linewidth=0.8)
    ax.set_title(title,fontsize=15,fontweight="bold",pad=18)
    ax.set_ylabel("Time (ns)")
    ax.grid(axis="y",alpha=0.2)
    ax.set_axisbelow(True)
    ax.bar_label(bars,fmt="%.4g",padding=4)
    ax.margins(y=0.25)
    plt.xticks(rotation=15,ha="right")
    plt.tight_layout()
    plt.savefig(out/"graphs"/name,dpi=200)
    plt.close()

labels=[r[0] for r in timing]

graph("day4_wns.png","Setup WNS Comparison",
      labels,[r[1] for r in timing],"#2563EB")

graph("day4_tns.png","Setup TNS Comparison",
      labels,[r[2] for r in timing],"#DC2626")

graph("day4_hold.png","Hold Slack Comparison",
      labels,[r[3] for r in timing],"#059669")

graph("day4_eco.png","Timing ECO - Setup Slack",
      [r[0] for r in eco],[r[1] for r in eco],"#7C3AED")

graph("day4_cts_skew.png","Clock Skew Comparison",
      ["Original CTS","Larger Buffers"],[0.29,0.29],"#0891B2")

def buffers(path):
    data=path.read_text(errors="replace")
    return dict(re.findall(
        r"(?m)^\s*-\s+(\S+)\s+sky130_fd_sc_hd__clkbuf_(\d+)\b",
        data))

placement=buffers(
    runs/"day4_complete/results/placement/picorv32a.def")

counts=[]

for run in ["day4_complete","day4_large_buffers"]:
    cells=buffers(runs/run/"results/cts/picorv32a.def")
    count=Counter(v for k,v in cells.items() if k not in placement)
    counts.append(count)
    print(run,dict(count))
    print("Additional clock buffers:",sum(count.values()))

sizes=sorted(set(counts[0])|set(counts[1]),key=int)

savecsv("buffer_mix.csv",
        ["Buffer","Original final DEF","Larger buffer DEF"],
        [["clkbuf_"+s,counts[0][s],counts[1][s]] for s in sizes])

for folder in ["lef","config","scripts"]:
    for f in (day/folder).glob("*"):
        if f.is_file() and f.suffix in [".lef",".json",".py",".tcl"]:
            shutil.copy2(f,out/folder/f.name)

for f in [day/"sta/pre_sta.conf",day/"sta/constraints/placement.sdc"]:
    if f.exists():
        shutil.copy2(f,out/"sta"/f.name)

shots=[]

for folder in [day/"screenshots",Path.home()/"Pictures/Screenshots"]:
    if folder.exists():
        for f in sorted(folder.iterdir()):
            if re.match(r"^(0[1-9]|[1-5]\d|6[01])_",f.name) and f.suffix.lower() in [".png",".webp",".jpg",".jpeg"]:
                if f.is_file():
                    name=f.name.replace("..",".")
                    dest=out/"screenshots"/name
                    if not dest.exists():
                        shutil.copy2(f,dest)
                    shots.append(name)

readme="""# Day 4 – Pre-layout Timing Analysis and Importance of a Good Clock Tree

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
"""

for r in timing:
    readme+=f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |\n"

readme+="""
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

"""

for name in sorted(set(shots)):
    title=Path(name).stem.replace("_"," ")
    readme+=f"\n### {title}\n\n![{title}](screenshots/{name})\n"

readme+="""
## Conclusion

The custom inverter was successfully incorporated into the synthesis and placement flow. The experiments demonstrated the importance of timing constraints, cell sizing, placement optimization and clock distribution in ASIC physical design.

## Author

**S. Vidhya Shree**

Electrical and Electronics Engineering

[GitHub Profile](https://github.com/vaishno311004-sketch)
"""

(out/"README.md").write_text(readme)

print("\n===== DAY 4 REPORT GENERATED =====")
print("Graphs:",len(list((out/"graphs").glob("*.png"))))
print("Screenshots:",len(set(shots)))
print("Reports:",len(list((out/"reports").glob("*.csv"))))
print("Output:",out)
