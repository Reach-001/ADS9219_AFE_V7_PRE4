from pathlib import Path
import csv,json,numpy as np
D=Path(__file__).resolve().parent;r=list(csv.DictReader((D/'static_all_cases.csv').open()));summary={}
for state in ['rounded_code_and_1uA','TUE_minus_9mV','TUE_plus_9mV','known_offset_compensation_demo']:
 rr=[x for x in r if x['state']==state];dv=np.array([float(x['estimated_pin_v'])-float(x['target_gpos_v']) for x in rr]);delta=100*(10**(49.9*dv/20)-1)
 summary[state]=dict(min_gain_change_pct_slope49p9=float(delta.min()),max_gain_change_pct_slope49p9=float(delta.max()),max_abs_gain_change_pct_slope52=float(np.max(abs(100*(10**(52*dv/20)-1)))))
minus=np.array([float(x['adc_vpp']) for x in r if x['state']=='TUE_minus_9mV']);plus=np.array([float(x['adc_vpp']) for x in r if x['state']=='TUE_plus_9mV']);slope=20*np.log10(plus/minus)/.018
summary['existing_AD8336_macro_local_slope_db_per_v']=dict(min=float(slope.min()),max=float(slope.max()))
(D/'datasheet_law_crosscheck.json').write_text(json.dumps(summary,indent=2)+'\n')
