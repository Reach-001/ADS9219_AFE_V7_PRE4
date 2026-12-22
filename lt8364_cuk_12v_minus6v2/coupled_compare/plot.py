from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root.parents[1]));from raw_io import parse
fig,axes=plt.subplots(2,1,figsize=(10,7)); colors=['#175ed1','#e58915','#9d3b9a']
for label,c in zip(['independent','k090','k099'],colors):
 n,s,_=parse(root/f'{label}_static.raw');a=s[0];t=a[:,0];grid=np.arange(.00398,.00399,2e-9);v=np.interp(grid,t,a[:,n.index('v(vneg)')]);axes[0].plot((grid-.00398)*1e6,v*1000,label=label,color=c,lw=1)
 n,s,_=parse(root/f'{label}_step.raw');a=s[0];t=a[:,0];grid=np.arange(.0048,.0078,2e-6);v=np.interp(grid,t,a[:,n.index('v(vneg)')]);axes[1].plot(grid*1e3,v,label=label,color=c,lw=1)
axes[0].set_title('164 mA steady output, 10 µs window');axes[0].set_xlabel('Time in window (µs)');axes[0].set_ylabel('VNEG (mV)')
axes[1].set_title('50 → 300 → 50 mA load step');axes[1].set_xlabel('Time (ms)');axes[1].set_ylabel('VNEG (V)');axes[1].axvline(5,color='gray',ls=':',alpha=.6);axes[1].axvline(5.5,color='gray',ls=':',alpha=.6)
for ax in axes:ax.grid(alpha=.25);ax.legend(loc='best')
fig.tight_layout();fig.savefig(root/'comparison.png',dpi=150)
