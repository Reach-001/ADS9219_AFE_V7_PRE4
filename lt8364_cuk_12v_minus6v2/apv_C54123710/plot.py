from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root.parents[1]));from raw_io import parse
fig,axes=plt.subplots(2,1,figsize=(10,6.4),sharex=True)
for ax,case,title in zip(axes,['step_50_300','step_164_1000'],['50 → 300 → 50 mA','164 → 1000 → 164 mA']):
 n,s,_=parse(root/(case+'.raw'));a=s[0];t=a[:,0];g=np.arange(.0048,.0078,1e-6); y=np.interp(g,t,a[:,n.index('v(vneg)')]); ax.plot(g*1e3,y,color='#145bb4',lw=1.2);ax.axhline(-6.24,ls='--',color='#555',lw=.8);ax.axvline(5,ls=':',color='#555');ax.axvline(5.5,ls=':',color='#555');ax.axhspan(-6.3024,-6.1776,color='#2a9b58',alpha=.1);ax.grid(alpha=.25);ax.set_ylabel('VNEG (V)');ax.set_title(title)
axes[-1].set_xlabel('Time (ms)');fig.suptitle('C54123710 approximation: ideal 1.5 µH + 15 mΩ',fontsize=13);fig.tight_layout();fig.savefig(root/'load_step.png',dpi=160)
