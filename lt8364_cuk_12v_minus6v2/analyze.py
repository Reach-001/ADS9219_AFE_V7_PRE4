from pathlib import Path
import sys,json,hashlib
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from raw_io import parse
results={}
for f in ['lt8364_12v_minus6v2','050mA','300mA']:
 p=root/(f+'.raw'); log=(root/(f+'.log')).read_text()
 if 'Total elapsed time:' not in log: raise RuntimeError(f+' missing completed log')
 names,steps,_=parse(p); a=steps[0]; t=a[:,0];assert t[-1]>=.004 and np.isfinite(a).all()
 grid=np.linspace(.0038,.004,20001); d={}
 for name in ['v(vneg)','v(fbx)','v(sw)','v(x)','i(l1)','i(l2)','i(v1)']:
  col=a[:,names.index(name)]; v=np.interp(grid,t,col); raw=col[t>=.0038]; d[name]={'mean':float(v.mean()),'min':float(raw.min()),'max':float(raw.max()),'peak_to_peak':float(np.ptp(raw))}
 d['netlist_sha256']=hashlib.sha256((root/(f+'.cir')).read_bytes()).hexdigest()
 results[f]=d
(root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
for f,d in results.items():print(f, 'Vout=',round(d['v(vneg)']['mean'],5),'ripple_mV=',round(1000*d['v(vneg)']['peak_to_peak'],3),'L1 peak_A=',round(d['i(l1)']['max'],3),'L2 peak_A=',round(-d['i(l2)']['min'],3))
