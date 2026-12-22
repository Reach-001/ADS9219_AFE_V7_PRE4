from pathlib import Path
from html import escape
import json
OUT=Path(__file__).resolve().parent
parts=[]
def add(s): parts.append(s)
def txt(x,y,s,size=24,anchor='start',color='#172b4d',weight=400):
 add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{escape(s)}</text>')
def wire(points,color='#224657',width=3):
 add(f'<polyline points="'+ ' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="{width}"/>')
def dot(x,y): add(f'<circle cx="{x}" cy="{y}" r="5" fill="#224657"/>')
def port(x,y): add(f'<circle cx="{x}" cy="{y}" r="7" fill="white" stroke="#224657" stroke-width="3"/>')
def gnd(x,y):
 wire([(x,y),(x,y+12)])
 for dy,half in [(12,16),(20,10),(28,4)]:wire([(x-half,y+dy),(x+half,y+dy)])
def rh(x1,x2,y,name,value):
 mid=(x1+x2)/2
 wire([(x1,y),(mid-45,y)]);wire([(mid+45,y),(x2,y)])
 add(f'<rect x="{mid-45}" y="{y-13}" width="90" height="26" fill="white" stroke="#224657" stroke-width="3"/>')
 txt(x2+20,y-15,name,23);txt(mid,y+48,value,25,'middle',weight=600)
def rv(x,y1,y2,name,value):
 mid=(y1+y2)/2
 wire([(x,y1),(x,mid-35)]);wire([(x,mid+35),(x,y2)])
 add(f'<rect x="{x-12}" y="{mid-35}" width="24" height="70" fill="white" stroke="#224657" stroke-width="3"/>')
 txt(x-24,mid-3,name,21,'end');txt(x-24,mid+28,value,24,'end',weight=600)
def ch(x1,x2,y,name,value):
 mid=(x1+x2)/2
 wire([(x1,y),(mid-10,y)]);wire([(mid+10,y),(x2,y)])
 wire([(mid-10,y-28),(mid-10,y+28)]);wire([(mid+10,y-28),(mid+10,y+28)])
 txt(mid,y-48,name,23,'middle');txt(mid,y+60,value,26,'middle',weight=600)
def cv(x,y1,y2,name,value,label_side=1):
 mid=(y1+y2)/2
 wire([(x,y1),(x,mid-9)]);wire([(x,mid+9),(x,y2)])
 wire([(x-24,mid-9),(x+24,mid-9)]);wire([(x-24,mid+9),(x+24,mid+9)])
 tx=x+38*label_side;anchor='start' if label_side==1 else 'end'
 txt(tx,mid-2,name,21,anchor);txt(tx,mid+29,value,22,anchor,weight=600)

CIRCUIT=[]
def component(ref,a,b,value,fit='FIT',note=''):
 CIRCUIT.append(dict(ref=ref,node1=a,node2=b,value=value,assembly=fit,note=note))
def hr(a,b,y,ref,val,dnp=False):
 mid=(a+b)/2;color='#a36d36' if dnp else '#224657'
 wire([(a,y),(mid-36,y)],color);wire([(mid+36,y),(b,y)],color)
 dash=' stroke-dasharray="6 4"' if dnp else ''
 add(f'<rect x="{mid-36}" y="{y-12}" width="72" height="24" fill="white" stroke="{color}" stroke-width="3"{dash}/>')
 
 if ref=='Rpre_fb':txt(b+20,y-15,ref,21,color=color)
 else:txt(mid,y-27,ref,21,'middle',color)
 txt(mid,y+40,val,22,'middle',color,600)
