from pathlib import Path
import json,sys,hashlib
import numpy as np
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root.parents[1]));from raw_io import parse
items=['independent','k090','k099']; results={}
for key in items:
 results[key]={}
 for kind in ['static','step']:
  p=root/f'{key}_{kind}.raw';lg=(root/f'{key}_{kind}.log').read_text(errors='replace')
  if 'Total elapsed time:' not in lg or any(q in lg.lower() for q in ('fatal error','error:','time step too small')): raise RuntimeError(f'{p} failed/incomplete')
  names,steps,_=parse(p);a=steps[0];t=a[:,0];assert len(steps)==1 and np.isfinite(a).all() and t[-1]>= (.003999 if kind=='static' else .007999)
  def v(s):return a[:,names.index(s)]
  t0=t[-1]-.0002; grid=np.linspace(t0,t[-1],30000); mask=(t>=t0); out=v('v(vneg)'); y=np.interp(grid,t,out); m={}
  m['output_mean_v']=float(np.mean(y));m['output_pp_mv']=float(np.ptp(out[mask])*1000)
  for coil in ['i(l1)','i(l2)']:
   z=v(coil);zz=np.interp(grid,t,z);m[coil]={'mean_a':float(zz.mean()),'pp_a':float(np.ptp(z[mask])),'rms_a':float(np.sqrt(np.mean(zz**2))),'peak_abs_a':float(np.max(np.abs(z)))}
  m['switch_peak_v']=float(v('v(sw)').max());m['diode_peak_a']=float(v('i(d1)').max());m['input_current_mean_a']=float(-np.mean(np.interp(grid,t,v('i(v1)')))); m['startup_output_positive_peak_v']=float(np.max(out));m['input_sha256']=hashlib.sha256((root/f'{key}_{kind}.cir').read_bytes()).hexdigest()
  if kind=='static':
   m['input_power_w']=12*m['input_current_mean_a'];m['load_power_w']=.164*abs(m['output_mean_v']);m['efficiency_est']=m['load_power_w']/m['input_power_w']
  if kind=='step':
   pre=(t>=.0049)&(t<.005); m['pre_step_mean_v']=float(np.interp(np.linspace(.0049,.005,10000),t,out).mean()); m['pre_step_pp_mv']=float(np.ptp(out[pre])*1000)
   for label,start,end in [('up',.005,.0055),('down',.0055,t[-1]+1e-12)]:
    idx=(t>=start)&(t<end); yy=out[idx];tt=t[idx];bad=np.abs(yy+6.24)>.0624
    m[label]={'min_v':float(yy.min()),'max_v':float(yy.max()),'last_outside_1pct_us':float((tt[bad][-1]-start)*1e6 if bad.any() else 0),'within_at_end':bool(not bad[-1])}
  results[key][kind]=m
(root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
for k,m in results.items():
 x=m['static'];z=m['step'];print(k,'static:',round(x['output_mean_v'],4),round(x['output_pp_mv'],3),'mVpp','L1/L2 ripple A',round(x['i(l1)']['pp_a'],4),round(x['i(l2)']['pp_a'],4),'eta',round(x['efficiency_est']*100,2),'%')
 print(' step',z['up'],z['down'])
