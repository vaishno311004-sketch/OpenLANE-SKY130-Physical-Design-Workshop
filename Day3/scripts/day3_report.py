"""Run from the Day3 folder. Requires numpy and matplotlib. Does not run Git or EDA tools."""
from pathlib import Path
import argparse, re, shutil, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--find-screenshots', action='store_true', help='Copy unique matching workshop screenshots from Pictures and Downloads')
args = parser.parse_args()
g,r,s = map(Path,['graphs','reports','screenshots'])
for folder in (s,r): folder.mkdir(exist_ok=True)
def read(name,cols):
    f = g/name
    if not f.exists(): raise SystemExit(f'Missing {f}. Run from the Day3 folder.')
    if f.open().readline().lower().split()!=cols.split(): raise SystemExit(f'Unexpected columns in {f}')
    a = np.loadtxt(f,skiprows=1)
    if a.ndim!=2 or a.shape[1]!=len(cols.split()) or not np.isfinite(a).all():
        raise SystemExit(f'Invalid data in {f}')
    return a.T

t,a,y=read('postlayout_tran.dat','time v(a) v(y)')
_,x,z,gain=read('postlayout_vtc.dat','v-sweep v(a) v(y) gain')
if np.any(np.diff(x)<=0) or np.any(np.diff(t)<0): raise SystemExit('Check sweep order.')
def cross(axis,v,level,up=False,after=-1):
    d=(v-level)*(1 if up else -1)
    ix=np.flatnonzero((d[:-1]<0)&(d[1:]>=0))
    for i in ix:
        point=axis[i]-d[i]*(axis[i+1]-axis[i])/(d[i+1]-d[i])
        if point>after: return point
    raise SystemExit(f'Missing crossing at {level}. Check the input files.')
vm=cross(x,z-x,0)
vil=cross(x,gain,-1)
vih=cross(x,gain,-1,True,vm)
if not vil<vm<vih: raise SystemExit('Review VTC crossings.')
voh,vol=np.interp([vil,vih],x,z)
nml,nmh=vil-vol,voh-vih
i=gain.argmin()
ar=cross(t,a,.9,True)
af=cross(t,a,.9,False,ar)
fall80=cross(t,y,1.44,False,ar)
fall20=cross(t,y,.36,False,fall80)
rise20=cross(t,y,.36,True,af)
rise80=cross(t,y,1.44,True,rise20)
phl=cross(t,y,.9,False,ar)-ar
plh=cross(t,y,.9,True,af)-af
timing=np.array([rise80-rise20,fall20-fall80,phl,plh,(phl+plh)/2])*1e12
labels=['Rise (20–80%)','Fall (80–20%)','TPHL','TPLH','Average delay']
rows=[(k,v,'ps') for k,v in zip(labels,timing)]+[(k,v,'V') for k,v in zip(
    ['VM','VIL','VIH','VOH','VOL','NML','NMH','Input at minimum gain'],[vm,vil,vih,voh,vol,nml,nmh,x[i]])]+[('Minimum gain',gain[i],'V/V')]
with (r/'day3_metrics.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Metric','Value','Unit'])
    for k,v,u in rows:
        w.writerow([k,f'{v:.8f}',u])
        print(f'{k:24} {v:12.6f} {u}')
navy,blue,orange,green='#193452','#2264b7','#bf4f19','#057766'
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#a9b7c6','text.color':navy,'axes.labelcolor':navy,'axes.titleweight':'bold'})
def chart(title,xlabel,ylabel='',bars=False):
    fig,ax=plt.subplots(figsize=(9,4.6),layout='constrained')
    ax.set(title=title,xlabel=xlabel,ylabel=ylabel)
    ax.grid(axis='x' if bars else 'both',alpha=.2)
    ax.set_axisbelow(True)
    return fig,ax
def save(name):
    fig.savefig(g/(name+'.png'),dpi=175)
    plt.close(fig)
