from pathlib import Path
import sys,json,csv,numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R))
from raw_io import parse
n,ss,_=parse(R/'26_OUTPUT_COUPLING_AC.raw')
vals=[(68,0),(68,.34),(68,.5),(54.4,.34),(81.6,.34),(61.2,.5),(74.8,.5)]
def v(s,node):return s[:,n.index('v('+node+')')]
def interp(f,h,at):return float(np.interp(np.log(at),np.log(f),abs(h)))
def lower(f,h):
 db=20*np.log10(abs(h));target=np.interp(np.log(1e4),np.log(f),db)-3.01029995664
 ids=np.flatnonzero((f[:-1]<1e3)&(db[:-1]<target)&(db[1:]>=target));i=ids[0]
 return float(np.exp(np.interp(target,db[i:i+2],np.log(f[i:i+2]))))
ref=(v(ss[0],'adc_p')-v(ss[0],'adc_n'))/v(ss[0],'src');rows=[]
for i,(s,(cap,esr)) in enumerate(zip(ss,vals)):
 f=s[:,0].real;coupling=(v(s,'gain_out')-v(s,'ref_in'))/(v(s,'sk_out')-v(s,'inv_out'));h=(v(s,'adc_p')-v(s,'adc_n'))/v(s,'src');band=(f>=3e5)&(f<=1.2e6)
 rows.append(dict(case=i,cap_uf=cap,series_r_ohm=esr,coupling_lower_cutoff_hz=lower(f,coupling),gain_1p2MHz_change_pct=100*(interp(f,h,1.2e6)/interp(f,ref,1.2e6)-1),max_gain_change_pct_300k_1p2M=float(max(abs(100*(abs(h[band]/ref[band])-1)))),max_phase_change_deg_300k_1p2M=float(max(abs(np.angle(h[band]/ref[band],deg=True))))))
(D/'ac_results.json').write_text(json.dumps(rows,indent=2)+'\n')
with (D/'ac_results.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(rows,indent=2))
