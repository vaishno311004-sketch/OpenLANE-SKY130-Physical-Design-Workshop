"""Build the assigned inverter report from the ngspice logs and raw data.
Run from the cell directory. --install also adds it to the workshop clone.
"""
from pathlib import Path
import argparse, csv, re, shutil, subprocess, tempfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--install',action='store_true')
parser.add_argument('--repo',type=Path,default=Path.home()/'Downloads/OpenLANE-SKY130-Physical-Design-Workshop')
args=parser.parse_args()
name='sky130_vidyashree_inv'
root=Path.cwd()
repo=args.repo.resolve()
g=root/'graphs'
r=root/'reports'
def require(ok,msg):
    if not ok: raise SystemExit(msg)
def metric(log,key):
    found=re.search(r'(?im)^\s*'+key+r'\s*=\s*([-+.0-9Ee]+)',log)
    require(found,'Missing measurement '+key)
    return float(found[1])
tran=(r/'transient.log').read_text()
dc=(r/'vtc.log').read_text()
t,a,y=np.loadtxt(g/'inverter_tran.dat',skiprows=1,unpack=True)
_,x,z,gain=np.loadtxt(g/'inverter_vtc.dat',skiprows=1,unpack=True)
require(all(np.isfinite(v).all() for v in [t,a,y,x,z,gain]) and np.all(np.diff(x)>0) and np.all(np.diff(t)>=0),'Check waveform data and axis order.')
require(x[0]<.01 and x[-1]>=1.799 and t[-1]>=19.99e-9,'Incomplete sweep or transient run.')
t=t*1e9
tr,tf,hl,lh,pd=[metric(tran,k)*1e12 for k in ('rise_time','fall_time','tphl','tplh','tpd')]
vm,vil,vih,gm=[metric(dc,k) for k in ('vm','vil','vih','gain_min')]
require(0<vil<vm<vih<1.8 and abs(pd-(hl+lh)/2)<.01 and min(tr,tf,hl,lh)>0,'Check measurement values.')
voh,vol=np.interp([vil,vih],x,z)
nml,nmh=vil-vol,voh-vih
require(abs(np.interp(vm,x,z)-vm)<.005 and abs(gain.min()-gm)<.05,'DC data and measurements disagree.')
def edge(signal,level,up):
    v=signal-level
    if not up: v=-v
    i=np.flatnonzero((v[:-1]<0)&(v[1:]>=0))[0]
    return t[i]-v[i]*(t[i+1]-t[i])/(v[i+1]-v[i])
rise=[edge(y,u,True) for u in (.36,1.44)]
fall=[edge(y,u,False) for u in (1.44,.36)]
down=[edge(a,.9,True),edge(y,.9,False)]
up=[edge(a,.9,False),edge(y,.9,True)]
for points,m in zip([rise,fall,down,up],[tr,tf,hl,lh]):
    require(abs((points[1]-points[0])*1000-m)<.5,'Check waveforms against transient.log.')
# Day 3 values recorded in the original workshop.
old=[276.038,83.284,95.007,241.09,168.048,.795633,.708456,.852145,1.751551,.050454,.658002,.899406,-38.8343]
new=[tr,tf,hl,lh,pd,vm,vil,vih,voh,vol,nml,nmh,gm]
keys=['Rise 20–80%','Fall 80–20%','tPHL','tPLH','Mean delay','VM','VIL','VIH','VOH','VOL','NML','NMH','Minimum gain']
units=['ps']*5+['V']*7+['V/V']
rows=list(zip(keys,units,old,new))
with (r/'characterization.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Measurement','Unit','Day3','Assigned','Assigned_minus_Day3'])
    for k,u,b,c in rows:
        w.writerow([k,u,b,round(c,8),round(c-b,8)])
