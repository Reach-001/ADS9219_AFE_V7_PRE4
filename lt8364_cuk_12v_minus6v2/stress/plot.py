from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root.parents[1]))
from raw_io import parse
fig,axes=plt.subplots(2,1,figsize=(9,6),sharex=True)
for ax,case,title in zip(axes,['load_step','overload_1A_pulse'],['50 to 300 mA load pulse','164 mA to 1 A load pulse']):
 n,s,_=parse(root/(case+'.raw'));a=s[0];t=a[:,0];grid=np.arange(.0028,.006,2e-6);v=np.interp(grid,t,a[:,n.index('v(vneg)')]); ax.plot(grid*1000,v,lw=1);ax.axhline(-6.2,color='k',ls='--',alpha=.45);ax.axhspan(-6.262,-6.138,color='green',alpha=.10);ax.axvline(3,color='gray',ls=':');ax.axvline(3.5,color='gray',ls=':');ax.grid(alpha=.25);ax.set_ylabel('Output (V)');ax.set_title(title)
axes[-1].set_xlabel('Time (ms)');fig.tight_layout();fig.savefig(root/'load_steps.png',dpi=170)
