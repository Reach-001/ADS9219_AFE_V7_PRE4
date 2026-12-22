from pathlib import Path
import json
D=Path(__file__).resolve().parent;s=(D/'22_BIAS_RESET.cir').read_text();base=json.loads((D/'bias_candidate_inputs.json').read_text())['cases'][0]
rows=[]
for cap,tau in [(1e-9,.8e-6),(1e-9,1.6e-6),(101e-9,1.6e-6)]:
 for freq in [3e5,1.2e6]:
  for phase in [90,270]:rows.append(dict(**{k:v for k,v in base.items() if k not in ['cap_f']},cap_f=cap,tau_dac_s=tau,freq_hz=freq,phase_deg=phase))
def tab(k):return 'table(START,'+','.join(f'{i},{r[k]:.16g}' for i,r in enumerate(rows))+')'
s=s.replace('FSIG=1.2Meg','FSIG={'+tab('freq_hz')+'}').replace('TDAC=.8u','TDAC={'+tab('tau_dac_s')+'}')
start=s.index('.param CG=');end=s.index('.include ../gain_control.inc')
s=s[:start]+''.join('.param '+v+'={'+tab(k)+'}\n' for k,v in [('cap_f','CG'),('reset_r_ohm','RCLAMP'),('vneg_pull_v','VNEG_PULL'),('rpull_ohm','RPULL'),('v_final','VF'),('phase_deg','PHASE')])+'.param MUTE=0\n'+s[end:]
s=s.replace('sin(2*pi*FSIG*time)','sin(2*pi*FSIG*time+PHASE*pi/180)').replace('.step param START 0 5 1','.step param START 0 11 1').replace('.tran 0 240u 0 20n','.tran 0 180u 0 20n')
(D/'23_BIAS_PHASE_STRESS.cir').write_text(s)
(D/'bias_phase_inputs.json').write_text(json.dumps(rows,indent=2)+'\n')
