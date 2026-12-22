from pathlib import Path
import json,math
D=Path(__file__).resolve().parent
m=json.loads((D/'inputs.json').read_text())
def q(v):return -3+6/65536*max(0,min(65535,math.floor((v+3)*65536/6+.5)))
s=(D/'17_STATIC_DAC.cir').read_text()
s=s.replace('.param CASE={mod(SIM,52)} DAC_STATE={floor(SIM/52)}','.param DAC_STATE=0')
start=s.index('.param VOFF=');end=s.index('.include ../gain_control.inc')
s=s[:start]+'.param RPULL=4.7k VNEG_PULL=-5 IB_EXT=1u\n.param VSET={VTGT+(VTGT-VNEG_PULL)*(RGAIN+ROUTDAC)/RPULL+IB_EXT*(RGAIN+ROUTDAC)}\n.param DAC_CODE={limit(floor((VSET+3)*65536/6+.5),0,65535)}\n.param DAC_V={-3+6*DAC_CODE/65536}\n'+s[end:]
s=s.replace('.step param SIM 0 259 1','.step param CASE 0 51 1')
s=s.replace('Ictrl gpos 0 {IB_EXT}','Ictrl gpos 0 {IB_EXT}\nVpull neg_pull 0 {VNEG_PULL}\nRpull gpos neg_pull {RPULL}')
(D/'21_BIAS_STATIC.cir').write_text(s)
rows=[];target=m['cases'][51]['gpos_target_v']
for cap in [1e-9,101e-9]:
 for clamp,vneg,rpull in [(500,-4.75,4747),(1000,-5,4700),(1500,-5.25,4653)]:
  command=target+(target-vneg)*100.5/rpull+100.5e-6
  rows.append(dict(cap_f=cap,reset_r_ohm=clamp,vneg_pull_v=vneg,rpull_ohm=rpull,v_final=q(command),source_mute=0,ts_s=40e-6,vin_vpp=20))
s=(D/'19_DAC_RESET.cir').read_text()
start=s.index('.param CG=');end=s.index('.include ../gain_control.inc')
def tab(key):return 'table(START,'+','.join(f'{i},{c[key]:.16g}' for i,c in enumerate(rows))+')'
s=s[:start]+''.join('.param '+v+'={'+tab(k)+'}\n' for k,v in [('cap_f','CG'),('reset_r_ohm','RCLAMP'),('vneg_pull_v','VNEG_PULL'),('rpull_ohm','RPULL'),('v_final','VF')])+'.param MUTE=0\n'+s[end:]
s=s.replace('if(time<TS,1k,.5)','if(time<TS,RCLAMP,.5)')
s=s.replace('Ictrl gpos 0 1u','Ictrl gpos 0 1u\nVpull neg_pull 0 {VNEG_PULL}\nRpull gpos neg_pull {RPULL}')
s=s.replace('.step param START 0 3 1','.step param START 0 5 1')
(D/'22_BIAS_RESET.cir').write_text(s)
(D/'bias_candidate_inputs.json').write_text(json.dumps(dict(rpull_nom_ohm=4700,cases=rows,assumptions='Reset clamp 500/1000/1500 ohm is an assumed stress sweep, not a vendor tolerance specification. -5V pull rail +/-5% and 4.7k +/-1% are circuit assumptions. All IC supply rails remain ideal +/-5V.'),indent=2)+'\n')
print('Generated bias candidate: 52 static combinations and 6 reset stress cases.')
