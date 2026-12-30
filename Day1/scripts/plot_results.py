from pathlib import Path
import re
import csv
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent.parent
graphs = root / "graphs"
graphs.mkdir(exist_ok=True)

report = root / "reports/synthesis/1-synthesis.AREA_2.stat.rpt"
data = report.read_text()

total = int(re.findall(r"Number of cells:\s+(\d+)", data)[-1])
area = float(re.findall(r"Chip area.*?:\s+([\d.]+)", data)[-1])

cells = {
    name: int(count)
    for name, count in re.findall(
        r"^\s+sky130_fd_sc_hd__(\S+)\s+(\d+)\s*$",
        data, re.MULTILINE
    )
}

assert sum(cells.values()) == total, "Cell count mismatch"

ff = sum(v for k, v in cells.items() if k.startswith("df"))
buffers = sum(v for k, v in cells.items() if k.startswith("buf"))
mux = sum(v for k, v in cells.items() if k.startswith("mux"))
other = total - ff - buffers - mux

ref_total = 17323
ref_ff = 1634
ratio = ff / total

def save(name):
    plt.tight_layout()
    plt.savefig(graphs / name, dpi=250, bbox_inches="tight")
    plt.close()

def compare(values, title, ylabel, filename):
    plt.figure(figsize=(8, 5))
    bars = plt.bar(
        ["Instructor (rc2)", "Our result (1.0.2)"],
        values, color=["#94a3b8", "#2563eb"], width=0.5
    )
    plt.bar_label(bars, fmt="%.2f" if ylabel == "Percentage (%)" else "%.0f", padding=5)
    plt.title(title, fontweight="bold")
    plt.ylabel(ylabel)
    plt.ylim(0, max(values)*1.2)
    plt.grid(axis="y", alpha=0.2)
    save(filename)

compare(
    [ref_total, total],
    "Total Cell Count Comparison",
    "Number of cells",
    "cell_count_comparison.png"
)

compare(
    [ref_ff, ff],
    "Flip-Flop Count Comparison",
    "Number of flip-flops",
    "flip_flop_comparison.png"
)

compare(
    [ref_ff/ref_total*100, ratio*100],
    "Flip-Flop Percentage Comparison",
    "Percentage (%)",
    "flip_flop_percentage.png"
)

plt.figure(figsize=(8, 7))
plt.pie(
    [ff, buffers, mux, other],
    labels=["Flip-flops", "Buffers", "Multiplexers", "Other cells"],
    autopct="%1.2f%%",
    startangle=90,
    colors=["#16a34a", "#2563eb", "#f59e0b", "#94a3b8"],
    wedgeprops={"width": 0.45, "edgecolor": "white"}
)
plt.title("PicoRV32A Cell Distribution", fontweight="bold")
save("cell_distribution.png")

top = sorted(cells.items(), key=lambda x: x[1], reverse=True)[:15]
top.reverse()

plt.figure(figsize=(10, 7))
bars = plt.barh(
    [k for k, v in top],
    [v for k, v in top],
    color=["#16a34a" if k.startswith("df") else "#2563eb" for k, v in top]
)
plt.bar_label(bars, padding=4)
plt.xlim(0, max(cells.values())*1.2)
plt.xlabel("Number of instances")
plt.title("Top 15 SKY130 HD Standard Cells", fontweight="bold")
save("standard_cell_utilization.png")

with open(graphs / "synthesis_summary.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Parameter", "Instructor", "Our Result"])
    writer.writerow(["Total Cells", ref_total, total])
    writer.writerow(["Flip-Flops", ref_ff, ff])
    writer.writerow(["Flip-Flop Ratio", ref_ff/ref_total, ratio])
    writer.writerow(["Flip-Flop Percentage", ref_ff/ref_total*100, ratio*100])
    writer.writerow(["Cell Area (um2)", "Not available", area])

with open(graphs / "standard_cell_counts.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Cell Type", "Count", "Percentage"])
    for name, count in sorted(cells.items(), key=lambda x: -x[1]):
        writer.writerow([name, count, count/total*100])

print("="*50)
print("PICORV32A VERIFIED SYNTHESIS ANALYSIS")
print("="*50)
print(f"Total cells          : {total}")
print(f"Flip-flops           : {ff}")
print(f"Flip-flop ratio      : {ratio:.6f}")
print(f"Flip-flop percentage : {ratio*100:.2f}%")
print(f"Buffers              : {buffers}")
print(f"Multiplexers         : {mux}")
print(f"Other cells          : {other}")
print(f"Cell area            : {area:.6f} um^2")
print("="*50)
print("Graphs and CSV reports generated successfully.")
