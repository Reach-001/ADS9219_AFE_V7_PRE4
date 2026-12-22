from pathlib import Path
import json,math
D=Path(__file__).resolve().parent;m=json.loads((D/'inputs.json').read_text());rows=[]
for c in m['transitions']:
 d=dict(c)
 # Recompute from the intended pin targets, rather than the already rounded DAC outputs.
 hi=m['cases'][39]['gpos_target_v'];lo=m['cases'][45]['gpos_target_v']
 for key,v in [('v_initial',lo if c['direction']=='up' else hi),('v_final',hi if c['direction']=='up' else lo)]:
  cmd=v+(v+5)*100.5/4700+100.5e-6;code=math.floor((cmd+3)*65536/6+.5);d[key]=-3+6*code/65536
 rows.append(d)
def tab(k):return 'table(DYN,'+','.join(f'{i},{r[k]:.16g}' for i,r in enumerate(rows))+')'
s=(D/'18_GAIN_SWITCH.cir').read_text()
import re
for key,p in [('v_initial','VI'),('v_final','VF')]:s=re.sub(r'^\.param '+p+r'=\{.*\}$','.param '+p+'={'+tab(key)+'}',s,flags=re.M)
s=s.replace('Ictrl gpos 0 1u','Ictrl gpos 0 1u\nVpull neg_pull 0 -5\nRpull gpos neg_pull 4.7k')
(D/'24_GAIN_SWITCH_BIAS.cir').write_text(s)
(D/'bias_switch_inputs.json').write_text(json.dumps(rows,indent=2)+'\n')
