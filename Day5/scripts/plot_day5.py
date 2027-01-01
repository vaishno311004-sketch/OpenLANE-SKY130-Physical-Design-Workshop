"""Regenerate figures and CSV tables from the workshop measurements."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path(__file__).resolve().parents[1]
for sub in ('reports','graphs'):
    (root/sub).mkdir(exist_ok=True)
navy,blue,green,red='#172D46','#476FA6','#00796E','#BA4931'
plt.rcParams.update({'font.size':11,'text.color':navy,'xtick.color':navy,'ytick.color':navy,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
def table(name,columns,*data):
    with (root/'reports'/f'{name}.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(columns.split())
        w.writerows(zip(*data))
def start(title,subtitle,n=1):
    fig,ax=plt.subplots(1,n,figsize=(10,4.8),squeeze=False)
    fig.subplots_adjust(left=.1,right=.97,top=.73,bottom=.17,wspace=.35)
    fig.text(.045,.89,title,fontsize=18,weight='bold')
    fig.text(.045,.81,subtitle,color='#465F74')
    for a in ax.flat:
        a.grid(axis='y',alpha=.17)
        a.set_axisbelow(True)
        a.tick_params(length=0,pad=7)
    return ax[0]
def finish(name):
    plt.savefig(root/'graphs'/f'{name}.png',dpi=150,facecolor='white')
    plt.close()
def bars(a,labels,*series):
    x=np.arange(len(labels))
    for i,vals in enumerate(series):
        color=[blue,green][i] if len(series)>1 else [green if v>=0 else red for v in vals]
        width=.35 if len(series)>1 else .56
        b=a.bar(x+(i-(len(series)-1)/2)*width,vals,width,color=color)
        a.bar_label(b,labels=[f'{v:,}' for v in vals],padding=4,fontsize=8 if len(series)>1 else 9)
    a.set_xticks(x,labels)
    a.axhline(0,lw=.8,color=navy)
    a.margins(y=.23)
v=[19060,14043,13134,3216,875,264,60,12,12,1,1,0]
table('convergence','checkpoint violations',range(1,13),v)
a,=start('Detailed routing reached zero violations','Padded run  /  Violations per reported checkpoint  /  Symmetric log scale')
a.set_yscale('symlog',linthresh=1)
a.plot(range(1,13),v,'o-',lw=2,color=green)
a.set_xticks(range(1,13))
a.set_yticks([0,1,10,100,1000,10000],['0','1','10','100','1k','10k'])
a.set_ylim(-.35,100000)
for i,y in enumerate(v,1):
    a.annotate(f'{y:,}',(i,y),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9)
finish('convergence')
runs=['Original','Padded']
table('routing','run padding_sites_each_side violations length_um vias clusters buffers sinks',runs,[0,1],[1,0],[839919,840223],[137148,137459],[204,215],[213,222],[1613,1613])
axes=start('One fewer violation at a cost of 304 µm of wire','Original and padded runs  /  Total wire length increased by 0.036%',3)
for a,t,d in zip(axes,['Router violations','Wire length (µm)','Vias'],[[1,0],[839919,840223],[137148,137459]]):
    bars(a,runs,d)
    a.set_title(t,fontsize=11)
    a.set_yticks([])
finish('padding')
for name,title,unit,l,r in [('wire','Metal 2 carried the most wire','length_um',[0,268004,316742,146568,98374,10229],[0,268751,317227,145584,98444,10214]),('vias','Most vias connected the lowest layers','up_vias',[59640,64932,9098,3318,160],[59657,65242,9121,3297,142])]:
    layers=['li1','met1','met2','met3','met4','met5'][:len(l)]
    table(name,f'layer original_{unit} padded_{unit}',layers,l,r)
    a,=start(title,('Wire length (µm)' if name=='wire' else 'Up-vias by lower layer')+'  /  Blue = original     Teal = padded')
    bars(a,layers,l,r)
    finish(name)
a,=start('The padded clock tree used nine more buffers','Both trees served 1,613 sinks at depth 3–4  /  Blue = original     Teal = padded')
bars(a,['Clusters','Buffers','Clock subnets'],[204,213,213],[215,222,222])
finish('cts')
stages=['Synthesis','Global placement','Detailed placement','Padded CTS','Routed (nom.)']
s=[-.35,-1.44,-.35,-.44,-1.65]
h=[.18,.19,.20,.02,.21]
table('stages','stage setup_wns_ns hold_slack_ns setup_tns_ns',stages,s,h,[-1.81,-17.09,-1.41,-1.81,-18.02])
for name,title,values in [('setup','Setup slack fell to −1.65 ns after routing',s),('hold','Hold slack stayed positive in single-corner checks',h)]:
    a,=start(title,'Worst slack (ns)  /  10 ns clock  /  Single-corner analysis')
    bars(a,stages,values)
    finish(name)
rc=['Minimum','Nominal','Maximum']
s,h=[-12.23,-12.71,-13.17],[-.02,-.17,-.29]
table('corners','rc_corner setup_wns_ns setup_tns_ns hold_slack_ns spef_approx_MiB',rc,s,[-1494.12,-1612.15,-1748.89],h,[21,22,23])
axes=start('Maximum RC had the largest timing violations','Multi-corner STA  /  Worst slack (ns) by extraction corner  /  Separate vertical scales',2)
for a,t,d in zip(axes,['Setup','Hold'],[s,h]):
    bars(a,rc,d)
    a.set_title(t,fontsize=11)
finish('corners')
a,=start('Extracted SPEF sizes ranged from 21 to 23 MiB','Approximate file size (MiB)  /  Rounded values from the routing run')
bars(a,rc,[21,22,23])
finish('spef')
