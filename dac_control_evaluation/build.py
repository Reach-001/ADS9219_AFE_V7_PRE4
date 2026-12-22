from pathlib import Path
import re,json,hashlib,math
D=Path(__file__).resolve().parent;R=D.parent
cases=json.loads((R/'cases.json').read_text())
gain=(R/'gain_control.inc').read_text().split(')+g,',1)[1].split(')',1)[0]
a=list(map(float,gain.split(',')));lookup={int(a[i]):a[i+1] for i in range(0,len(a),2)}
for c in cases:c['gpos_target_v']=lookup[32*c['range']+8*c['hpf']+c['gain']]
raw=(R/'results/pcb_svg_source.net.txt').read_text()
body=[]
for line in raw.splitlines():
 line=line.split(';')[0].strip().replace('§','').replace('µ','u')
 if re.match(r'^[RCLVIBEGFHDQMSX]\S*\s',line) and not line.startswith(('Vae ','Vgpos ')):body.append(line)
assert len([l for l in body if l.startswith('XU6 ')])==1
includes=re.findall(r'^\.include (.*)$',(R/'core.inc').read_text(),re.M)
body+='\n'.join('.include ../'+x for x in includes).splitlines()
(D/'native_core_snapshot.inc').write_text('* Current V7 native electrical snapshot; only Vae and Vgpos are supplied by each deck.\n'+'\n'.join(body)+'\n')
params=(R/'base_params.inc').read_text()
funcs='\n.include ../gain_control.inc\n.include native_core_snapshot.inc\n'
base='* AD5761R control path evaluation; datasheet-informed behavioural model, not vendor SPICE.\n'+params
opts='\n.options plotwinsize=0 numdgt=15\n'
save='.save V(src) V(gpos) V(dac_out) V(dac_state) V(adc_p) V(adc_n) V(vcm_adc) V(pre_in) V(gain_device_out)\n'
def table(key):return 'table(CASE,'+','.join(f"{i},{c[key]:.16g}" for i,c in enumerate(cases))+')'
def q(v):return -3+6/65536*max(0,min(65535,math.floor((v+3)*65536/6+.5)))
static_states=['ideal_control','rounded_code_and_1uA','TUE_minus_9mV','TUE_plus_9mV','known_offset_compensation_demo']
s=base+'.param CASE={mod(SIM,52)} DAC_STATE={floor(SIM/52)}\n'
s+='.param RANGE_SEL={'+table('range')+'} HPF_SEL={'+table('hpf')+'} GAIN_SEL={'+table('gain')+'} VIN_PK={'+table('vin_vpp')+'/2}\n'
s+='.param VTGT={VGAIN_SELECT(GAIN_SEL,HPF_SEL)} RGAIN=100 ROUTDAC=.5\n'
s+='.param VOFF={table(DAC_STATE,0,0,1,0,2,-9m,3,9m,4,9m)} IB_EXT={if(DAC_STATE==0,0,1u)}\n'
s+='.param VSET={VTGT-if(DAC_STATE==4,VOFF-IB_EXT*(RGAIN+ROUTDAC),0)}\n'
s+='.param DAC_CODE={limit(floor((VSET+3)*65536/6+.5),0,65535)}\n'
s+='.param DAC_V={if(DAC_STATE==0,VTGT,-3+6*DAC_CODE/65536+VOFF)}\n'
s+=funcs+'Vae src 0 SINE(7.5 {VIN_PK} {FSIG}) AC 1\nVdac dac_state 0 {DAC_V}\nRdac dac_state dac_out {ROUTDAC}\nRgain dac_out gpos {RGAIN}\nCgain gpos 0 1n\nIctrl gpos 0 {IB_EXT}\n'
s+=opts+save+'.step param SIM 0 259 1\n.ac lin 2 1.199Meg 1.2Meg\n.end\n'
(D/'17_STATIC_DAC.cir').write_text(s)

trans=[]
for direction in ['up','down']:
 for c in [1e-9,101e-9]:
  for tau in [.8e-6,1.6e-6]:
   for glitch in [0,.015]:
    lo=cases[45]['gpos_target_v'];hi=cases[39]['gpos_target_v']
    trans.append(dict(direction=direction,cap_f=c,tau_dac_s=tau,glitch_pk_v=glitch,v_initial=q(lo if direction=='up' else hi),v_final=q(hi if direction=='up' else lo),ts_s=40e-6,vin_vpp=.002))
def ttable(rows,key,param='DYN'):
 return 'table('+param+','+','.join(f"{i},{c[key]:.16g}" for i,c in enumerate(rows))+')'