fig,ax=chart('Post-layout inverter response  •  10 fF load','Time (ns)','Voltage (V)')
ax.plot(t*1e9,a,color=blue,label='A  /  input')
ax.plot(t*1e9,y,color=orange,label='Y  /  output')
ax.axhline(.9,color=navy,lw=.8,ls=':')
ax.set(xlim=(0,t[-1]*1e9),ylim=(-.13,2.18))
ax.legend(ncol=2,loc='upper left',frameon=False)
ax.text(.98,.94,f'Average delay  {timing[-1]:.2f} ps',transform=ax.transAxes,ha='right',va='top')
save('day3_transient')
fig,ax=chart('DC transfer characteristic','Input A (V)','Output Y (V)')
ax.plot(x,z,color=blue,lw=2.5)
ax.plot(x,x,ls=':',color=navy,label='Y = A')
ax.axvspan(vil,vih,color=orange,alpha=.10,label='Transition region')
ax.scatter([vil,vm,vih],[voh,vm,vol],color=orange,zorder=4)
ax.annotate(f'VM = {vm:.4f} V',(vm,vm),xytext=(30,-3),textcoords='offset points',arrowprops={'arrowstyle':'->'})
ax.legend(frameon=False,loc='center left')
save('day3_vtc')
fig,ax=chart('Voltage gain across the switching region','Input A (V)','dY/dA (V/V)')
ax.plot(x,gain,color=green,lw=2)
ax.axhline(-1,ls='--',color=navy,lw=1)
ax.scatter([vil,vih],[-1,-1],color=orange,zorder=4)
ax.set_xlim(max(0,vil-.22),min(x[-1],vih+.22))
ax.annotate(f'{gain[i]:.2f} V/V at {x[i]:.3f} V',(x[i],gain[i]),xytext=(20,28),textcoords='offset points',arrowprops={'arrowstyle':'->'})
save('day3_gain')
for name,title,lab,val,unit,colors in [
    ('timing','Output transitions and propagation delays',labels,timing,'ps',[blue,green,green,blue,navy]),
    ('noise','Static noise margins',['Low (NML)','High (NMH)'],[nml,nmh],'V',[blue,green]),
    ('drc','Metal 3 spacing test  •  reported full DRC error tiles',
    ['0.15 µm rule / 0.20 µm gap','0.30 µm rule / 0.20 µm gap','0.30 µm rule / 0.40 µm gap'],[0,2,0],'tiles',[orange,orange,green])]:
    fig,ax=chart(title,unit,bars=True)
    ax.barh(lab,val,color=colors,height=.5)
    ax.invert_yaxis()
    ax.set_xlim(0,max(val)*1.32)
    if name=='drc': ax.set_xticks([0,1,2])
    for j,v in enumerate(val):
        label=['0 • missed','2 • detected','0 • compliant'][j] if name=='drc' else f'{v:.4f}' if name=='noise' else f'{v:.2f}'
        ax.text(v+.02*max(val),j,label,va='center')
    save('day3_'+name)

names="""01_cmos_inverter_layout 02_nmos_identification 03_pmos_identification 04_drc_violations_before_fix
05_corrected_inverter_layout 06_drc_after_fix 07_parasitic_extraction 08_extracted_spice_netlist
09_postlayout_testbench 10_ngspice_transient 11_inverter_waveform 12_timing_measurements 13_postlayout_vtc
14_postlayout_voltage_gain 15_dc_measurements 16_met3_spacing_test 17_met3_spacing_corrected
18_via2_contact_generation 19_via2_drc_verification 20_poly9_drc_violation 21_poly9_drc_corrected
22_nwell_fast_drc 23_nwell_full_drc_violation 24_nwell_drc_corrected 25_incorrect_technology_rule
26_incorrect_rule_drc_result 27_restored_rule_violation 28_final_drc_verification""".split()
found={}
paths=[s]
if args.find_screenshots: paths += [Path.home()/'Pictures',Path.home()/'Downloads']
for folder in paths:
    if not folder.is_dir(): continue
    for p in folder.rglob('*'):
        if p.is_symlink() or not p.is_file(): continue
        stem=re.sub(r'(?i)(\.(webp|png|jpe?g))+$','',p.name).lower()
        if stem in names and stem!=p.name.lower(): found.setdefault(stem,[]).append(p)
images=[]
for key,files in sorted(found.items()):
    local=[p for p in files if p.parent==s]
    if len(local)==1: dest=local[0]
    elif len(files)==1:
        dest=s/(key+files[0].suffix.lower())
        if not dest.exists(): shutil.copyfile(files[0],dest)
    else:
        print('Multiple matches, choose manually:',key)
        continue
    images.append(f'![{key[3:].replace("_"," ")}]({dest.as_posix()})')
print('Screenshots linked:',len(images))
table='\n'.join(f'| {k} | {v:.6f} | {u} |' for k,v,u in rows)
md=f"""# Day 3 · SKY130 inverter layout and characterization

Magic 8.3 and ngspice 45.2 · SKY130A · TT · 27 °C · 1.8 V

The extracted inverter switches at **{vm:.4f} V** with an average delay of **{timing[-1]:.2f} ps** at 10 fF external load. The output rise takes {timing[0]/timing[1]:.2f} times as long as the fall. This asymmetry is consistent with weaker effective pull-up drive at equal device widths.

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
{table}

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

"""
if images: md+='## Workshop screenshots\n\n'+'\n\n'.join(images)+'\n'
target=Path('README.md')
if target.exists(): target=Path('README.generated.md')
target.write_text(md,encoding='utf-8')
print('Written:',target)
