from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.signal import welch
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root.parents[1]));from raw_io import parse
cases=['nom_164mA','corner_low_300mA','corner_high_300mA','startup_resistive','step_50_300','step_164_1000']; result={}
for case in cases:
 p=root/(case+'.cir'); log=p.with_suffix('.log').read_text(errors='replace');
 if 'Total elapsed time:' not in log or any(x in log.lower() for x in ('fatal error','error:','time step too small')):raise RuntimeError(f'failed {case}')
 n,s,_=parse(p.with_suffix('.raw'));a=s[0];t=a[:,0]; assert len(s)==1 and np.isfinite(a).all() and t[-1]>= (.007999 if case.startswith('step_') else .003999)
 def col(name):return a[:,n.index(name)]
 m=t>=t[-1]-.0002; grid=np.linspace(t[-1]-.0002,t[-1],30000);out=col('v(vneg)'); y=np.interp(grid,t,out);d={'netlist_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'output_mean_v':float(y.mean()),'output_pp_mv':float(np.ptp(out[m])*1e3),'vneg_start_positive_v':float(out.max()),'startup_negative_min_v':float(out[t<.004].min()),'switch_max_v':float(col('v(sw)').max()),'fly_cap_peak_abs_v':float(np.max(np.abs(col('v(sw)')-col('v(x)')))),'diode_peak_a':float(col('i(d1)').max())}
 for coil in ('i(l1)','i(l2)'):
  z=col(coil); zz=np.interp(grid,t,z);d[coil]={'window_mean_a':float(zz.mean()),'window_rms_a':float(np.sqrt(np.mean(zz**2))),'window_pp_a':float(np.ptp(z[m])),'all_peak_abs_a':float(np.max(np.abs(z)))}
 if case == 'nom_164mA':
  fs=50e6; uniform=np.arange(t[-1]-.0002,t[-1],1/fs);u=np.interp(uniform,t,out); ff,ps=welch(u,fs=fs,nperseg=len(u),window='hann',detrend='linear');sel=(ff>=300e3)&(ff<=1.2e6);d['band_300k_1p2m_vrms']=float(np.sqrt(np.trapezoid(ps[sel],ff[sel])));d['spectral_resolution_hz']=float(ff[1]-ff[0])
 if case.startswith('step_'):
  d['pre_step_mean_v']=float(np.interp(np.linspace(.0049,.005,10000),t,out).mean())
  for label,start,end in [('up',.005,.0055),('down',.0055,t[-1]+1e-12)]:
   ind=(t>=start)&(t<end);v=out[ind];tt=t[ind];b=np.abs(v+6.24)>.0624
   d[label]={'min_v':float(v.min()),'max_v':float(v.max()),'last_outside_1pct_us':float((tt[b][-1]-start)*1e6 if b.any() else 0),'within_at_end':bool(not b[-1])}
 result[case]=d
(root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
for c,d in result.items():
 print(c,round(d['output_mean_v'],5),'V',round(d['output_pp_mv'],3),'mVpp', 'peaks',round(d['i(l1)']['all_peak_abs_a'],3),round(d['i(l2)']['all_peak_abs_a'],3),'A','start_pos',round(d['vneg_start_positive_v'],4))
 if 'up' in d: print('  steps:',d['up'],d['down'])