navy,teal,blue,orange='#192F4A','#007E73','#385FAC','#AD481F'
plt.rcParams.update({'font.size':10,'text.color':navy,'axes.labelcolor':navy,'xtick.color':navy,'ytick.color':navy,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#B4C1CE','axes.grid':True,'grid.alpha':.2,'axes.axisbelow':True})
figs=[]
def canvas(title,sub,n=1):
    fig,axs=plt.subplots(1,n,figsize=(10,4.9),squeeze=False)
    fig.subplots_adjust(left=.10,right=.965,bottom=.16,top=.74,wspace=.28)
    fig.text(.05,.89,title,weight='bold',fontsize=17)
    fig.text(.05,.81,sub,fontsize=11,color='#46617A')
    fig.text(.965,.025,'SKY130   /   sky130_vidyashree_inv     •     TT     1.8 V     27 °C     10 fF',ha='right',fontsize=8)
    return axs[0]
def save(key,title):
    path=g/(key+'.png')
    plt.savefig(path,dpi=160)
    plt.close()
    figs.append(f'![{title}](graphs/{path.name})')
def wave(ax,left,right):
    ax.plot(t,a,c=blue,label='Input A',lw=1.5)
    ax.plot(t,y,c=teal,label='Output Y',lw=2)
    ax.set(xlim=(left,right),ylim=(-.15,2.08),xlabel='Time (ns)',ylabel='Voltage (V)')
ax,=canvas('Transient response','Five input periods over 20 ns')
wave(ax,0,20)
ax.legend(ncol=2,loc='upper right',framealpha=.9)
save('01_transient','Input and output waveforms')
for delay in [False,True]:
    axes=canvas('Propagation delay' if delay else 'Output transitions','Blue = input A     •     Teal = output Y     •     Shading marks the measurement interval',2)
    pairs=[(down,hl,'tPHL'),(up,lh,'tPLH')] if delay else [(fall,tf,'Fall 80–20%'),(rise,tr,'Rise 20–80%')]
    for ax,(points,m,label) in zip(axes,pairs):
        wave(ax,points[0]-.18,points[1]+.22)
        ax.axvspan(*points,color=orange,alpha=.13)
        ax.set_title(f'{label}   {m:.2f} ps',weight='bold')
        for v in ([.9] if delay else [.36,1.44]): ax.axhline(v,color=orange,ls='--',lw=1)
    save('03_delay' if delay else '02_edges','Propagation delay' if delay else 'Rise and fall times')
def vtc(ax):
    ax.plot(x,z,c=teal,lw=2.5)
    ax.set(xlabel='Input voltage (V)',ylabel='Output voltage (V)',xlim=(0,1.8),ylim=(-.05,1.87))
ax,=canvas('Voltage transfer characteristic','DC sweep from 0 V to 1.8 V in 1 mV increments')
vtc(ax)
ax.scatter([vil,vih],[voh,vol],c=orange,zorder=3)
for x0,y0,dx,dy,label in [(vil,voh,22,-12,'VIL'),(vih,vol,20,22,'VIH')]:
    ax.annotate(f'{label} = {x0:.4f} V',(x0,y0),xytext=(dx,dy),textcoords='offset points')
save('04_vtc','DC transfer curve')
ax,=canvas('Switching threshold',f'Input and output coincide at {vm:.5f} V')
vtc(ax)
ax.set(xlim=(.68,.9))
ax.plot(x,x,'--',c=blue,label='Output = input')
ax.scatter([vm],[vm],s=50,c=orange,zorder=4)
ax.legend()
save('05_threshold','Switching point')
ax,=canvas('Small-signal voltage gain',f'Minimum gain {gm:.2f} V/V     •     Unity-magnitude crossings at {vil:.4f} and {vih:.4f} V')
ax.plot(x,gain,c=teal,lw=2)
ax.axhline(-1,c=orange,ls='--')
ax.scatter([vil,vih],[-1,-1],c=orange,zorder=3)
ax.set(xlim=(.48,1.08),xlabel='Input voltage (V)',ylabel='dVout / dVin (V/V)')
save('06_gain','DC gain')
for margin in [True,False]:
    title='Static noise margins' if margin else 'Timing comparison'
    ax,=canvas(title,'Blue = Day 3 (0.43 / 0.43 µm)     •     Teal = assigned (0.64 / 0.80 µm)')
    idx=[10,11] if margin else list(range(5))
    ix=np.arange(len(idx))
    for off,data,c in [(-.18,old,blue),(.18,new,teal)]:
        vals=[data[i] for i in idx]
        bars=ax.bar(ix+off,vals,.35,color=c)
        ax.bar_label(bars,labels=[f'{v:.4f}' if margin else f'{v:.2f}' for v in vals],padding=4)
    ax.set_xticks(ix,[keys[i] for i in idx])
    ax.set_ylabel('Voltage (V)' if margin else 'Time (ps)')
    ax.margins(y=.2)
    save('07_margins' if margin else '08_comparison',title)
summary=f"""# {name}

[Workshop overview](../README.md) · [Day 3 baseline](../Day3/README.md) · [Measurements](reports/characterization.csv)

The assigned inverter reached a mean propagation delay of **{pd:.3f} ps**, a **{100*(1-pd/old[4]):.2f}% reduction** relative to the Day 3 reference. The low-to-high delay remained the slower direction at {lh:.3f} ps. The switching point shifted by {(vm-old[5])*1000:+.2f} mV.

## Cell design and verification

| Cell | Wn / Wp (µm) | Ln / Lp (µm) | Footprint (µm) |
|---|---|---|---|
| {name} | 0.64 / 0.80 | 0.23 / 0.23 | 1.38 × 2.72 |

The layout adapts the [Day 3 design](../Day3/layout/sky130_inv_w043.mag), based on [Nickson Jose’s reference inverter](https://github.com/nickson-jose/vsdstdcelldesign). A drives the transistor gates. Y is the shared drain output. VPWR and VGND connect the supply and ground.

Magic initially flagged poly contact spacing to diffusion. Resizing and moving the contact to a 0.17 × 0.17 µm square left 0.20 µm to NMOS diffusion and 0.24 µm to PMOS diffusion. The full cell DRC reported zero errors after correction. Extracted dimensions, device connections and the four LEF pins were checked. Independent LVS remains unverified.

[Magic layout](layout/{name}.mag) · [LEF](lef/{name}.lef) · [Extracted SPICE](netlists/{name}.spice) · [Magic log](verified/magic.log)

## Characterization

Both designs used TT models, 1.8 V, 27 °C and a 10 fF load. The assigned netlist includes six explicit parasitic capacitors. The transient stimulus used 100 ps edges, a 2 ns high pulse and a 4 ns period. Rise and fall times use 20% and 80% thresholds. Delays use 50% crossings. Results describe these two layouts under the stated conditions. The geometry and parasitics changed along with transistor widths.

| Metric | Unit | Day 3 | Assigned |
|---|---|---:|---:|
"""
for k,u,b,c in rows:
    digits=3 if u=='ps' else 6
    summary+=f'| {k} | {u} | {b:.{digits}f} | {c:.{digits}f} |\n'
summary+="""
VIL and VIH are the two points where the DC gain crosses −1. Linear interpolation gives VOH at VIL and VOL at VIH. The low margin is VIL − VOL and the high margin is VOH − VIH.

## Waveforms and timing

"""+'\n\n'.join(figs[:3])+"""

## DC response and comparison

"""+'\n\n'.join(figs[3:])+"""

## Reproducing the measurements

From this directory, adjust the SKY130 model path in both simulation decks if needed. Use ngspice with the SKY130 PDK, then Python 3 with NumPy and Matplotlib. The plotting script reads the assigned measurements from the logs and waveforms and uses the documented Day 3 baseline.

    ngspice -b simulations/inverter_tran.spice > reports/transient.log 2>&1
    ngspice -b simulations/inverter_vtc.spice > reports/vtc.log 2>&1
    python3 build_vidyashree.py

This is a standalone cell study. Days 4 and 5 used the earlier inverter.
"""
shots=[p for p in sorted((root/'screenshots').glob('*')) if p.is_file() and re.fullmatch(r'[0-9][0-9]_[\w.-]+\.(?:png|webp|jpe?g)',p.name,re.I)]
if shots:
    summary+='\n## Lab screenshots\n'
    for p in shots:
        summary+=f'\n![{p.stem.replace("_"," ")}](screenshots/{p.name})\n'
(r/'cell_summary.md').write_text(summary.replace('](graphs/','](../graphs/').replace('](reports/','](').replace('](../Day3/','](../../Day3/').replace('](../README.md)','](../../README.md)').replace('](layout/','](../layout/').replace('](verified/','](../verified/').replace('](lef/','](../lef/').replace('](netlists/','](../netlists/').replace('](screenshots/','](../screenshots/'))
print(f'Mean delay {pd:.4f} ps | VM {vm:.6f} V | VOH {voh:.6f} V | VOL {vol:.6f} V')
print(f'NML {nml:.6f} V | NMH {nmh:.6f} V | 8 plots generated')
if args.install:
    target=repo/name
    require(not target.exists(),'Existing cell folder preserved. Check the clone before installing again.')
    require((repo/'Day5/README.md').is_file() and (repo/'.git').exists(),'Check the repository path.')
    require(not subprocess.check_output(['git','status','--porcelain','--','README.md'],cwd=repo),'Root README has local edits. No repository files changed.')
    main=repo/'README.md'
    lines=main.read_text().splitlines(keepends=True)
    pos=[i for i,s in enumerate(lines) if s.startswith('| [Day 5](Day5/README.md)')]
    require(len(pos)==1 and name not in main.read_text(),'Check the Day 5 progress row. No repository files changed.')
    lines.insert(pos[0]+1,f'| [{name}]({name}/README.md) | Additional inverter · Wn / Wp = 0.64 / 0.80 µm | ✅ Cell DRC and characterization |\n')
    with tempfile.TemporaryDirectory(dir=repo) as tmp:
        out=Path(tmp)/name
        out.mkdir()
        files=[root/(name+'.mag'),root/(name+'_schematic.spice'),root/'verify.sh',root/'layout'/(name+'.mag'),root/'lef'/(name+'.lef'),root/'netlists'/(name+'.spice'),root/'netlists'/(name+'_lvs.spice'),root/'verified'/'magic.log',r/'characterization.csv',r/'transient.log',r/'vtc.log',*shots]
        for mode in ('tran','vtc'):
            files.extend([root/'simulations'/f'inverter_{mode}.spice',g/f'inverter_{mode}.dat'])
        files.extend(g/f.split('graphs/')[1][:-1] for f in figs)
        for p in files:
            dest=out/p.relative_to(root)
            dest.parent.mkdir(exist_ok=True)
            shutil.copy2(p,dest)
        shutil.copy2(__file__,out/'build_vidyashree.py')
        (out/'README.md').write_text(summary)
        for link in re.findall(r'\]\(([^)]+)\)',summary):
            if link.startswith('https://'): continue
            require((repo/link[3:] if link.startswith('../') else out/link).is_file(),'Missing link '+link)
        out.rename(target)
        main.write_text(''.join(lines))
    print(f'Added {name} below Day 5 with {len(shots)} screenshots. No commit or push performed.')
