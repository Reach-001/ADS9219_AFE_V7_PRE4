from pathlib import Path
import sys,json,numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from raw_io import parse
names,steps,_=parse(ROOT/'15_HPF30_STANDARD_AC.raw')
options=json.loads((Path(__file__).parent/'options.json').read_text())
def curve(d):
 return (d[:,names.index('v(adc_p)')]-d[:,names.index('v(adc_n)')])/d[:,names.index('v(src)')]
def cutoff(f,h):
 db=20*np.log10(abs(h));ref=np.interp(np.log(1.2e6),np.log(f),db)
 ids=np.flatnonzero((f[:-1]<1e5)&(db[:-1]<ref-3.01029995664)&(db[1:]>=ref-3.01029995664))
 i=ids[0]
 return float(np.exp(np.interp(ref-3.01029995664,db[i:i+2],np.log(f[i:i+2]))))
ref=curve(steps[0]);rows=[]
for i,(d,rr) in enumerate(zip(steps,options)):
 f=d[:,0].real;h=curve(d);hp=d[:,names.index('v(hpf)')]/d[:,names.index('v(hpf_feed)')]
 band=(f>=3e5)&(f<=1.2e6)
 rows.append(dict(option=i,resistors_ohm=rr,overall_lower_cutoff_hz=cutoff(f,h),hpf_only_cutoff_hz=cutoff(f,hp),gain_1p2MHz=float(np.exp(np.interp(np.log(1.2e6),np.log(f),np.log(abs(h))))),max_passband_gain_delta_db_vs_BOM=float(np.max(abs(20*np.log10(abs(h[band]/ref[band]))))),max_passband_phase_delta_deg_vs_BOM=float(np.max(abs(np.angle(h[band]/ref[band],deg=True)))),section_f0_hz=[float(1/(2*np.pi*4.7e-9*np.sqrt(a*b))) for a,b in [rr[:2],rr[2:]]],section_Q=[float(.5*np.sqrt(b/a)) for a,b in [rr[:2],rr[2:]]]))
(Path(__file__).parent/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
