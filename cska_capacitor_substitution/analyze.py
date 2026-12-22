from pathlib import Path
import sys,json,numpy as np,csv
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R))
from raw_io import parse
n,steps,_=parse(R/'25_CSKA_ALTERNATIVES_AC.raw');values=[4.7,5.1,4.3,3.9,.01,5.6]
def curve(s,a,b=None):
 y=s[:,n.index('v('+a+')')]
 return y if b is None else y/s[:,n.index('v('+b+')')]
def interp(f,h,at):return np.interp(np.log(at),np.log(f),abs(h))
def upper(f,h,reference_freq):
 db=20*np.log10(abs(h));ref=np.interp(np.log(reference_freq),np.log(f),db)
 ids=np.flatnonzero((f[:-1]>1.2e6)&(db[:-1]>ref-3.01029995664)&(db[1:]<=ref-3.01029995664))
 if not len(ids):return None
 i=ids[0];return float(np.exp(np.interp(ref-3.01029995664,db[i:i+2][::-1],np.log(f[i:i+2])[::-1])))
ref=(curve(steps[0],'adc_p')-curve(steps[0],'adc_n'))/curve(steps[0],'src')
rows=[]
for i,(s,small) in enumerate(zip(steps,values)):
 f=s[:,0].real;h=(curve(s,'adc_p')-curve(s,'adc_n'))/curve(s,'src');lp=curve(s,'sk_out','gain_device_out');band=(f>=3e5)&(f<=1.2e6)
 rows.append(dict(option=i,c_small_pf=small,c_total_pf=120+small,total_c_change_pct=100*((120+small)/124.7-1),lp_cutoff_ref100k_hz=upper(f,lp,1e5),chain_cutoff_ref300k_hz=upper(f,h,3e5),chain_gain_1p2M_change_pct=float(100*(interp(f,h,1.2e6)/interp(f,ref,1.2e6)-1)),max_band_gain_change_pct=float(max(abs(100*(abs(h[band]/ref[band])-1)))),max_band_phase_change_deg=float(max(abs(np.angle(h[band]/ref[band],deg=True))))))
with (D/'comparison.csv').open('w',newline='') as fh:
 w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(D/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
