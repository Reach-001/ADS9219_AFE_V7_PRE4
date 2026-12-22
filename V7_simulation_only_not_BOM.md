# V7 仿真等效参数标记（不计采购BOM）

日期：2026-10-21。已核对当前V7原理图、`core.inc`、器件模型、逐位号CSV、汇总CSV及Excel内容。现有阻容BOM的71行没有混入下列等效元件；本次保持采购表的元件数量和数值不变。原理图空白区新增“仅仿真等效参数：不计入采购BOM”说明，未改动元件、连线或仿真指令。

## 不单独采购

| 项目 | 所在文件/位置 | 仿真数值或表达式 | 含义 |
|---|---|---|---|
| Rsrc | 主原理图 / core.inc | SOURCE_R，当前1 kΩ | 传感器或信号源的等效输出电阻，不是PCB新增电阻 |
| RP、RN | models/ADS9219_INPUT.lib | 各0.6 Ω | ADC内部输入等效电阻 |
| RCP、RCN | models/ADS9219_INPUT.lib | 各2 Ω | ADC内部输入网络等效电阻 |
| CP、CN | models/ADS9219_INPUT.lib | 各22 pF × CIN_SCALE | ADC内部输入等效电容 |
| CDEV | models/PESD24VF1BL_OFF.lib | CD=TVS_C，当前0.3 pF | TVS器件自身的结电容，只采购TVS本体 |
| RLEAK | models/PESD24VF1BL_OFF.lib | 24/IR24，IR24=1 nA时为24 GΩ | TVS泄漏近似，不是外接泄放电阻 |
| RSHOT | models/PESD24VF1BL_OFF.lib | 1 kΩ | 配合受控源产生噪声的数学等效电阻，不采购 |
| 放大器和模拟开关模型内部RC | OPA810、AD8336、THS4551、ADG1204等模型 | 多个模型参数 | 描述输入/输出阻抗、结电容、带宽等，只采购IC本体 |
| PCB走线、焊盘寄生RC | 当前V7未显式加入 | 无对应外置位号 | 不能把未来寄生提取结果当成独立采购件 |

源内阻、器件内部等效RC和PCB寄生是三种不同概念；它们都不作为本板独立阻容计入BOM。不得为“清理BOM”而从仿真中删掉这些内部参数，否则会改变模型响应。

## 以下是外接实体元件，继续计入BOM

| 位号 | 数值 | 在当前电路中的用途 |
|---|---|---|
| Rwire_mux | 330 Ω | ADG1204输出到U3输入的外接串联电阻；名称含wire不代表导线寄生 |
| Rprotect | 100 Ω | U5输入串联保护/隔离 |
| Cphase、Cinv_fb | 各4.7 pF | U8信号/反馈网络的外接补偿电容，不是模型内部寄生 |
| CskA1、CskA2 | 120 pF与4.7 pF并联 | 实现原图CskA=124.7 pF，属于外接滤波电容 |
| Cdiff、Cfilter | 各47 pF | THS4551/ADC接口的外接差分滤波电容，与ADC内部CP/CN无关 |
| CVCM_ADC | 1 µF | 图中外接VCMOUT去耦电容，最终按ADC手册落实 |

Rbias、Rbleed、RreturnP/N等偏置回流电阻，以及其他明确画在顶层信号链里的滤波、耦合和补偿元件，继续按其实际用途保留。

[阻容BOM说明](V7_BOM_RC.md) · [逐位号CSV](V7_BOM_RC.csv) · [核对记录](results/simulation_only_marking_check.json)
