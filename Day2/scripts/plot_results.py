from pathlib import Path
import csv
import re
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent.parent
graphs = root / "graphs"
graphs.mkdir(exist_ok=True)

floorplans = []

for util in (50, 65):
    folder = root / f"reports/floorplan_{util}"
    text = (folder / "3-initial_fp.log").read_text()
    tap = (folder / "5-tap.log").read_text()

    def dimensions(region):
        match = re.search(
            rf"Floorplanned on a {region} area of ([\d. ]+)",
            text
        )
        x1, y1, x2, y2 = map(float, match.group(1).split())
        return x2-x1, y2-y1

    dw, dh = dimensions("die")
    cw, ch = dimensions("core")

    floorplans.append([
        util, dw, dh, dw*dh, cw, ch, cw*ch,
        int(re.search(r"Inserted (\d+) tapcells", tap).group(1)),
        int(re.search(r"Inserted (\d+) endcaps", tap).group(1))
    ])

with open(graphs / "floorplan_summary.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Target utilization (%)", "Die width (um)",
        "Die height (um)", "Die area (um2)",
        "Core width (um)", "Core height (um)",
        "Core area (um2)", "Tapcells", "Endcaps"
    ])
    writer.writerows(floorplans)

plt.rcParams.update({
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False
})

def save(name):
    plt.tight_layout()
    plt.savefig(graphs / name, dpi=250, bbox_inches="tight")
    plt.close()

def compare(vals, title, ylabel, filename):
    plt.figure(figsize=(8, 5))
    bars = plt.bar(
        ["50% utilization", "65% utilization"],
        vals,
        color=["#2563eb", "#16a34a"],
        width=0.5
    )
    plt.bar_label(bars, fmt="%.2f", padding=5)
    plt.title(title, fontweight="bold")
    plt.ylabel(ylabel)
    plt.ylim(0, max(vals)*1.18)
    plt.grid(axis="y", alpha=0.2)
    save(filename)

compare(
    [x[3] for x in floorplans],
    "PicoRV32A Die Area Comparison",
    "Area (um²)",
    "die_area_comparison.png"
)

compare(
    [x[6] for x in floorplans],
    "PicoRV32A Core Area Comparison",
    "Area (um²)",
    "core_area_comparison.png"
)

x = np.arange(2)

plt.figure(figsize=(8, 5))
b1 = plt.bar(x-.18, [r[7] for r in floorplans],
             .36, label="Tap cells", color="#2563eb")
b2 = plt.bar(x+.18, [r[8] for r in floorplans],
             .36, label="Endcaps", color="#16a34a")
plt.bar_label(b1, padding=3)
plt.bar_label(b2, padding=3)
plt.xticks(x, ["50%", "65%"])
plt.ylabel("Number of cells")
plt.xlabel("Target core utilization")
plt.title("Physical Cell Comparison", fontweight="bold")
plt.ylim(0, max(r[7] for r in floorplans)*1.18)
plt.legend()
save("physical_cell_comparison.png")

stages = [
    "Synthesis",
    "Global placement",
    "Detailed placement"
]

filenames = [
    "2-sta.log",
    "8-gpl_sta.log",
    "11-dpl_sta.log"
]

timing = []

for stage, name in zip(stages, filenames):
    text = (root / "reports/placement_50" / name).read_text()

    wns = float(re.findall(r"^wns\s+(-?[\d.]+)",
                           text, re.M)[-1])
    tns = float(re.findall(r"^tns\s+(-?[\d.]+)",
                           text, re.M)[-1])
    slacks = re.findall(r"^worst slack\s+(-?[\d.]+)",
                        text, re.M)

    timing.append([stage, wns, tns,
                   float(slacks[-2]), float(slacks[-1])])

with open(graphs / "timing_summary.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Stage", "WNS (ns)", "TNS (ns)",
        "Setup slack (ns)", "Hold slack (ns)"
    ])
    writer.writerows(timing)

for index, metric in [(1, "WNS"), (2, "TNS"), (4, "Hold slack")]:
    vals = [r[index] for r in timing]

    plt.figure(figsize=(9, 5))
    bars = plt.bar(stages, vals,
                   color=["#94a3b8", "#2563eb", "#16a34a"])
    plt.bar_label(bars, fmt="%.2f", padding=3)
    plt.axhline(0, color="black", linewidth=.8)
    plt.ylabel("Time (ns)")
    plt.title(f"{metric} Across Placement Stages",
              fontweight="bold")
    plt.margins(y=.15)
    save(metric.lower().replace(" ", "_") + "_comparison.png")

lib = (
    root / "reports/characterization/inverter_tt_025C_1v80.txt"
).read_text()

def lookup(name):
    section = re.search(
        rf"\b{name}\s*\([^)]*\)\s*\{{(.*?)\}}",
        lib, re.S
    ).group(1)

    def index(key):
        line = re.search(rf'{key}\s*\("([^"]+)"', section)
        return np.array([float(v) for v in line.group(1).split(",")])

    values = re.search(r"values\s*\((.*?)\);", section, re.S)
    rows = re.findall(r'"([^"]+)"', values.group(1))

    table = np.array([
        [float(v) for v in row.split(",")] for row in rows
    ])

    return index("index_1"), index("index_2"), table

slew, load, rise = lookup("cell_rise")
_, _, fall = lookup("cell_fall")

assert rise.shape == fall.shape == (7, 7)

plt.figure(figsize=(9, 5))

for i in [0, 3, 6]:
    plt.plot(load*1000, rise[i]*1000, "o-",
             label=f"Rise, slew={slew[i]:.3f} ns")
    plt.plot(load*1000, fall[i]*1000, "s--",
             label=f"Fall, slew={slew[i]:.3f} ns")

plt.xlabel("Output capacitance (fF)")
plt.ylabel("Propagation delay (ps)")
plt.title("SKY130 inv_1 Propagation Delay")
plt.legend(fontsize=8)
plt.grid(alpha=.2)
save("inverter_delay_curves.png")

fig, axes = plt.subplots(1, 2, figsize=(13, 5))

for ax, data, title in zip(
    axes, [rise, fall], ["Rise delay", "Fall delay"]
):
    im = ax.imshow(
        data*1000, aspect="auto", cmap="viridis",
        vmin=0, vmax=max(rise.max(), fall.max())*1000
    )

    ax.set_xticks(range(7), [f"{v*1000:.2f}" for v in load],
                  rotation=45)
    ax.set_yticks(range(7), [f"{v:.3f}" for v in slew])
    ax.set_xlabel("Output load (fF)")
    ax.set_ylabel("Input slew (ns)")
    ax.set_title(title)

    for i in range(7):
        for j in range(7):
            ax.text(j, i, f"{data[i,j]*1000:.0f}",
                    ha="center", va="center", color="white",
                    fontsize=7)

    fig.colorbar(im, ax=ax, label="Delay (ps)")

save("inverter_delay_heatmaps.png")

with open(graphs / "inverter_characterization.csv",
          "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Input slew (ns)", "Output capacitance (fF)",
        "Rise delay (ps)", "Fall delay (ps)"
    ])

    for i, s in enumerate(slew):
        for j, c in enumerate(load):
            writer.writerow([
                s, c*1000, rise[i,j]*1000, fall[i,j]*1000
            ])

print("All Day 2 graphs and CSV reports generated successfully.")
