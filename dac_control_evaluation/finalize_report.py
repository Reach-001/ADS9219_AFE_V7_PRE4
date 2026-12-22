from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent;R=D.parent
m=json.loads((D/'inputs.json').read_text());a=json.loads((D/'summary.json').read_text());b=json.loads((D/'bias_candidate_summary.json').read_text());p=json.loads((D/'bias_phase_summary.json').read_text());s=json.loads((D/'bias_switch_summary.json').read_text());law=json.loads((D/'datasheet_law_crosscheck.json').read_text())
manifest={}
for f in sorted(D.glob('*.run.json')):
 x=json.loads(f.read_text());deck=f.with_name(f.name.replace('.run.json','.cir'))
 assert hashlib.sha256(deck.read_bytes()).hexdigest()==x['input_sha256'],deck
 assert all(hashlib.sha256((R/k).read_bytes()).hexdigest()==v for k,v in x['dependencies'].items())
 manifest[f.stem]=dict(steps=x['steps'],elapsed_s=x['elapsed_s'],input_sha256=x['input_sha256'])
assert hashlib.sha256((R/'ADS9219_AFE_V7_前置4倍_完整连线版.asc').read_bytes()).hexdigest()==m['provenance']['asc_sha256']
assert hashlib.sha256((R/'gain_control.inc').read_bytes()).hexdigest()==m['provenance']['gain_control_sha256']
manifest['reference_pdf_sha256']=hashlib.sha256((D/'reference/AD5761R_5721R.pdf').read_bytes()).hexdigest()
manifest['total_sweep_cases']=sum(x['steps'] for x in manifest.values() if isinstance(x,dict))
manifest['main_asc_unchanged']=True;manifest['gain_control_unchanged']=True
manifest['evaluation_sources_sha256']={str(f.relative_to(D)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(D.glob('*.py'))}
manifest['native_snapshot_sha256']=hashlib.sha256((D/'native_core_snapshot.inc').read_bytes()).hexdigest()
(D/'run_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
all_result=dict(original=a,bias_static_and_reset=b,bias_phase=p,bias_switch=s,datasheet_law=law,manifest=manifest)
(D/'evaluation_summary.json').write_text(json.dumps(all_result,indent=2)+'\n')
report=f'''# AD5761R 控制路径仿真评估

日期：2026-10-22。建议候选为 **AD5761RBRUZ（B级、TSSOP-16）**，使用±5V模拟供电、与FPGA IO匹配的DVCC，以及固定±3V输出量程。器件适合继续用于FPGA分档控制，但原来“VOUT经100Ω直接接GPOS”的复位状态存在ADC过量程；需要板级增益标定及启动保护设计后才能定稿。

## 结果与建议

| 项目 | 本次结果 | 含义 |
|---|---|---|
| 原控制接法：16位取整＋假设1µA控制输入电流，52组合 | 最大增益变化约0.159%，52/52在相对理想控制±1%内 | 分辨率足够；±1%是本次筛选阈值，不是用户给定验收指标 |
| 内部参考TUE边界±9mV | 现有宏模型最大变化约−10.17% / +9.85% | 不应直接沿用仿真电压作为实物标定结果 |
| 已知固定9mV偏移反向补偿示例 | 最大剩余变化约0.0364% | 说明标定有价值，不代表器件全部误差均已消除 |
| 原接法正常增益切换，16场景 | 16/16未超ADC推荐输入边界 | 仅覆盖R0/HP3、2mVpp输入、G6↔G0，不是全部量程动态重验 |
| 原接法复位期间已接入20Vpp | 差分峰值约4.749V，超出±3.2V | 复位输出0V并非低增益；禁止仅依靠延后采样解决模拟过量程 |
| 理想源端禁止输入，待控制稳定后放开 | 2/2未超界，峰值约0.862V | 证明受控输入使能有用；本次未实现真实模拟静音开关 |
| GPOS至−5V增加4.7kΩ下拉候选，重算DAC码 | 52静态组合最大变化约0.0399% | 接法变化后必须重新计算并实测标定控制码 |
| 下拉候选：6个复位角点＋12个相位/速度压力场景 | 18/18未超界；最大差分峰值约{p['max_abs_adc_diff_v']:.3f}V | 供电预先稳定前提下的模型结果，不是完整多电源上电验证 |
| 下拉候选：16个正常切档场景 | 16/16未超界 | 1nF时最大1%稳定时间约10.69µs，0.1%约14.29µs |

建议继续采用100Ω＋1nF，100nF慢滤波默认DNP。给GPOS预留4.7kΩ到干净−5VA的下拉候选；如采用，改用对应候选控制表，并在实物上核对−5VA与DAC/AD8336电源顺序、复位退出及负电源噪声影响。

```text
AD5761R VOUT ──100Ω──┬── AD8336 GPOS（11脚）
                    ├──1nF──AGND
                    └──4.7kΩ──干净−5VA   ← 本次新增候选
AD8336 GNEG（12脚）──0Ω──AGND
```

4.7kΩ不是仿真寄生，而是新增实体电阻。候选初始复位工作点约−0.95V（复位钳位1kΩ、−5V标称值）；正常GPOS目标仍是现有约−0.417～+0.574V。由于分压及负载，DAC命令约为−0.31846～+0.69241V，标称直二进制码29290～40331。原接法初值码28218～39028不能直接用于新增下拉后的电路。

下拉稳态电流最高约1.2mA；它把负电源噪声按约100.5/(4700+100.5)=2.09%耦合到GPOS，因此需要干净的负电源。若不能保证负电源先有效、复位期间的状态及供电顺序，仍应使用额外模拟输入禁止/低增益保持设计。本次没有证明下拉能替代所有启动保护。

## 稳定时间

| 控制滤波 | 原接法，假设τDAC=0.8µs且无毛刺，输出幅度到1% | 原接法，全部速度/毛刺压力场景到1% | 原接法，全部场景到0.1% | 下拉候选，全部场景到0.1% |
|---|---:|---:|---:|---:|
| 100Ω＋1nF | 5.95µs | 10.69µs | 14.29µs | {s['1nF']['max_0p1pct_settle_us']:.2f}µs |
| 100Ω＋101nF（并联100nF） | 61.67µs | 62.57µs | 86.16µs | {s['101nF']['max_0p1pct_settle_us']:.2f}µs |

可把DAC锁存后20µs（1nF）或100µs（101nF）作为样机切档等待的验证起点；这些不是厂商保证值，且不包括SPI传输、参考启动、切换输入衰减/高通档和真实突发过载恢复。模拟数据按10ns重采样，用两载波周期窗口拟合幅度，窗口结束时间作为稳定判定，检查剩余整段记录持续满足误差带。

手册7.5µs典型、8.5µs最大对应10V阶跃至1LSB；512LSB阶跃列的是5µs最大。不能把7.5µs直接当成±3V范围内所有阶跃、所有负载的保证时间。参考出掉电模式还有3.5ms典型启动条目（10nF参考电容条件）。脚本中40µs退出复位仅用于观察，不是FPGA上电等待规范。

## 模型与原电路依据

当前主ASC SHA256：`{m['provenance']['asc_sha256']}`。

采用该版本已有原生网表的电气快照，转换实例名并替换µ为ASCII u，保留所有原有电路和宏模型。只移除原理想Vgpos和激励Vae，由每个测试文件提供。源阻抗1kΩ、信号1.2MHz（压力试验另含300kHz）、供电±5V、ADC VCMOUT模型2.46V、LTspice默认27°C。

未采用之前讨论但尚未回写主图的20/30/50kHz标准阻值重配；该评估不代替滤波器改动后的整链验证。新增测试全部放在本目录；主ASC、gain_control.inc、采购BOM与既有SVG均未修改。

官方产品页提供IBIS模型，当前产品工具栏和已安装LTspice库中未找到可用于此模拟输出评估的官方AD5761R SPICE模型。因此DAC采用明确假设的行为模型，原OPA810/AD8336/THS4551等继续使用工程现有模型。SPI寄存器、电源时序、真实DAC输出运放环路及数字串扰没有建模。

行为模型假设：

- ±3V、16位、直二进制：VOUT=6×CODE/65536−3，四舍五入；1LSB=91.552734µV。
- 内部参考的±0.15%FSR总未调整误差，以±9mV点位包络压力测试；没有再叠加参考/偏移/增益/INL，避免重复计算。固定±9mV是每个点的包络试验，不代表某颗实际器件在所有码点都具有相同9mV误差。
- 近似一阶DAC时间常数0.8µs，以及2倍慢模型1.6µs。此模型并非厂商的±3V建立时间保证。
- DAC输出电阻0.5Ω采用手册典型DC值，不代表完整高频输出阻抗；外加100Ω与1nF或101nF。
- 原AD8336宏模型未完整表达控制输入1µA典型电流，额外加入正向1µA负载用于评估。未给出输入电流极限，不把此项视为最坏情况保证。
- 毛刺压力采用15mV三角脉冲、面积8nV·s，数值来自手册±10V条件，不能宣称是±3V的毛刺规格。
- 复位采用手册1kΩ接地钳位；下拉角点另扫500/1000/1500Ω，该范围为人为敏感度假设，非厂商给定钳位电阻容差。负下拉电源±5%、4.7kΩ±1%同为试验假设；其他IC电源仍为理想±5V。
- 全部源禁止测试通过理想门控激励实现，不代表现有ADG1204关断就一定能完成静音。

ADC边界按现有V7约束：差分±3.2V，每端相对VCMOUT±1.6V，共模相对VCMOUT±70mV。ADC仍是输入负载等效，没有真实转换噪声或数字输出。所有非均匀采样点只用于是否越界，不把点数解释成过载持续时间。

## AD8336宏模型误差交叉核算

当前AD8336.lib的B6使用分段增益控制表。本次由±9mV扫点反推局部斜率约23.29～97.10dB/V，而手册正常区标称约49.9dB/V（规格48～52dB/V）。宏模型会在不同码点放大或缩小DAC误差影响。

因此表中−10.17% / +9.85%只能解释为现有宏模型的压力测试结果，不能直接宣称是实际AD8336误差。按手册49.9dB/V独立核算同样的±9mV包络及量化/100Ω负载，增益约为−5.12%～+5.27%；采用52dB/V上限时最大约5.50%。两种算法都支持“需要板级标定”的判断。正常取整＋1µA，手册49.9dB/V核算最大约0.0835%，与宏模型0.159%分开报告。

固定偏移补偿只是已知9mV误差的演示；未覆盖未知INL、温漂、参考噪声、负电源噪声、ADC真实误差及板上串扰。B级INL为±2LSB，A级为±8LSB，采购时不能只看16位分辨率。

## 控制纹波试验

注入15µVrms、100kHz单音，1nF时GPOS纹波约14.97µVrms、ADC边带约−90.94dBc；101nF时约2.32µVrms、边带约−107.13dBc。该幅度借用手册±3V、外部参考、100kHz带宽典型噪声，构造单音以检查传递，不是内部参考随机噪声仿真。宏模型控制斜率偏差也影响边带值，不能将此值当成实物SNR。

原接法DAC输出模型峰值电流约0.855mA（1nF）、7.13mA（101nF）；DAC输出放大器真实相位裕度与限流未建模。选装100nF对控制纹波有帮助，但明显延长稳定时间。

## 文件与复现

- [评估总图](evaluation.png)、[复位下拉比较](startup_bias_comparison.png)，同名SVG可缩放。
- [原接法52组合控制码初值](fpga_nominal_codes.csv)、[4.7kΩ下拉候选控制码初值](bias_candidate_codes.csv)：两者均未经过实物标定，不能直接当生产固件定值。
- static_all_cases.csv、gain_switch_cases.csv、reset_cases.csv、ripple_cases.csv与bias_*cases.csv保存详细数据。
- evaluation_summary.json汇总，run_manifest.json保存输入及依赖哈希。8个仿真文件共{manifest['total_sweep_cases']}个扫点组合，所有仿真完成且波形有限；其中原接法的复位无禁止场景按预期未满足ADC边界，不能写成全部电气测试合格。

在V7目录串行运行：

```sh
python3 suite.py run dac_control_evaluation/17_STATIC_DAC dac_control_evaluation/18_GAIN_SWITCH dac_control_evaluation/19_DAC_RESET dac_control_evaluation/20_CONTROL_RIPPLE dac_control_evaluation/21_BIAS_STATIC dac_control_evaluation/22_BIAS_RESET dac_control_evaluation/23_BIAS_PHASE_STRESS dac_control_evaluation/24_GAIN_SWITCH_BIAS
python3 dac_control_evaluation/analyze.py all
python3 dac_control_evaluation/analyze_bias.py
python3 dac_control_evaluation/analyze_bias_phase.py
python3 dac_control_evaluation/analyze_bias_switch.py
python3 dac_control_evaluation/crosscheck.py
python3 dac_control_evaluation/plot.py
python3 dac_control_evaluation/plot_bias.py
python3 dac_control_evaluation/finalize_report.py
```

build.py可重新生成原接法四组测试；build_bias_candidate.py、build_bias_stress.py、build_bias_switch.py生成候选方案测试。若主ASC或gain_control发生变化，必须重新导出并核对原生网表后再重建，不应把当前快照的结果沿用为新版验证。

官方来源：[AD5761R Rev.C数据手册](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5761R_5721R.pdf)第3～6、10、25、29、33页；[官方产品页](https://www.analog.com/en/products/ad5761r.html)。本地PDF保存在reference/，原AD8336手册位于用户的数据手册目录。
'''
(D/'README.md').write_text(report)
print('Report complete:',manifest['total_sweep_cases'],'sweep cases; original ASC/gain table unchanged.')
