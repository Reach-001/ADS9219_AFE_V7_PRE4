# Cout / Cref 68µF作用与立创现货候选

日期：2026-10-22。对象为V7原信号及反相信号支路的两只隔直电容，各一只，总共两只。原ASC、BOM和SVG未修改。

## 电路作用

Cout连接U7的sk_out与THS4551输入网络gain_out；Cref连接U8的inv_out与THS4551输入网络ref_in。它们隔离前级输出的直流失调，让后级建立由VCMOUT缓冲提供的约2.46V直流工作点。Cref不是ADC参考源的去耦电容。

隔直电容与FDA的实际输入阻抗形成高通。低频差模等效负载约100Ω，而不是1MΩ泄放电阻，因此单看该耦合模块：68µF对应低端半功率点约23.4Hz。它们不是10/30/50kHz档位的主滤波电容，但去掉或短接会改变直流偏置。两路应采用相同系列、容量和封装。

## 极性

当前原生OP记录：

| 电容 | 左侧前级输出 | 右侧FDA输入网络 | 正极方向 |
|---|---:|---:|---|
| Cout | sk_out≈−0.2457V | gain_out≈2.4596V | 正极接gain_out，负极接sk_out |
| Cref | inv_out≈+0.2458V | ref_in≈2.4596V | 正极接ref_in，负极接inv_out |

两只电容稳态正向压差约2.705V、2.214V。这里与两端近0V的Cinter不同，具备明确正常工作偏置，可将有极性器件作为候选。尚未完成所选器件在上电、掉电、异常供电及长时间过载期间的反向电压验证，不能把静态工作点当作全时序极性保证，尤其是MnO2钽电容。

## 立创现货候选

| 立创料号 | 型号 | 类型及参数 | 实体尺寸 | 查询时库存 |
|---|---|---|---|---:|
| C413504 | 松下EEEFK1V680XP | 68µF±20%、35V、低阻抗贴片铝电解 | Φ6.3×7.7mm | 10 |
| C1960686 | 基美T491C686K020AT | 68µF±10%、20V、MnO2钽电容 | Case C / 6032-28，约6.0×3.2mm，高最大2.8mm | 117 |

松下：商品 https://item.szlcsc.com/405632.html ，库存证据 https://item.szlcsc.com/product/jpg_405632.html 。原厂规格 https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEEFK1V680XP 。官方标的是100kHz阻抗最大340mΩ，不能将它不加区分地当成全频ESR。

基美：商品 https://item.szlcsc.com/2052221.html ，库存证据 https://item.szlcsc.com/product/jpg_2052221.html 。原厂规格 https://content.kemet.com/datasheets/KEM_T2005_T491.pdf ，C/6032-28的68µF/20V一行给出ESR最大0.5Ω（100kHz）。

上述数量为查询时公开页面显示，非锁定库存。原BOM中1210只是早期封装建议，不能用于这两种器件；录入EDA时分别使用原厂推荐的铝电解焊盘或Case C焊盘。若高度优先，可考虑Case C候选；若希望采用常规铝电解，可考虑松下候选。两种都需要核对极性与上电/掉电工况。

本次同时查过松下EEEFK1C680AP和基美T491D686K025AT，但当前公开库存为0，因此未作为现货推荐。

## 简化交流校核

独立文件26_OUTPUT_COUPLING_AC.cir，基于13_BOM_PURCHASE_AC.cir，固定R3/HP0/G7，源阻抗1kΩ。扫频1Hz～30MHz，每十倍频程500点。两只电容同时采用相同容值与串联电阻；未加入ESL、漏电或完整厂商频变模型。

| 假设 | 1.2MHz整链增益相对理想68µF变化 | 300kHz～1.2MHz最大幅度变化 |
|---|---:|---:|
| 68µF＋0.34Ω | −0.315% | 约0.338% |
| 68µF＋0.50Ω | −0.462% | 约0.496% |

0.34Ω是借用松下100kHz阻抗上限的串联电阻压力值；0.50Ω取自基美100kHz ESR。不能将结果表述为两颗真实器件在1.2MHz的准确预测。另扫松下±20%、基美±10%的电容量端点，容差对300kHz～1.2MHz增益影响很小；主要变化来自串联损耗。实际选型后应计入整机增益标定。

本次不作全器件、PVT、噪声、启动极性或过载恢复的合格判定。

## 复现

在V7目录执行：

```sh
python3 suite.py run 26_OUTPUT_COUPLING_AC
python3 output_coupling_selection/analyze.py
```

ac_results.json和ac_results.csv保存七组名义及容差端点结果；lcsc_selection_20261022.json保存型号、极性和库存来源。
