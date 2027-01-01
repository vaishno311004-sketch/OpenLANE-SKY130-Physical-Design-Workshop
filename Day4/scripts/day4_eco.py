from pathlib import Path
import subprocess
import re
import csv

sta = Path.home() / "OpenSTA-new/build/sta"
lib = Path("lib/custom/day4_typical.lib")
original = Path("sta/netlists/picorv32a_placement.v")
config = Path("sta/pre_sta.conf").read_text()

out = Path("sta/eco")
out.mkdir(exist_ok=True)

text = original.read_text()

if not re.search(r'cell\s*\(\s*"?sky130_fd_sc_hd__or4_2"?\s*\)', lib.read_text()):
    raise SystemExit("OR4_2 cell unavailable")

experiments = {
    "Baseline": [],
    "ECO1": ["_15413_"],
    "ECO2": ["_15397_"],
    "ECO3": ["_15413_", "_15397_"]
}

results = []

for name, instances in experiments.items():

    modified = text

    for inst in instances:
        pattern = (
            r'(?m)^([ \t]*)sky130_fd_sc_hd__or4_1'
            + r'(?=\s+' + re.escape(inst) + r'\s*\()'
        )

        modified, count = re.subn(
            pattern,
            r'\1sky130_fd_sc_hd__or4_2',
            modified
        )

        if count != 1:
            raise SystemExit(f"Replacement failed: {inst}")

    netlist = out / f"{name}.v"
    tcl = out / f"{name}.tcl"
    log = out / f"{name}.log"

    netlist.write_text(modified)

    if str(original) not in config:
        raise SystemExit("Check netlist path in pre_sta.conf")

    tcl.write_text(config.replace(str(original), str(netlist)))

    print(f"Running {name}...", flush=True)

    run = subprocess.run(
        [str(sta), "-no_init", str(tcl)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    log.write_text(run.stdout)

    slacks = re.findall(
        r'(?m)^\s*([-+\d.]+)\s+slack\s+\(',
        run.stdout
    )

    if (run.returncode != 0 or len(slacks) != 2
        or "STA COMPLETE" not in run.stdout
        or re.search(r'(?im)^\s*error\b', run.stdout)):
        print(f"Check {log}")
        print(run.stdout[-800:])
        raise SystemExit("STA validation failed")

    setup = float(slacks[0])
    hold = float(slacks[1])

    results.append([name, setup, hold])

baseline = results[0][1]

print("\n========== TIMING ECO RESULTS ==========")
print(f"{'Experiment':<12}{'Setup(ns)':>12}{'Hold(ns)':>12}{'Gain(ps)':>12}")

for name, setup, hold in results:
    gain = (setup - baseline) * 1000
    print(f"{name:<12}{setup:>12.4f}{hold:>12.4f}{gain:>12.2f}")

with open("reports/day4_eco_results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Experiment", "Setup_ns", "Hold_ns", "Setup_gain_ps"])
    for name, setup, hold in results:
        writer.writerow([name, setup, hold,
                         round((setup-baseline)*1000, 4)])

print("\nAll ECO experiments completed.")
