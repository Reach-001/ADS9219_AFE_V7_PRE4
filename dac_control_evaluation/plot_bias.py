from pathlib import Path
import sys,json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));from analyze import data,column
font_manager.fontManager.addfont('/Library/Fonts/Arial Unicode.ttf')
plt.rcParams.update({'font.family':font_manager.FontProperties(fname='/Library/Fonts/Arial Unicode.ttf').get_name(),'axes.unicode_minus':False,'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2})
n0,a=data('19_DAC_RESET');n1,b=data('22_BIAS_RESET')
fig,ax=plt.subplots(2,1,figsize=(12,7),layout='constrained')
for n,s,label,color in [(n0,a[0],'原接法：无下拉','#cd5252'),(n1,b[1],'候选：GPOS 经 4.7 kΩ 接 -5 V','#167f91')]:
 t=s[:,0].real*1e6
 ax[0].plot(t,column(n,s,'gpos'),label=label,color=color,lw=1.6)
 ax[1].plot(t,column(n,s,'adc_p')-column(n,s,'adc_n'),label=label,color=color,lw=.8,alpha=.85)
for v in [-3.2,3.2]:ax[1].axhline(v,color='#555',ls='--',lw=1)
for x in ax:x.set_xlim(30,65);x.axvline(40,color='#999',ls=':',lw=1);x.legend(loc='upper right')
ax[0].set(ylabel='GPOS / V',title='DAC 复位退出：GPOS 下拉候选比较（1 nF、20 Vpp 输入、R3 / HP3 / G7）')
ax[1].set(ylabel='ADC 差分电压 / V',xlabel='时间 / µs（40 µs 退出复位并写入低增益控制电压）',ylim=(-5.2,5.2))
fig.supxlabel('此图比较相同的 1.2 MHz 正弦场景；额外 18 个复位压力场景中，下拉候选峰值最大约 2.49 V。电源预先稳定，不代表完整上电时序验证。',fontsize=10)
fig.savefig(D/'startup_bias_comparison.png',dpi=180);fig.savefig(D/'startup_bias_comparison.svg')
print('Bias comparison rendered')
