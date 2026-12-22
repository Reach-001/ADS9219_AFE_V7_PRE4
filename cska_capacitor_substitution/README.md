# CskA2 小电容替代评估

针对PCB参考图中CskA1=120pF±1%、CskA2=4.7pF±0.1pF并联构成124.7pF的采购问题。

优先保持4.7pF标称值，容差改为±0.25pF、C0G/NP0、50V或以上、EIA0603。例如TDK CGA3E2C0G1H4R7C080AA，官方在产规格为4.7pF±0.25pF、50V、C0G、1608公制/EIA0603。并不据此保证用户采购渠道库存。

官方产品页：https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA3E2C0G1H4R7C080AA

容差放宽不改变标称频响，但120pF±1%与4.7pF±0.25pF叠加的最坏总容差为±(1.2+0.25)pF，即约±1.163%，不能标为整体±1%。原±0.1pF组合也约为±1.043%。

如果渠道没有4.7pF容值，可以用5.1pF代替这一个CskA2，主电容120pF、CskB=100pF及两只499Ω保持。标称总电容125.1pF，相对124.7pF增加0.32077%。

## 标称AC结果

独立仿真25_CSKA_ALTERNATIVES_AC.cir基于13_BOM_PURCHASE_AC.cir的采购阻值电路，RANGE_SEL=3、HPF_SEL=3、GAIN_SEL=7、源阻抗1kΩ，采用原增益控制表。扫频100kHz～30MHz，每十倍频程800点，共六个小电容值。仅改变CskA2，其他4.7pF补偿电容不变。

5.1pF方案：

- 1.2MHz整链增益相对原值增加约0.03939%。
- 300kHz～1.2MHz内最大幅度变化约0.03935%，最大相位变化约0.02143°。
- U7低通级的高端半功率点，以100kHz幅度为参考，从约2.10288MHz变为2.10408MHz。
- 整条链路的高端半功率点，以300kHz幅度为参考，从约3.07144MHz变为3.07104MHz。

注意自然频率、低通级半功率点和整链半功率点定义不同。改变反馈电容同时改变二阶Q值，不能只用1/sqrt(C)比例推算实际−3dB截止。

results.json及comparison.csv保存其余候选结果；0.01pF测试项用于近似不安装小电容，不是推荐采购值。此处为固定档位、标称值AC比较，不包括容差统计、布局寄生、噪声与过载重验。主ASC、BOM、原SVG未改动。

这里的替代结果只适用于CskA2；Cphase与Cinv_fb属于U8补偿，不能据此批量改成5.1pF。

复现（V7目录）：

```sh
python3 suite.py run 25_CSKA_ALTERNATIVES_AC
python3 cska_capacitor_substitution/analyze.py
```

## 立创商城现货落实（2026-10-22）

用户要求按立创商城中国站现货选型。优先采用 **C1669 / 风华0603CG4R7C500NT**，规格4.7pF±0.25pF、C0G、50V、EIA0603。查询时商品图片页显示现货229,200颗，库存会随采购变化。

- 商品页：https://item.szlcsc.com/2021.html
- 可读取的库存证据页：https://item.szlcsc.com/product/jpg_2021.html

此选择保持CskA总标称值124.7pF，只将CskA2的采购容差由±0.1pF放宽为±0.25pF，120pF主电容及其他阻容保持。两只并联总电容的最坏元件容差约±1.163%。原ASC、BOM与SVG未自动改动。
