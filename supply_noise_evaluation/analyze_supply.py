from pathlib import Path
import sys,json
import numpy as np
from scipy.interpolate import interp1d
from scipy.signal import welch,csd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from raw_io import parse
names,steps,_=parse(ROOT/'29_FOUR_CHANNEL_SUPPLY_TRAN.raw'); x=steps[0]; t=x[:,0]; end=t[-1]; window=200e-6
sel=(t>=end-window); tt=t[sel]
if len(tt)<100: raise RuntimeError('insufficient steady data')
result={}
for k in ('v(p7)','v(n7)','v(vp5)','v(vn5)'):
 y=x[sel,names.index(k)]; half=len(y)//2
 result[k]={'mean_v':float(np.mean(y)), 'peak_to_peak_v':float(np.ptp(y)), 'mean_first_half_v':float(np.mean(y[:half])),'mean_last_half_v':float(np.mean(y[half:]))}
# Uniform 50MHz samples, detrended PSD; total linear response includes cross-spectrum.
fs=50e6; grid=np.arange(end-window,end,1/fs)
p=np.interp(grid,t,x[:,names.index('v(vp5)')]); n=np.interp(grid,t,x[:,names.index('v(vn5)')]); p-=p.mean();n-=n.mean()
f,P=welch(p,fs=fs,nperseg=len(p),window='hann',detrend='constant'); _,N=welch(n,fs=fs,nperseg=len(n),window='hann',detrend='constant'); _,PN=csd(p,n,fs=fs,nperseg=len(p),window='hann',detrend='constant')
ns,ss,_=parse(ROOT/'28_SUPPLY_INJECTION_AC.raw'); h=[]
for a in ss[2:4]:
 d=a[:,ns.index('v(adc_p)')]-a[:,ns.index('v(adc_n)')]; fr=a[:,0].real
 h.append(interp1d(fr,d, bounds_error=False,fill_value=0)(f))
# scipy csd(P,N) = conj(P)*N
cross=2*np.real(np.conj(h[0])*h[1]*PN)
psd=np.maximum(0,abs(h[0])**2*P+abs(h[1])**2*N+cross)
mask=(f>=100)&(f<=1.2e6)
rms=np.sqrt(np.trapezoid(psd[mask],f[mask])); base=16.9653010224e-6*(.399995/.0005); signal=.399995/(2*np.sqrt(2)); snr=20*np.log10(signal/np.sqrt(base**2+rms**2))
result['analysis']={'end_s':float(end),'window_s':window,'fs_hz':fs,'adc_ripple_estimate_vrms':float(rms),'baseline_output_vrms':float(base),'estimated_snr_db':float(snr),'assumptions':'Linear model, 10k high-pass, R0/G0, static current loads; ideal 1.2MHz digital passband; deterministic transient ripple only; no alias >10MHz; no LDO stochastic noise.'}
(ROOT/'supply_noise_evaluation'/'supply_results.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