def vr(x,y1,y2,ref,val,dnp=False,right=False):
 mid=(y1+y2)/2;color='#a36d36' if dnp else '#224657'
 wire([(x,y1),(x,mid-28)],color);wire([(x,mid+28),(x,y2)],color)
 dash=' stroke-dasharray="6 4"' if dnp else ''
 add(f'<rect x="{x-11}" y="{mid-28}" width="22" height="56" fill="white" stroke="{color}" stroke-width="3"{dash}/>')
 tx=x+26 if right else x-26;anchor='start' if right else 'end'
 txt(tx,mid-3,ref,20,anchor,color);txt(tx,mid+28,val,21,anchor,color,600)
def hc(a,b,y,ref,val,dnp=False):
 mid=(a+b)/2;color='#a36d36' if dnp else '#224657'
 wire([(a,y),(mid-10,y)],color);wire([(mid+10,y),(b,y)],color)
 wire([(mid-10,y-26),(mid-10,y+26)],color);wire([(mid+10,y-26),(mid+10,y+26)],color)
 txt(mid,y-43,ref,22,'middle',color);txt(mid,y+54,val,23,'middle',color,600)
def vc(x,y1,y2,ref,val,dnp=False):
 mid=(y1+y2)/2;color='#a36d36' if dnp else '#224657'
 wire([(x,y1),(x,mid-9)],color);wire([(x,mid+9),(x,y2)],color)
 wire([(x-23,mid-9),(x+23,mid-9)],color);wire([(x-23,mid+9),(x+23,mid+9)],color)
 txt(x+34,mid-3,ref,20,color=color);txt(x+34,mid+27,val,21,color=color,weight=600)
def testpoint(x,y,ref):
 port(x,y);txt(x,y-23,ref,20,'middle',color='#257f86')
def box(x,y,w,h,label):
 add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#f8fafb" stroke="#d6e3e9" stroke-width="2"/>')
 txt(x+25,y+43,label,26,weight=700)

add('<svg xmlns="http://www.w3.org/2000/svg" width="2000" height="2300" viewBox="0 0 2000 2300" role="img" aria-labelledby="title desc">')
add('<title id="title">V7 AD8336 首版PCB外围补全参考图</title><desc id="desc">包含4倍前置、级间隔直、0欧调试位、供电去耦与选装电感、GPOS滤波、测试终端和C1预留，明确默认装配状态。</desc>')
add('<rect width="2000" height="2300" fill="white"/><g font-family="PingFang SC, Noto Sans CJK SC, Microsoft YaHei, sans-serif" stroke-linecap="round" stroke-linejoin="round">')
add('<rect width="2000" height="135" fill="#edf5f8"/>')
txt(65,57,'V7 · AD8336 首版 PCB 外围补全参考',36,weight=700)
txt(65,102,'前置 4 倍 + VGA  |  ±5 V 供电  |  LFCSP-16  |  引脚位置按阅读排列，不代表封装方向',22)
txt(1935,55,'蓝黑：默认安装',22,'end',weight=600)
txt(1935,101,'棕色 DNP：预留焊盘，默认不装',21,'end',color='#a36d36')

add('<rect x="820" y="330" width="400" height="500" rx="12" fill="#f3f8fc" stroke="#224657" stroke-width="3"/>')
txt(1020,390,'U6  AD8336',31,'middle',weight=700)
txt(1020,540,'片内前置 → VGA',26,'middle',color='#48758a')
txt(1020,577,'前置增益 = 4 V/V',25,'middle',weight=600)
wire([(700,480),(820,480)]);txt(795,468,'4',21,'end');txt(845,490,'INPP',25,weight=600)
wire([(680,650),(820,650)]);txt(795,638,'5',21,'end');txt(845,660,'INPN',25,weight=600)
wire([(1220,420),(1430,420)]);txt(1245,405,'1',21);txt(1195,430,'VOUT',25,'end',weight=600)
wire([(1220,560),(1770,560)]);txt(1245,545,'9',21);txt(1195,570,'VGAI',25,'end',weight=600)
wire([(1220,650),(1390,650)]);txt(1245,635,'8',21);txt(1195,660,'PRAO',25,'end',weight=600)
wire([(920,330),(920,220)]);port(920,220);txt(920,188,'+5VA_LOCAL',23,'middle',weight=600);txt(907,315,'13',21,'end');txt(920,430,'VPOS',22,'middle')
wire([(1080,330),(1080,220),(1740,220)]);port(1740,220);txt(1095,312,'11',21);txt(1080,461,'GPOS',22,'middle')
txt(1460,184,'GPOS_CTRL',26,'middle',weight=600)
txt(1460,264,'接下方控制滤波输出，同名网络相连',22,'middle',color='#526779')

