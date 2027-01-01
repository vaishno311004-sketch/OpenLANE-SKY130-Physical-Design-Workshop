from pathlib import Path
import re

root = Path.home() / "OpenLANE_Workshop"
ref = root / "Day4/lib"
out = ref / "custom"

pdk = Path.home() / ".ciel/sky130A/libs.ref/sky130_fd_sc_hd/lib"

corners = {
    "typical": "tt_025C_1v80",
    "fast": "ff_n40C_1v95",
    "slow": "ss_100C_1v60"
}

pattern = re.compile(
    r'^\s*cell\s*\(\s*"?sky130_vsdinv"?\s*\)\s*\{',
    re.MULTILINE
)

for name, corner in corners.items():

    reference = ref / f"sky130_fd_sc_hd__{name}.lib"
    original = pdk / f"sky130_fd_sc_hd__{corner}.lib"

    source = reference.read_text()
    base = original.read_text()

    match = pattern.search(source)

    if not match:
        raise ValueError(f"Custom inverter missing in {reference}")

    if pattern.search(base):
        raise ValueError(f"Custom inverter already exists in {original}")

    start = match.start()
    depth = 1

    for i in range(match.end(), len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1

        if depth == 0:
            end = i + 1
            break
    else:
        raise ValueError("Incomplete cell definition")

    cell = source[start:end]

    position = base.rfind("}")

    if position < 0:
        raise ValueError("Invalid PDK library")

    merged = base[:position] + "\n" + cell + "\n" + base[position:]

    if len(pattern.findall(merged)) != 1:
        raise ValueError("Custom cell count verification failed")

    destination = out / f"day4_{name}.lib"
    destination.write_text(merged)

    print(f"Corner       : {name}")
    print(f"PDK corner   : {corner}")
    print(f"Custom cell  : sky130_vsdinv")
    print(f"Output       : {destination.name}")
    print(f"Cell copies  : {len(pattern.findall(merged))}")
    print("-" * 50)

print("All three custom libraries generated.")
