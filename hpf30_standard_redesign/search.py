"""Screen common E96 resistor combinations for the two 30-kHz high-pass sections."""
from pathlib import Path
import numpy as np,json
OUT=Path(__file__).resolve().parent
E96=np.array([100,102,105,107,110,113,115,118,121,124,127,130,133,137,140,143,147,150,154,158,162,165,169,174,178,182,187,191,196,200,205,210,215,221,226,232,237,243,249,255,261,267,274,280,287,294,301,309,316,324,332,340,348,357,365,374,383,392,402,412,422,432,442,453,464,475,487,499,511,523,536,549,562,576,590,604,619,634,649,665,681,698,715,732,750,768,787,806,825,845,866,887,909,931,953,976],dtype=float)
values=np.unique(np.r_[E96,E96*10]);C=4.7e-9
f=np.geomspace(5000,1.2e6,700);s=2j*np.pi*f
ref=[1042.6,1221.8,432,2949.53]
def h(rr):
 z=np.ones_like(s,dtype=complex)
 for a,b in [rr[:2],rr[2:]]:z*=s*s*a*b*C*C/(1+s*a*2*C+s*s*a*b*C*C)
 return z
reference=h(ref);pairs=[]
for r1base,r2base,qtarget in [(ref[0],ref[1],.541196100146),(ref[2],ref[3],1.30656296488)]:
 out=[]
 for a in values[(values>=r1base*.75)&(values<=r1base*1.25)]:
  for b in values[(values>=r2base*.75)&(values<=r2base*1.25)]:
   fc=1/(2*np.pi*C*np.sqrt(a*b));q=.5*np.sqrt(b/a)
   if abs(fc/30000-1)<.05 and abs(q/qtarget-1)<.05:out.append((a,b,fc,q))
 pairs.append(out)
candidates=[]
for x in pairs[0]:
 for y in pairs[1]:
  rr=list(x[:2]+y[:2]);z=h(rr)/reference;db=20*np.log10(abs(z));phase=np.angle(z,deg=True)
  # Match both transition-band shape and phase, rather than only the -3-dB point.
  score=float(np.max(abs(db))+.025*np.max(abs(phase)))
  candidates.append(dict(resistors=rr,score=score,max_gain_delta_db=float(max(abs(db))),max_phase_delta_deg=float(max(abs(phase))),f0=[x[2],y[2]],q=[x[3],y[3]]))
candidates.sort(key=lambda x:x['score'])
(OUT/'e96_candidates.json').write_text(json.dumps(candidates,indent=2)+'\n')
print('Pair counts',*[len(x) for x in pairs],'combinations',len(candidates))
print(json.dumps(candidates[:8],indent=2))
print('Best R1=1k',json.dumps(next(x for x in candidates if x['resistors'][0]==1000),indent=2))