port(95,480);hr(95,270,480,'R_IN','0 Ω')
hc(270,510,480,'Cinter','33 µF · 无极性')
wire([(510,480),(700,480)]);dot(580,480)
txt(95,389,'来自 U5 输出',24,weight=600);txt(95,421,'gain_buf_out',21,color='#526779')
txt(685,440,'pre_in',22,'middle',color='#526779')
vr(580,480,690,'Rinter_bias','10 kΩ');gnd(580,690)
dot(130,480);vr(130,480,690,'R_TERM_IN','49.9 Ω · DNP',True,True);gnd(130,690)
txt(150,749,'仅 50 Ω 仪器测试时选装',20,color='#a36d36')
component('R_IN','gain_buf_out','inter_left','0')
component('R_TERM_IN','gain_buf_out','AGND','49.9','DNP','50-ohm test termination only')
component('Cinter','inter_left','pre_in','33u',note='nonpolar; ESR/leakage and effective capacitance require part selection')
component('Rinter_bias','pre_in','AGND','10k')

hr(1430,1680,420,'R_OUT','0 Ω');wire([(1680,420),(1890,420)]);testpoint(1890,420,'TP_OUT')
txt(1545,350,'gain_device_out',23,'middle',color='#526779')
txt(1620,500,'接 U7 / OPA810 低通输入',23,'middle',weight=600)
component('R_OUT','pre_vga_out','gain_device_out','0',note='replace only after output-load stability evaluation')

vr(1770,560,650,'R_VGA','0 Ω',right=True)
hc(1390,1690,650,'Cpre_vga','33 µF · 无极性');wire([(1690,650),(1770,650)])
component('Cpre_vga','pre_out','vga_link','33u',note='nonpolar')
component('R_VGA','vga_link','vga_in','0')
txt(1535,760,'保留 V7 的 PRAO → 电容 → VGAI 隔直结构',21,'middle',color='#526779')

for x,num,label in [(850,'EP','EPAD'),(930,'10','VNEG'),(1010,'3','VCOM'),(1090,'2','PWRA'),(1170,'12','GNEG')]:
 txt(x,798,label,19,'middle');txt(x+9,853,num,19)
 if label=='GNEG':
  wire([(x,830),(x,890)]);port(x,890);txt(x,925,'GNEG_CTRL',18,'middle',weight=600)
 else:
  wire([(x,830),(x,920)])
  if label=='VNEG':port(x,920);txt(x,966,'−5VA_LOCAL',20,'middle',weight=600)
  else:gnd(x,920)
for y,num in [(686,6),(706,7),(726,14),(746,15),(766,16)]:
 wire([(1220,y),(1253,y)]);wire([(1255,y-6),(1267,y+6)]);wire([(1255,y+6),(1267,y-6)])
 txt(1200,y+6,str(num)+' NC',17,'end')

# Feedback and optional bandwidth capacitor use the same two nodes.
dot(680,650);vr(680,650,865,'Rpre_g','100 Ω · 0.1%');gnd(680,865)
dot(740,650);wire([(740,650),(740,1000),(840,1000)])
hr(840,1120,1000,'Rpre_fb','300 Ω · 0.1%')
wire([(1120,1000),(1320,1000),(1320,650)]);dot(1320,650)
wire([(840,1000),(840,1110)]);wire([(1120,1000),(1120,1110)]);dot(840,1000);dot(1120,1000)
hc(840,1120,1110,'C_BW（原图 C1）','DNP · 容值待频响实测',True)
txt(1020,1210,'前置增益：1 + 300 / 100 = 4；C_BW 默认开路',24,'middle',weight=600)
component('Rpre_g','pre_fb','AGND','100',note='0.1%')
component('Rpre_fb','pre_out','pre_fb','300',note='0.1%')
component('C_BW','pre_out','pre_fb','TBD','DNP','original evaluation board C1; no default value')

