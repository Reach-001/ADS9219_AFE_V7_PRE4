from pathlib import Path
import sys,json,hashlib
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]))
from raw_io import parse
cases=['low_input_300mA','high_input_300mA','derated_high_temp','startup_resistive','load_step','overload_1A_pulse']; results={}
for case in cases:
 p=root/(case+'.raw'); log=(root/(case+'.log')).read_text(errors='replace')
 if 'Total elapsed time:' not in log or any(x in log.lower() for x in ('fatal error','error:')): raise RuntimeError(case+' did not finish cleanly')
 n,steps,_=parse(p); a=steps[0]; t=a[:,0]; assert t[-1]>=.003999 and np.isfinite(a).all()
 def v(name):return a[:,n.index(name)]
 mask=t>=t[-1]-.0002; dt=np.linspace(t[-1]-.0002,t[-1],20001); out=v('v(vneg)');steady=np.interp(dt,t,out)
 m={'steady_mean_v':float(steady.mean()),'steady_min_v':float(out[mask].min()),'steady_max_v':float(out[mask].max()),'steady_pp_v':float(np.ptp(out[mask])), 'all_vneg_min_v':float(out.min()),'all_vneg_max_v':float(out.max()),'sw_max_v':float(v('v(sw)').max()),'x_min_v':float(v('v(x)').min()),'l1_peak_abs_a':float(np.max(np.abs(v('i(l1)')))),'l2_peak_abs_a':float(np.max(np.abs(v('i(l2)')))),'diode_peak_a':float(v('i(d1)').max()),'input_peak_a':float(np.max(np.abs(v('i(v1)')))), 'netlist_sha256':hashlib.sha256((root/(case+'.cir')).read_bytes()).hexdigest()}
 if case in ('load_step','overload_1A_pulse'):
  for label,start,end in [('load_up',.003,.0035),('load_down',.0035,t[-1]+1e-12)]:
   idx=(t>=start)&(t<end); y=out[idx]; tt=t[idx]; bad=np.abs(y+6.2)>.062
   last=tt[bad][-1]-start if bad.any() else 0
   m[label]={'min_v':float(y.min()),'max_v':float(y.max()), 'last_outside_1pct_us':float(last*1e6), 'within_1pct_at_end':bool(not bad[-1])}
 results[case]=m
(root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
for case,m in results.items():
 print(case,'steady',round(m['steady_mean_v'],4),'V, pp',round(1000*m['steady_pp_v'],2),'mV, L1/L2 peak',round(m['l1_peak_abs_a'],3),round(m['l2_peak_abs_a'],3),'A, SW max',round(m['sw_max_v'],2),'V')
 if 'load_up' in m: print('  transitions',m['load_up'],m['load_down'])
