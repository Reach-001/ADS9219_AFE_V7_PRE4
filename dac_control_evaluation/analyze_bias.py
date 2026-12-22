from pathlib import Path
import sys,json,csv,math,numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));from analyze import data,column,safety,write_csv
m=json.loads((D/'inputs.json').read_text());bm=json.loads((D/'bias_candidate_inputs.json').read_text())
n,ss=data('21_BIAS_STATIC');assert len(ss)==52
n0,s0=data('17_STATIC_DAC');rows=[]
for i,(s,c) in enumerate(zip(ss,m['cases'])):
 gain=abs((s[-1,n.index('v(adc_p)')]-s[-1,n.index('v(adc_n)')])/s[-1,n.index('v(src)')]);ref=abs((s0[i][-1,n0.index('v(adc_p)')]-s0[i][-1,n0.index('v(adc_n)')])/s0[i][-1,n0.index('v(src)')])
 vt=c['gpos_target_v'];vset=vt+(vt+5)*100.5/4700+100.5e-6;code=math.floor((vset+3)*65536/6+.5)
 rows.append(dict(case=i,range=c['range'],hpf=c['hpf'],gain=c['gain'],target_gpos_v=vt,dac_setpoint_v=vset,code=code,code_hex=f'0x{code:04X}',adc_vpp=float(gain*c['vin_vpp']),gain_change_pct_vs_ideal=float(100*(gain/ref-1))))
write_csv(D/'bias_candidate_codes.csv',rows)
n,ss=data('22_BIAS_RESET');assert len(ss)==6;rr=[]
for i,(s,c) in enumerate(zip(ss,bm['cases'])):
 t=s[:,0].real;gp=column(n,s,'gpos');row=dict(case=i,**c,**safety(n,s),initial_gpos_v=float(gp[0]),max_gpos_after_release_v=float(max(gp[t>=40e-6])))
 rr.append(row)
write_csv(D/'bias_candidate_reset.csv',rr)
result=dict(static_max_abs_gain_change_pct=max(abs(x['gain_change_pct_vs_ideal']) for x in rows),reset_safe_cases=sum(x['outside_recommended_points']==0 for x in rr),reset_total_cases=len(rr),reset=rr)
(D/'bias_candidate_summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
