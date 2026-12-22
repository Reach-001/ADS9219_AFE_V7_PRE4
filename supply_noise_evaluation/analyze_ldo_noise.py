from pathlib import Path
import sys,json
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from raw_io import parse
ns,steps,_=parse(ROOT/'28_SUPPLY_INJECTION_AC.raw')
results={}
for i,filename in enumerate(['30_LDO_POS_NOISE.raw','31_LDO_NEG_NOISE.raw']):
 names,s,_=parse(ROOT/filename); a=s[0]; f=a[:,0].real; noise=a[:,names.index('v(onoise)')];mask=(f>=100)&(f<=1.2e6)
 b=steps[2+i]; H=b[:,ns.index('v(adc_p)')]-b[:,ns.index('v(adc_n)')]; h=np.interp(f[mask],b[:,0].real,abs(H)); ff=f[mask]; d=noise[mask]
 results[['positive','negative'][i]]={'rail_vrms_100hz_1_2mhz':float(np.sqrt(np.trapezoid(d*d,ff))),'adc_vrms_estimate':float(np.sqrt(np.trapezoid((d*h)**2,ff)))}
base=16.9653010224e-6*(.399995/.0005); sig=.399995/(2*np.sqrt(2)); extra=sum(x['adc_vrms_estimate']**2 for x in results.values());results['independent_noise_approx_snr_db']=float(20*np.log10(sig/np.sqrt(base**2+extra)))
(ROOT/'supply_noise_evaluation'/'ldo_noise_results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
