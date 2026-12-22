from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
D=Path(__file__).resolve().parent
font='/Library/Fonts/Arial Unicode.ttf'
font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'axes.unicode_minus':False,'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'figure.facecolor':'white','axes.titleweight':'bold'})
fast=np.load(D/'trace_fast.npz');slow=np.load(D/'trace_slow.npz')
fig,axs=plt.subplots(2,2,figsize=(14,9.4),layout='constrained')
colors=['#167fa1','#d27b2d']
for d,label,color in [(fast,'默认 1 nF',colors[0]),(slow,'选装后 101 nF',colors[1])]:
 t=(d['time']-40e-6)*1e6
 axs[0,0].plot(t,d['gpos'],label=label,c=color,lw=1.7)
 te=(d['envelope_time']-40e-6)*1e6;v=d['envelope_vpp'];target=np.median(v[d['envelope_time']>160e-6]);err=abs(v/target-1)*100
 axs[0,1].semilogy(te,np.maximum(err,1e-5),label=label,c=color,lw=1.5)
axs[0,0].set(xlim=(-5,105),ylim=(-.37,.65),title='A  芯片 GPOS 电压：低增益切至高增益',xlabel='DAC 更新后时间 / µs',ylabel='GPOS / V')
axs[0,0].legend(loc='lower right')
axs[0,1].axhline(1,color='#777',ls='--',lw=1);axs[0,1].axhline(.1,color='#aaa',ls=':',lw=1)
axs[0,1].set(xlim=(0,105),ylim=(.001,200),title='B  ADC 输出幅度的稳定过程',xlabel='DAC 更新后时间 / µs',ylabel='相对最终幅度误差 / %')
axs[0,1].legend(loc='upper right')
for stem,label,color in [('reset_unmuted','输入未禁止','#cf5656'),('reset_muted','输入禁止至 140 µs','#167fa1')]:
 d=np.load(D/(stem+'.npz'));t=d['time']*1e6;sel=(t>=0)&(t<=180)
 axs[1,0].plot(t[sel],d['adc_diff'][sel],label=label,c=color,lw=.65,alpha=.75)
for y in [-3.2,3.2]:axs[1,0].axhline(y,c='#555',ls='--',lw=1)
axs[1,0].axvline(40,c='#999',ls=':',lw=1)
axs[1,0].set(xlim=(0,180),ylim=(-5.2,5.2),title='C  复位场景：20 Vpp 输入，R3 / HP3 / G7',xlabel='时间 / µs（40 µs 开始写入低增益电压）',ylabel='ADC 差分电压 / V')
axs[1,0].legend(loc='upper right',fontsize=9)
s=json.loads((D/'static_summary.json').read_text())['states'];keys=['rounded_code_and_1uA','known_offset_compensation_demo','TUE_minus_9mV','TUE_plus_9mV'];values=[s[k]['max_abs_gain_change_pct'] for k in keys]
bar=axs[1,1].bar(range(4),values,color=['#167fa1','#45a08a','#cf5656','#d27b2d'],width=.55)
axs[1,1].set_xticks(range(4),['量化 + 1 µA','固定偏移\n补偿演示','TUE -9 mV\n边界测试','TUE +9 mV\n边界测试'])
axs[1,1].set(yscale='log',ylim=(.01,30),title='D  52 个组合：现有宏模型的最大增益变化',ylabel='相对理想控制的增益变化绝对值 / %')
for b,v in zip(bar,values):axs[1,1].text(b.get_x()+b.get_width()/2,v*1.18,f'{v:.3f}%',ha='center',fontsize=10)
fig.suptitle('AD5761R → V7 控制路径仿真评估',fontsize=19,fontweight='bold')
fig.supxlabel('DAC 采用数据手册约束的行为模型；图 A/B 为 τ=0.8 µs 假设；图 D 使用原 AD8336 分段宏模型，不能视为实物误差保证。',fontsize=10)
fig.savefig(D/'evaluation.png',dpi=180)
fig.savefig(D/'evaluation.svg')
print(D/'evaluation.png')