s=base+'.param RANGE_SEL=0 HPF_SEL=3 GAIN_SEL=0 VIN_PK=1m TS=40u TGL=533.333333333n\n'
for key,pname in [('cap_f','CG'),('tau_dac_s','TDAC'),('glitch_pk_v','GP'),('v_initial','VI'),('v_final','VF')]:s+='.param '+pname+'={'+ttable(trans,key)+'}\n'
s+=funcs+'Vae src 0 SINE(7.5 {VIN_PK} {FSIG})\n'
s+='Vcmd dac_cmd 0 PWL(0 {VI} {TS} {VI} {TS+1n} {VF})\nRmem dac_cmd dac_state 1k\nCmem dac_state 0 {TDAC/1k}\n'
s+='Bglitch glitch 0 V={GP*max(0,1-abs((time-TS)/TGL-1))}\nBbuf dac_raw 0 V=V(dac_state)+V(glitch)\nRdac dac_raw dac_out .5\nRgain dac_out gpos 100\nCgain gpos 0 {CG}\nIctrl gpos 0 1u\n'
s+=opts+save+'.step param DYN 0 15 1\n.tran 0 180u 0 20n\n.end\n'
(D/'18_GAIN_SWITCH.cir').write_text(s)

startup=[]
for c in [1e-9,101e-9]:
 for mute in [0,1]:startup.append(dict(cap_f=c,source_mute=mute,ts_s=40e-6,input_enable_s=140e-6,v_final=q(cases[51]['gpos_target_v']),vin_vpp=20))
s=base+'.param RANGE_SEL=3 HPF_SEL=3 GAIN_SEL=7 VIN_PK=10 TS=40u TEN=140u TDAC=.8u\n'
for key,pname in [('cap_f','CG'),('source_mute','MUTE'),('v_final','VF')]:s+='.param '+pname+'={'+ttable(startup,key,'START')+'}\n'
s+=funcs+'Bae src 0 V={7.5+if(MUTE,if(time>=TEN,1,0),1)*VIN_PK*sin(2*pi*FSIG*time)}\n'
s+='Vcmd dac_cmd 0 PWL(0 0 {TS} 0 {TS+1n} {VF})\nRmem dac_cmd dac_state 1k\nCmem dac_state 0 {TDAC/1k}\nBbuf dac_raw 0 V=V(dac_state)\nRdac dac_raw dac_out R={if(time<TS,1k,.5)}\nRgain dac_out gpos 100\nCgain gpos 0 {CG}\nIctrl gpos 0 1u\n'
s+=opts+save+'.step param START 0 3 1\n.tran 0 240u 0 20n\n.end\n'
(D/'19_DAC_RESET.cir').write_text(s)

s=base+'.param RANGE_SEL=0 HPF_SEL=3 GAIN_SEL=0 VIN_PK=1m\n.param CG={if(NOISE_CASE==0,1n,101n)}\n'
s+=funcs+f'Vae src 0 SINE(7.5 {{VIN_PK}} {{FSIG}})\nVdac dac_state 0 {q(cases[39]["gpos_target_v"]):.16g}\n'
s+='Bbuf dac_raw 0 V=V(dac_state)+15u*sqrt(2)*sin(2*pi*100k*time)\nRdac dac_raw dac_out .5\nRgain dac_out gpos 100\nCgain gpos 0 {CG}\nIctrl gpos 0 1u\n'
s+=opts+save+'.step param NOISE_CASE list 0 1\n.tran 0 240u 0 20n\n.end\n'
(D/'20_CONTROL_RIPPLE.cir').write_text(s)

metadata=dict(cases=cases,static_states=static_states,transitions=trans,startup=startup,
 sources={'datasheet_url':'https://www.analog.com/media/en/technical-documentation/data-sheets/AD5761R_5721R.pdf','product_url':'https://www.analog.com/en/products/ad5761r.html','official_spice_model':'Not found in product tools or installed LTspice library; available official IBIS is not an analog DAC model'},
 assumptions={'range_v':[-3,3],'code_lsb_v':6/65536,'static_TUE_internal_ref_v':.0015*6,'input_current_added_a':1e-6,'output_resistance_ohm':.5,'r_gain_ohm':100,'default_c_f':1e-9,'tau_typical_approx_s':.8e-6,'tau_2x_stress_s':1.6e-6,'glitch_stress':'15mV triangle, 8nV*s area borrowed from +/-10V data; not a +/-3V specification','reset':'1kohm ground clamp before illustrative 40us programming time; supplies and reference assumed already operational','ripple_stress':'15uVrms single-tone at 100kHz, not a stochastic noise simulation','startup_mute':'ideal gating of the source; no existing input-mute hardware is claimed'},
 provenance={'asc_sha256':hashlib.sha256((R/'ADS9219_AFE_V7_前置4倍_完整连线版.asc').read_bytes()).hexdigest(),'native_netlist_sha256':hashlib.sha256((R/'results/pcb_svg_source.net.txt').read_bytes()).hexdigest(),'gain_control_sha256':hashlib.sha256((R/'gain_control.inc').read_bytes()).hexdigest(),'native_snapshot_sha256':hashlib.sha256((D/'native_core_snapshot.inc').read_bytes()).hexdigest()})
(D/'inputs.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
print('Generated 260 AC points, 16 gain switches, 4 reset cases, 2 ripple cases.')
