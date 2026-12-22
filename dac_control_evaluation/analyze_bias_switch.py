from pathlib import Path
import sys,json,numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));from analyze import data,column,envelope,settling,safety,write_csv
m=json.loads((D/'bias_switch_inputs.json').read_text());n,ss=data('24_GAIN_SWITCH_BIAS');assert len(ss)==16;rows=[]
for i,(s,c) in enumerate(zip(ss,m)):
 t,amp,dc=envelope(n,s);fin=float(np.median(amp[t>160e-6]));rows.append(dict(case=i,**c,final_adc_vpp=fin,settle_1pct_us=settling(t,amp,fin,40e-6,.01*fin),settle_0p1pct_us=settling(t,amp,fin,40e-6,.001*fin),**safety(n,s)))
write_csv(D/'bias_switch_cases.csv',rows)
r={}
for cap,label in [(1e-9,'1nF'),(101e-9,'101nF')]:
 rr=[x for x in rows if x['cap_f']==cap];r[label]=dict(cases=len(rr),safe=sum(x['outside_recommended_points']==0 for x in rr),max_1pct_settle_us=max(x['settle_1pct_us'] for x in rr),max_0p1pct_settle_us=max(x['settle_0p1pct_us'] for x in rr),max_abs_adc_diff_v=max(x['max_abs_adc_diff_v'] for x in rr))
(D/'bias_switch_summary.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