wire([(1320,820),(1770,820)]);dot(1320,820);dot(1460,820);testpoint(1460,820,'TP_PRE')
vr(1770,820,1020,'R_TERM_PRE','49.9 Ω · DNP',True);gnd(1770,1020)
txt(1500,1100,'NC 6 / 7 / 14 / 15 / 16 悬空',21,'middle',weight=600)
txt(1500,1140,'EPAD 接 AGND，布置散热过孔',21,'middle')
txt(1500,1180,'图内地符号均为 AGND',20,'middle',color='#526779')
component('R_TERM_PRE','pre_out','AGND','49.9','DNP','monitor PRAO with high-impedance probe by default')

# Supply options: resistor is fitted by default; inductor is an alternative.
for x,title,rail_in,rail_out,tag in [(65,'正电源隔离 / 滤波 / 去耦','+5VA_IN','+5VA_LOCAL','P'),(1040,'负电源隔离 / 滤波 / 去耦','−5VA_IN','−5VA_LOCAL','N')]:
 box(x,1270,895,385,title)
 y=1430
 port(x+50,y);wire([(x+50,y),(x+280,y)]);txt(x+50,y-27,rail_in,20)
 hr(x+280,x+540,y,'R_PWR_'+tag,'0 Ω · 默认')
 wire([(x+540,y),(x+825,y)]);port(x+825,y);txt(x+825,y-28,rail_out,20,'end')
 wire([(x+280,y),(x+280,1360),(x+365,1360)],'#a36d36')
 wire([(x+455,1360),(x+540,1360),(x+540,y)],'#a36d36')
 d=f'M {x+365} 1360 '+''.join('a 11.25 16 0 0 1 22.5 0 ' for _ in range(4))
 add(f'<path d="{d}" fill="none" stroke="#a36d36" stroke-width="3"/>')
 txt(x+555,1352,'L_PWR_'+tag+' 120 nH · DNP',19,color='#a36d36')
 dot(x+280,y);dot(x+540,y)
 for xx,ref,value in [(x+150,'C_IN_'+tag,'10 µF'),(x+560,'C_HF_'+tag,'100 nF'),(x+730,'C_LOCAL_'+tag,'10 µF')]:
  dot(xx,y);vc(xx,y,1550,ref,value);gnd(xx,1550)
 txt(x+25,1612,'R_PWR 与 L_PWR 二选一；默认装 0 Ω，电感选装后需验证 LC 响应。',19)
 txt(x+25,1641,'电容均为无极性陶瓷；100 nF 靠近 13 / 10 脚，10 µF 核对有效容值。',19,color='#526779')
 n_in=rail_in.replace('−','-');n_out=rail_out.replace('−','-')
 component('R_PWR_'+tag,n_in,n_out,'0',note='default fitted; do not fit together with parallel inductor')
 component('L_PWR_'+tag,n_in,n_out,'120n','DNP','alternative to R_PWR; part rating and LC damping must be validated')
 for ref,node,val in [('C_IN_'+tag,n_in,'10u'),('C_HF_'+tag,n_out,'100n'),('C_LOCAL_'+tag,n_out,'10u')]:component(ref,node,'AGND',val,note='nonpolar ceramic; verify effective capacitance')

