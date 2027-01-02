#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rc="${PDK_ROOT:-$HOME/.ciel}/sky130A/libs.tech/magic/sky130A.magicrc"
test -r "$rc" || { echo "Check PDK_ROOT. Missing $rc"; exit 1; }
cell=sky130_vidyashree_inv
work=$(mktemp -d)
cp "$cell.mag" "$work/"
dest="$PWD"
cd "$work"
echo "Checking layout in $work"
magic -dnull -noconsole -rcfile "$rc" "$cell.mag" <<'TCL' 2>&1 | tee magic.log
drc style drc(full)
box values -1um -1um 3um 4um
drc check
drc catchup
drc count total
drc why
extract all
ext2spice lvs
ext2spice subcircuit on
ext2spice -o sky130_vidyashree_inv.spice
lef write sky130_vidyashree_inv.lef
quit -noprompt
TCL
python3 - <<'PY'
from pathlib import Path
import re
name='sky130_vidyashree_inv'
sp=Path(name+'.spice').read_text()
log=Path('magic.log').read_text()
lef=Path(name+'.lef').read_text()
def check(ok,msg):
    if not ok: raise SystemExit('Check '+msg+' in the temporary folder above.')
check(re.search(r'Total DRC errors found:\s*0\b',log),'full DRC count')
lines=re.sub(r'\n\s*\+',' ',sp).splitlines()
devices=[s for s in lines if re.match(r'^[XM]',s,re.I)]
check(len(devices)==2,'device count')
for kind,width,rail in [('nfet',.64,'VGND'),('pfet',.8,'VPWR')]:
    matches=[s for s in devices if kind in s.lower()]
    check(len(matches)==1,kind)
    s=matches[0]
    print(s)
    d,g,src,b=[t.rstrip('!') for t in s.split()[1:5]]
    check(g=='A' and {d,src}=={'Y',rail} and b==rail,kind+' connectivity')
    for key,v in [('w',width),('l',.23)]:
        m=re.search(r'\b'+key+r'\s*=\s*([0-9.eE+-]+)([un]?)',s,re.I)
        check(m and abs(float(m[1])*{'':1,'u':1,'n':.001}[m[2].lower()]-v)<1e-6,kind+' '+key)
check('MACRO '+name in lef and all('PIN '+pin in lef for pin in ['A','Y','VPWR','VGND']),'LEF cell and ports')
print('Verified full DRC count, extracted dimensions, transistor connections and LEF pins.')
PY
mkdir -p "$dest/verified"
cp "$cell.lef" "$cell.spice" magic.log "$dest/verified/"
