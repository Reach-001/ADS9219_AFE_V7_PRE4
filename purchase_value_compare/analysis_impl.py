"""Measure the paired 52-state AC responses and prepare a nominal-value report."""
from pathlib import Path
import json
import numpy as np
from compare import ROOT,OUT,STEMS,sha,write_csv
from raw_io import parse


def analyze():
    inputs=json.loads((OUT/'inputs.json').read_text())
    assert sha(ROOT/'V7_BOM_RC.xlsx')==inputs['bom_sha256']
    for n,digest in inputs['unchanged_sources'].items():assert sha(ROOT/n)==digest,n
    cases=json.loads((ROOT/'cases.json').read_text());datasets=[]
    for stem in STEMS:
        meta=json.loads((ROOT/(stem+'.run.json')).read_text());assert sha(ROOT/(stem+'.cir'))==meta['input_sha256']
        for rel,digest in meta['dependencies'].items():assert sha(ROOT/rel)==digest,(stem,rel)
        names,steps,_=parse(ROOT/(stem+'.raw'));assert len(steps)==52
        datasets.append((names,steps))
    n0,aa=datasets[0];n1,bb=datasets[1]
    results=[];curves=[];details=[]
    threshold=-10*np.log10(2)
    def at(f,y,freq):return np.interp(np.log10(freq),np.log10(f),y)
    def cutoffs(f,db):
        pairs=[]
        for i in np.flatnonzero((db[:-1]-threshold)*(db[1:]-threshold)<0):
            x=np.log10(f[i])+(threshold-db[i])/(db[i+1]-db[i])*np.log10(f[i+1]/f[i])
            pairs.append((10**x,db[i+1]>db[i]))
        return float(next(x for x,rising in pairs if rising)),float(next(x for x,rising in pairs if not rising and x>1.2e6))
    for c,a,b in zip(cases,aa,bb):
        f=a[:,0].real;assert np.array_equal(f,b[:,0].real)
        def response(names,data):return (data[:,names.index('v(adc_p)')]-data[:,names.index('v(adc_n)')])/data[:,names.index('v(src)')]
        h0=response(n0,a);h1=response(n1,b);mag0,mag1=abs(h0),abs(h1)
        gain0=float(at(f,mag0,1.2e6));gain1=float(at(f,mag1,1.2e6))
        db0=20*np.log10(mag0/gain0);db1=20*np.log10(mag1/gain1)
        lo0,hi0=cutoffs(f,db0);lo1,hi1=cutoffs(f,db1)
        delta_db=20*np.log10(mag1/mag0)
        phase0=np.unwrap(np.angle(h0));phase1=np.unwrap(np.angle(h1))
        phase_delta=np.unwrap(np.angle(h1/h0))*180/np.pi
        tau0=-np.gradient(phase0,2*np.pi*f);tau1=-np.gradient(phase1,2*np.pi*f)
        mask=(f>=300e3)&(f<=1.2e6);testf=np.r_[300e3,f[mask],1.2e6]
        def band(y):return at(f,y,testf)
        base0=float(at(f,mag0,300e3));base1=float(at(f,mag1,300e3))
        flat0=float(max(abs(band(mag0)/base0-1))*100);flat1=float(max(abs(band(mag1)/base1-1))*100)
        at10_0=float(at(f,db0,1e7));at10_1=float(at(f,db1,1e7))
        alias=(f>=18.8e6)&(f<=21.2e6)
        alias0=float(max(np.r_[at(f,db0,18.8e6),db0[alias],at(f,db0,21.2e6)]))
        alias1=float(max(np.r_[at(f,db1,18.8e6),db1[alias],at(f,db1,21.2e6)]))
        row=dict(case=c['case'],hpf=c['hpf'],range=c['range'],gain=c['gain'],vin_vpp=c['vin_vpp'],
            lower_design_hz=lo0,lower_purchase_hz=lo1,lower_shift_hz=lo1-lo0,lower_shift_pct=(lo1/lo0-1)*100,
            upper_design_hz=hi0,upper_purchase_hz=hi1,upper_shift_pct=(hi1/hi0-1)*100,
            gain_1p2m_design=gain0,gain_1p2m_purchase=gain1,gain_1p2m_shift_pct=(gain1/gain0-1)*100,
            output_design_vpp=gain0*c['vin_vpp'],output_purchase_vpp=gain1*c['vin_vpp'],
            flatness_design_max_error_pct=flat0,flatness_purchase_max_error_pct=flat1,
            max_magnitude_shift_300k_1p2m_pct=float(max(abs(band(mag1/mag0)-1))*100),
            max_phase_shift_300k_1p2m_deg=float(max(abs(band(phase_delta)))),
            max_group_delay_shift_300k_1p2m_ns=float(max(abs(band(tau1-tau0)))*1e9),
            purchase_group_delay_300khz_ns=float(at(f,tau1,300e3)*1e9),
            purchase_group_delay_1p2mhz_ns=float(at(f,tau1,1.2e6)*1e9),
            attenuation_10m_design_db=at10_0,attenuation_10m_purchase_db=at10_1,
            first_alias_design_db=alias0,first_alias_purchase_db=alias1,
            purchase_amplitude_pass=bool(abs(gain1*c['vin_vpp']/c['target_vpp']-1)<.01),
            purchase_flatness_pass=bool(flat1<1),purchase_10m_rejection_pass=bool(at10_1<-40),purchase_alias_rejection_pass=bool(alias1<-50))
        results.append(row)
        if c['range']==3 and c['gain']==7:
            details.append((c['hpf'],f,db0,db1,delta_db,tau0,tau1))
            for x,y,z,u,v,w in zip(f,db0,db1,phase_delta,tau0,tau1):
                curves.append(dict(hpf=c['hpf'],frequency_hz=float(x),design_relative_gain_db=float(y),purchase_relative_gain_db=float(z),phase_shift_deg=float(u),design_group_delay_ns=float(v*1e9),purchase_group_delay_ns=float(w*1e9)))
    reps=[r for r in results if r['range']==3 and r['gain']==7]
    summary=dict(inputs=inputs,case_count=len(results),representative_range=3,representative_gain=7,
        definition='Cutoffs are half-power crossings relative to each response at 1.2MHz. Flatness is amplitude error relative to 300kHz. Same original GPOS table; no recalibration.',
        amplitude_pass=sum(r['purchase_amplitude_pass'] for r in results),flatness_pass=sum(r['purchase_flatness_pass'] for r in results),
        rejection_10m_pass=sum(r['purchase_10m_rejection_pass'] for r in results),alias_rejection_pass=sum(r['purchase_alias_rejection_pass'] for r in results),
        max_abs_cutoff_shift_pct=max(abs(r['lower_shift_pct']) for r in results if r['hpf']>0),
        max_abs_gain_shift_1p2m_pct=max(abs(r['gain_1p2m_shift_pct']) for r in results),
        max_abs_magnitude_shift_300k_1p2m_pct=max(r['max_magnitude_shift_300k_1p2m_pct'] for r in results),
        worst_purchase_flatness_pct=max(r['flatness_purchase_max_error_pct'] for r in results),
        max_abs_phase_shift_300k_1p2m_deg=max(r['max_phase_shift_300k_1p2m_deg'] for r in results),
        max_abs_group_delay_shift_300k_1p2m_ns=max(r['max_group_delay_shift_300k_1p2m_ns'] for r in results),
        representative=reps,source_and_calibration_unchanged=True,
        scope='Nominal AC comparison only. Does not include component tolerance, PCB parasitics, full scale distortion, overload recovery, noise, true ADC conversion or physical prototype validation.')
    write_csv('all_ranges_comparison.csv',results);write_csv('representative_curves.csv',curves)
    (OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    plot(details,reps);report(summary)
    print(json.dumps({k:v for k,v in summary.items() if k not in ['inputs','representative']},ensure_ascii=False,indent=2))
    print(json.dumps(reps,ensure_ascii=False,indent=2))


def plot(details,reps):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font=Path('/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
    if font.exists():
        font_manager.fontManager.addfont(str(font));plt.rcParams['font.family']=font_manager.FontProperties(fname=str(font)).get_name()
    plt.rcParams['axes.unicode_minus']=False
    fig,axes=plt.subplots(2,2,figsize=(13,8));colors=['#64748b','#209879','#d99420','#cb4357']
    for h,f,a,b,delta,t0,t1 in details:
        axes[0,0].semilogx(f,a,'--',color=colors[h],linewidth=1,alpha=.65)
        axes[0,0].semilogx(f,b,color=colors[h],linewidth=1.6,label=['旁路','10 kHz','30 kHz','50 kHz'][h])
        if h:
            mask=(f>=[1e3,5e3,15e3,25e3][h])&(f<=1.2e6)
            axes[1,0].semilogx(f[mask],delta[mask],color=colors[h],label=['旁路','10 kHz','30 kHz','50 kHz'][h])
        if h==3:
            mask=(f>=300e3)&(f<=1.2e6)
            axes[1,1].plot(f[mask]/1e6,t0[mask]*1e9,'--',color=colors[h],label='原设计')
            axes[1,1].plot(f[mask]/1e6,t1[mask]*1e9,color=colors[h],label='采购值')
    axes[0,0].set(xlim=(1e3,1e7),ylim=(-85,3),title='频响对照：虚线原设计，实线采购值',xlabel='频率 / Hz',ylabel='相对1.2 MHz增益 / dB');axes[0,0].legend(fontsize=9)
    vals=[r['lower_shift_pct'] for r in reps if r['hpf']>0]
    axes[0,1].bar(['10 kHz','30 kHz','50 kHz'],vals,color=colors[1:],width=.5)
    axes[0,1].axhline(0,color='#94a3b8',linewidth=.8)
    for i,v in enumerate(vals):axes[0,1].text(i,v+(0.01 if v>=0 else -.012),f'{v:+.4f}%',ha='center',va='bottom' if v>=0 else 'top',fontsize=10)
    axes[0,1].set(title='四阶整链下截止频率变化',ylabel='相对原设计 / %');axes[0,1].margins(y=.3)
    axes[1,0].set(title='幅值差：采购值相对原设计',xlabel='频率 / Hz',ylabel='增益变化 / dB');axes[1,0].legend(fontsize=9)
    axes[1,1].set(title='50 kHz档：300 kHz～1.2 MHz群延迟',xlabel='频率 / MHz',ylabel='群延迟 / ns');axes[1,1].legend(fontsize=9)
    for ax in axes.flat:ax.grid(True,which='both',alpha=.2);ax.spines[['top','right']].set_visible(False)
    fig.suptitle('V7 标准采购阻值替换后的参数偏移',fontsize=17)
    fig.text(.5,.015,'代表曲线：R3/G7，1 kΩ源；共52个有效组合。未重新标定GPOS，不含元件容差与PCB寄生。',ha='center',fontsize=10,color='#526174')
    fig.tight_layout(rect=(0,.05,1,.95));fig.savefig(OUT/'comparison.png',dpi=170,bbox_inches='tight')


def report(s):
    md='''# V7：BOM采购值相对原设计的参数偏移

按用户指定 `V7_BOM_RC.xlsx` 的“采购值”列重新运行。原设计与采购值各52个有效量程/高通组合，共104个AC工况；保留原GPOS标定表，不重新调增益，以观察真实替换偏移。

条件：源阻抗1 kΩ、VCMOUT=2.46 V、标称宏模型，10 Hz～30 MHz，每十倍频程600点。CskA按120 pF和4.7 pF理想并联展开，标称总容值仍为124.7 pF。11只高通电阻改为表中的采购值；其余标称阻容不变。

## 整链下截止频率

以各自1.2 MHz通带幅值为参考，求 -3.0103 dB半功率点。以下为20 Vpp量程R3/G7；所有量程明细见CSV。

| 高通 | 原设计 / Hz | 采购值 / Hz | 变化 / Hz | 变化 / % |
|---|---:|---:|---:|---:|
'''
    for r in s['representative']:
        md+=f"| {['旁路','10 kHz','30 kHz','50 kHz'][r['hpf']]} | {r['lower_design_hz']:.3f} | {r['lower_purchase_hz']:.3f} | {r['lower_shift_hz']:+.3f} | {r['lower_shift_pct']:+.5f}% |\n"
    md+=f'''
## 52组合汇总

| 指标 | 采购值结果 |
|---|---:|
| 1.2 MHz输出幅度在1.6 Vpp目标±1%内 | {s['amplitude_pass']}/52 |
| 300 kHz～1.2 MHz幅值相对300 kHz误差小于1% | {s['flatness_pass']}/52 |
| 10 MHz抑制低于 -40 dB | {s['rejection_10m_pass']}/52 |
| 首镜像带18.8～21.2 MHz低于 -50 dB | {s['alias_rejection_pass']}/52 |
| 高通下截止相对原设计的最大偏移 | {s['max_abs_cutoff_shift_pct']:.5f}% |
| 1.2 MHz总增益变化最大绝对值 | {s['max_abs_gain_shift_1p2m_pct']:.7f}% |
| 300 kHz～1.2 MHz幅值变化最大绝对值 | {s['max_abs_magnitude_shift_300k_1p2m_pct']:.6f}% |
| 采购版通带最大幅值误差 | {s['worst_purchase_flatness_pct']:.6f}% |
| 300 kHz～1.2 MHz相位变化最大绝对值 | {s['max_abs_phase_shift_300k_1p2m_deg']:.6f}° |
| 同频带群延迟变化最大绝对值 | {s['max_abs_group_delay_shift_300k_1p2m_ns']:.6f} ns |

![参数偏移对照](comparison.png)

## 二阶节与器件数值

六个二阶高通节按 `f0=1/(2πC√(R1R2))`、`Q=0.5√(R2/R1)` 单独计算。二阶节f0/Q的偏移不等于整个四阶滤波器的 -3 dB点偏移。精确数值见 [二阶节参数](stage_parameters.csv)；11个电阻的变化见 [阻值差异](resistor_changes.csv)。

最大电阻标称替换差为R_HP30_2：1221.8 Ω→1230 Ω，+0.671141%。这是标称值取整差，另加在器件自身的±0.1%容差之外。

## 适用范围与文件

这是**标称采购值的AC频响复验**，不是容差/PVT/PCB/声发射突发保真或过载恢复的重新验收。未改变原ASC、core.inc或gain_control.inc；两套独立输入为上级12_BOM_DESIGN_AC.cir及13_BOM_PURCHASE_AC.cir。若后续采用这些采购值更新主电路，应保留本轮基线并对其他性能按需求复验。

[全部52组合](all_ranges_comparison.csv) · [代表频响曲线](representative_curves.csv) · [汇总JSON](summary.json) · [输入快照与哈希](inputs.json)

复现：

```sh
python3 purchase_value_compare/compare.py build
python3 suite.py run 12_BOM_DESIGN_AC 13_BOM_PURCHASE_AC
python3 purchase_value_compare/compare.py analyze
```
'''
    (OUT/'README.md').write_text(md)
