from pathlib import Path
import sys,json
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));from analyze import data,column,safety,write_csv
m=json.loads((D/'bias_phase_inputs.json').read_text());n,ss=data('23_BIAS_PHASE_STRESS');assert len(ss)==len(m);rows=[]
for i,(s,c) in enumerate(zip(ss,m)):
 t=s[:,0].real;gp=column(n,s,'gpos');rows.append(dict(case=i,**c,**safety(n,s),max_gpos_after_release_v=float(max(gp[t>=40e-6]))))
write_csv(D/'bias_phase_cases.csv',rows)
r=dict(total=len(rows),safe=sum(x['outside_recommended_points']==0 for x in rows),max_abs_adc_diff_v=max(x['max_abs_adc_diff_v'] for x in rows),cases=rows)
(D/'bias_phase_summary.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k!='cases'},indent=2))
for x in rows:
 if x['outside_recommended_points']:print(x)
