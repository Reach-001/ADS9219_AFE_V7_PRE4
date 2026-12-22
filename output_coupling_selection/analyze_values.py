from pathlib import Path
import sys,json,csv,numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R))
from raw_io import parse
n,ss,_=parse(R/'27_OUTPUT_COUPLING_VALUES_AC.raw');values=[68,47,22,10,100,4.7,1]
def v(s,node):return s[:,n.index('v('+node+')')]
def lower(f,h):
 db=20*np.log10(abs(h));target=np.interp(np.log(1e5),np.log(f),db)-3.01029995664
 ids=np.flatnonzero((f[:-1]<2e4)&(db[:-1]<target)&(db[1:]>=target));i=ids[0]
 return float(np.exp(np.interp(target,db[i:i+2],np.log(f[i:i+2]))))
ref=(v(ss[0],'adc_p')-v(ss[0],'adc_n'))/v(ss[0],'src');rows=[]
for s,c in zip(ss,values):
 f=s[:,0].real;h=(v(s,'adc_p')-v(s,'adc_n'))/v(s,'src');hc=(v(s,'gain_out')-v(s,'ref_in'))/(v(s,'sk_out')-v(s,'inv_out'));ratio=h/ref;band=(f>=3e5)&(f<=1.2e6)
 rows.append(dict(cap_uf=c,coupling_lower_cutoff_hz=lower(f,hc),whole_chain_lower_cutoff_hpf0_hz=lower(f,h),gain_1p2M_change_pct=float(np.interp(np.log(1.2e6),np.log(f),100*(abs(ratio)-1))),max_gain_change_pct_300k_1p2M=float(max(abs(100*(abs(ratio[band])-1)))),max_phase_change_deg_300k_1p2M=float(max(abs(np.angle(ratio[band],deg=True)))),gain_change_pct_at_10k=float(np.interp(np.log(1e4),np.log(f),100*(abs(ratio)-1))),phase_change_deg_at_10k=float(np.interp(np.log(1e4),np.log(f),np.angle(ratio,deg=True)))))
(D/'value_comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
with (D/'value_comparison.csv').open('w',newline='') as fh:
 w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(rows,indent=2))
