from pathlib import Path
import sys,json,csv,math
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;sys.path.insert(0,str(R))
from raw_io import parse
meta=json.loads((D/'inputs.json').read_text())
def write_csv(path,rows):
 if rows:
  with path.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def q(v):return -3+6/65536*max(0,min(65535,math.floor((v+3)*65536/6+.5)))
def data(stem):return parse(D/(stem+'.raw'))[:2]
def column(names,d,node):return d[:,names.index('v('+node+')')].real

def static():
 n,ss=data('17_STATIC_DAC');assert len(ss)==260
 gains=np.array([abs((s[-1,n.index('v(adc_p)')]-s[-1,n.index('v(adc_n)')])/s[-1,n.index('v(src)')]) for s in ss]).reshape(5,52)
 rows=[]
 for state,label in enumerate(meta['static_states']):
  for j,c in enumerate(meta['cases']):
   target=c['gpos_target_v'];off=[0,0,-.009,.009,.009][state];ib=0 if state==0 else 1e-6
   setpoint=target-(off-100.5*ib if state==4 else 0)
   code=max(0,min(65535,math.floor((setpoint+3)*65536/6+.5)))
   rows.append(dict(state=label,case=j,hpf=c['hpf'],range=c['range'],gain=c['gain'],vin_vpp=c['vin_vpp'],target_gpos_v=target,code_decimal=code,code_hex=f'0x{code:04X}',dac_ideal_v=q(setpoint),assumed_offset_v=off,estimated_pin_v=(target if state==0 else q(setpoint)+off)-100.5*ib,adc_vpp=gains[state,j]*c['vin_vpp'],gain_change_pct_vs_ideal=100*(gains[state,j]/gains[0,j]-1)))
 write_csv(D/'static_all_cases.csv',rows)
 nominal=[r for r in rows if r['state']==meta['static_states'][1]]
 write_csv(D/'fpga_nominal_codes.csv',nominal)
 stats={}
 for state,label in enumerate(meta['static_states']):
  rr=[r for r in rows if r['state']==label]
  stats[label]=dict(max_abs_gain_change_pct=float(max(abs(r['gain_change_pct_vs_ideal']) for r in rr)),min_adc_vpp=float(min(r['adc_vpp'] for r in rr)),max_adc_vpp=float(max(r['adc_vpp'] for r in rr)),within_1pct_vs_ideal=int(sum(abs(r['gain_change_pct_vs_ideal'])<=1 for r in rr)))
 result=dict(states=stats,code_min=min(r['code_decimal'] for r in nominal),code_max=max(r['code_decimal'] for r in nominal),lsb_v=6/65536)
 (D/'static_summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
 return result

def safety(n,s,mask=None):
 if mask is None:mask=np.ones(len(s),bool)
 p=column(n,s,'adc_p')[mask];m=column(n,s,'adc_n')[mask];vcm=column(n,s,'vcm_adc')[mask];cm=(p+m)/2;diff=p-m
 return dict(max_abs_adc_diff_v=float(max(abs(diff))),max_leg_deviation_from_vcmout_v=float(max(max(abs(p-vcm)),max(abs(m-vcm)))),max_cm_tracking_error_v=float(max(abs(cm-vcm))),outside_recommended_points=int(np.sum((abs(diff)>3.2)|(abs(p-vcm)>1.6)|(abs(m-vcm)>1.6)|(abs(cm-vcm)>.07))))

def envelope(n,s):
 dt=10e-9;t=np.arange(0,s[-1,0].real+dt/4,dt);x=np.arange(round(2/1.2e6/dt))*dt
 X=np.column_stack([np.sin(2*np.pi*1.2e6*x),np.cos(2*np.pi*1.2e6*x),np.ones(len(x)),(x-x.mean())/(x[-1]-x[0])]);P=np.linalg.pinv(X)
 y=np.interp(t,s[:,0].real,column(n,s,'adc_p')-column(n,s,'adc_n'))
 coeff=[np.convolve(y,v[::-1],mode='valid') for v in P]
 end=t[len(x)-1:];amp=2*np.hypot(coeff[0],coeff[1]);return end,amp,coeff[2]

def settling(t,y,target,ts,tol):
 use=t>=ts;tt=t[use];bad=abs(y[use]-target)>tol
 ids=np.flatnonzero(bad)
 if not len(ids):return 0.
 i=ids[-1]+1
 return float((tt[i]-ts)*1e6) if i<len(tt) else None

def transitions():
 n,ss=data('18_GAIN_SWITCH');assert len(ss)==16;rows=[];trace=[]
 for i,(s,c) in enumerate(zip(ss,meta['transitions'])):
  t,amp,dc=envelope(n,s);ts=c['ts_s'];fin=float(np.median(amp[t>160e-6]));ini=float(np.median(amp[(t>20e-6)&(t<35e-6)]));vfin=c['v_final']-100.5e-6
  rr=dict(case=i,**c,initial_adc_vpp=ini,final_adc_vpp=fin,adc_amplitude_1pct_settle_us=settling(t,amp,fin,ts,.01*fin),adc_amplitude_0p1pct_settle_us=settling(t,amp,fin,ts,.001*fin),control_1p74mV_settle_us=settling(s[:,0].real,column(n,s,'gpos'),vfin,ts,.00174),max_envelope_vpp=float(max(amp[t>=ts])),**safety(n,s))
  rows.append(rr)
  if c['direction']=='up' and c['tau_dac_s']==.8e-6 and c['glitch_pk_v']==0:
   np.savez(D/('trace_'+('fast' if c['cap_f']<1e-8 else 'slow')+'.npz'),time=s[:,0].real,gpos=column(n,s,'gpos'),adc_p=column(n,s,'adc_p'),adc_n=column(n,s,'adc_n'),envelope_time=t,envelope_vpp=amp,offset=dc)
 write_csv(D/'gain_switch_cases.csv',rows)
 stats={}
 for cap,label in [(1e-9,'1nF'),(101e-9,'101nF')]:
  group=[r for r in rows if r['cap_f']==cap];nom=[r for r in group if r['tau_dac_s']==.8e-6 and r['glitch_pk_v']==0]
  stats[label]=dict(max_1pct_settle_us=max(r['adc_amplitude_1pct_settle_us'] for r in group if r['adc_amplitude_1pct_settle_us'] is not None),max_0p1pct_settle_us=max(r['adc_amplitude_0p1pct_settle_us'] for r in group if r['adc_amplitude_0p1pct_settle_us'] is not None),nominal_1pct_settle_us=max(r['adc_amplitude_1pct_settle_us'] for r in nom),nominal_0p1pct_settle_us=max(r['adc_amplitude_0p1pct_settle_us'] for r in nom),safe_cases=sum(r['outside_recommended_points']==0 for r in group),total_cases=len(group),unsettled_cases=sum(r['adc_amplitude_1pct_settle_us'] is None for r in group))
 (D/'switch_summary.json').write_text(json.dumps(stats,indent=2)+'\n');print(json.dumps(stats,indent=2));return stats

def reset():
 n,ss=data('19_DAC_RESET');assert len(ss)==4;rows=[]
 for i,(s,c) in enumerate(zip(ss,meta['startup'])):
  t=s[:,0].real;diff=column(n,s,'adc_p')-column(n,s,'adc_n')
  rr=dict(case=i,**c,**safety(n,s),post_enable_20us_max_abs_diff_v=float(max(abs(diff[t>=160e-6]))))
  bad=(abs(diff)>3.2);rr['last_diff_overrange_us']=float(t[bad][-1]*1e6) if bad.any() else None
  rows.append(rr)
  if c['cap_f']==1e-9:np.savez(D/('reset_'+('muted' if c['source_mute'] else 'unmuted')+'.npz'),time=t,gpos=column(n,s,'gpos'),adc_diff=diff)
 write_csv(D/'reset_cases.csv',rows);(D/'reset_summary.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2));return rows

def ripple():
 n,ss=data('20_CONTROL_RIPPLE');assert len(ss)==2;rows=[]
 for i,s in enumerate(ss):
  sel=(s[:,0].real>=100e-6)&(s[:,0].real<=240e-6);t=s[sel,0].real
  # Uniform resampling prevents adaptive simulator timesteps biasing the fit.
  tt=np.arange(100e-6,240e-6,10e-9);X=np.column_stack([v for f in [1.1e6,1.2e6,1.3e6] for v in [np.sin(2*np.pi*f*tt),np.cos(2*np.pi*f*tt)]]+[np.ones(len(tt)),(tt-tt.mean())/(tt[-1]-tt[0])])
  y=np.interp(tt,s[:,0].real,column(n,s,'adc_p')-column(n,s,'adc_n'));coef=np.linalg.lstsq(X,y,rcond=None)[0];amps=np.hypot(coef[0:6:2],coef[1:6:2]);carrier=amps[1]
  G=np.column_stack([np.sin(2*np.pi*100e3*tt),np.cos(2*np.pi*100e3*tt),np.ones(len(tt))]);gg=np.linalg.lstsq(G,np.interp(tt,s[:,0].real,column(n,s,'gpos')),rcond=None)[0]
  rr=dict(case=i,cap_f=[1e-9,101e-9][i],injected_rms_v=15e-6,gpos_ripple_rms_v=float(np.hypot(*gg[:2])/np.sqrt(2)),lower_sideband_dbc=float(20*np.log10(amps[0]/carrier)),upper_sideband_dbc=float(20*np.log10(amps[2]/carrier)),carrier_adc_vpp=float(carrier*2))
  rows.append(rr)
 write_csv(D/'ripple_cases.csv',rows);(D/'ripple_summary.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2));return rows

if __name__=='__main__':
 action=sys.argv[1] if len(sys.argv)>1 else 'all'
 if action=='static':static()
 elif action=='switch':transitions()
 elif action=='reset':reset()
 elif action=='ripple':ripple()
 elif action=='all':
  result=dict(static=static(),switch=transitions(),reset=reset(),ripple=ripple());(D/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