box(65,1695,1870,440,'增益控制滤波与参考地  /  上方同名网络相连')
port(125,1900);wire([(125,1900),(350,1900)])
hr(350,620,1900,'R_GAIN','100 Ω · 0.1%')
wire([(620,1900),(1315,1900)]);port(1315,1900)
txt(125,1815,'来自外部 DAC + 电平转换 / 缓冲',23,weight=600)
txt(125,1850,'GAIN_DRV：低阻抗双极性电压源',21,color='#526779')
txt(1315,1865,'GPOS_CTRL → U6.11',22,'end',weight=600)
dot(760,1900);vc(760,1900,2020,'C_GAIN','1 nF · C0G');gnd(760,2020)
dot(1080,1900);vc(1080,1900,2020,'C_GAIN_SLOW','100 nF · DNP',True);gnd(1080,2020)
component('R_GAIN','GAIN_DRV','GPOS_CTRL','100',note='0.1%; new control filter, recalibrate pin voltage if needed')
component('C_GAIN','GPOS_CTRL','AGND','1n',note='C0G, 5%')
component('C_GAIN_SLOW','GPOS_CTRL','AGND','100n','DNP','optional slow filter, changes gain-switching settling')
port(1530,1835);txt(1530,1802,'GNEG_CTRL → U6.12',22,'middle',weight=600)
vr(1530,1835,2015,'R_GNEG','0 Ω',right=True);gnd(1530,2015)
component('R_GNEG','GNEG_CTRL','AGND','0')
wire([(1530,1835),(1760,1835)]);dot(1530,1835)
vc(1760,1835,2015,'C_GNEG','1 nF · DNP',True);gnd(1760,2015)
component('C_GNEG','GNEG_CTRL','AGND','1n','DNP','redundant when R_GNEG=0; alternative bias configuration only')
txt(95,2090,'默认 R_GAIN / C_GAIN：τ ≈ 0.1 µs；外接低阻抗理想源时，7τ ≈ 0.7 µs（不含芯片、DAC 与缓冲器响应）。',21)
txt(95,2120,'若选装 C_GAIN_SLOW，τ ≈ 10.1 µs，7τ ≈ 71 µs；切档后需留出实际测得的稳定时间。',21,color='#526779')

add('<line x1="65" y1="2170" x2="1935" y2="2170" stroke="#d6e3e9" stroke-width="2"/>')
txt(65,2205,'控制范围：GPOS − GNEG ≈ −0.417 ～ +0.574 V；GAIN_DRV 需覆盖此范围及偏置误差，不能直接接单极性 DAC 输出。',21)
txt(65,2242,'状态：完成模块外围与调试预留；DAC / 缓冲器型号、电源发生器另页设计。新增滤波和实际器件尚未完成整链仿真 / 实测验证。',21,color='#526779')
txt(65,2278,'依据：本地 AD8336 Rev.G 第 7、22、24–25 页及 V7 连接。图中位号为绘制参考，整板统一编号后执行 EDA ERC。',20,color='#526779')
add('</g></svg>')
svg='\n'.join(parts)+'\n'
(OUT/'V7_AD8336_外围补全参考.svg').write_text(svg)
u6={'1':'pre_vga_out','2':'AGND','3':'AGND','4':'pre_in','5':'pre_fb','6':'NC','7':'NC','8':'pre_out','9':'vga_in','10':'-5VA_LOCAL','11':'GPOS_CTRL','12':'GNEG_CTRL','13':'+5VA_LOCAL','14':'NC','15':'NC','16':'NC','EPAD':'AGND'}
(OUT/'full_connections.json').write_text(json.dumps(dict(U6=u6,components=CIRCUIT),ensure_ascii=False,indent=2)+'\n')
import csv,xml.etree.ElementTree as ET
ET.fromstring(svg)
with (OUT/'外围补全_装配清单.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['位号','节点1','节点2','数值','默认装配','备注'])
 for c in CIRCUIT:w.writerow([c['ref'],c['node1'],c['node2'],c['value'],c['assembly'],c['note']])
print('Created SVG, connections and assembly table:',len(CIRCUIT),'passive component positions')
