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
add('<svg xmlns="http://www.w3.org/2000/svg" width="2000" height="1510" viewBox="0 0 2000 1510" role="img" aria-labelledby="title desc">')
add('<title id="title">V7 AD8336 前置4倍与VGA模块原理图</title><desc id="desc">LFCSP16引脚、300欧姆与100欧姆前置反馈、33微法无极性耦合、双5伏供电去耦及外部增益控制接口。</desc>')
add('<rect width="2000" height="1510" fill="#fff"/><g font-family="PingFang SC, Noto Sans CJK SC, Microsoft YaHei, sans-serif" stroke-linecap="round" stroke-linejoin="round">')
add('<rect x="0" y="0" width="2000" height="135" fill="#edf5f8"/>')
txt(65,58,'V7 · AD8336 前置 4 倍 + VGA',38,weight=700)
txt(65,102,'PCB 原理图绘制参考  |  ±5 V 供电  |  U6：LFCSP-16（4 mm × 4 mm，带 EPAD）',23)
txt(1935,58,'模拟信号模块',23,'end',color='#426778')
txt(1935,101,'外部 DAC / 电平转换另画',22,'end',color='#426778')
# Functional symbol; pin positions are arranged for signal flow.
add('<rect x="820" y="330" width="400" height="500" rx="12" fill="#f3f8fc" stroke="#224657" stroke-width="3"/>')
txt(1020,390,'U6  AD8336',31,'middle',weight=700)
txt(1020,540,'片内前置 → VGA',26,'middle',color='#48758a')
txt(1020,577,'前置增益 = 4 V/V',25,'middle',weight=600)
wire([(700,480),(820,480)]);txt(795,468,'4',21,'end');txt(845,490,'INPP',25,weight=600)
wire([(680,650),(820,650)]);txt(795,638,'5',21,'end');txt(845,660,'INPN',25,weight=600)
wire([(1220,420),(1320,420)]);txt(1245,405,'1',21);txt(1195,430,'VOUT',25,'end',weight=600)
wire([(1220,560),(1320,560)]);txt(1245,545,'9',21);txt(1195,570,'VGAI',25,'end',weight=600)
wire([(1220,650),(1320,650)]);txt(1245,635,'8',21);txt(1195,660,'PRAO',25,'end',weight=600)
wire([(920,330),(920,220)]);port(920,220);txt(920,190,'+5VA',26,'middle',weight=600);txt(907,315,'13',21,'end');txt(920,430,'VPOS',22,'middle')
wire([(1080,330),(1080,220),(1810,220)]);port(1810,220);txt(1095,312,'11',21);txt(1080,461,'GPOS',22,'middle')
txt(1450,184,'外部增益控制输入',26,'middle',weight=600)
txt(1450,261,'GPOS − GNEG ≈ −0.417 ～ +0.574 V',23,'middle')
txt(1450,297,'GNEG = AGND；单电源 DAC 需电平转换',21,'middle',color='#526779')
# Input coupling and bias return.
port(95,480);wire([(95,480),(270,480)]);ch(270,510,480,'Cinter','33 µF · 无极性')
wire([(510,480),(700,480)]);dot(580,480)
txt(95,420,'来自 U5 输出',26,weight=600);txt(95,453,'gain_buf_out',22,color='#526779')
txt(685,440,'pre_in',22,'middle',color='#526779')
rv(580,480,690,'Rinter_bias','10 kΩ');gnd(580,690)

# Preamp feedback.
dot(680,650);rv(680,650,865,'Rpre_g','100 Ω · 0.1%');gnd(680,865)
dot(740,650);wire([(740,650),(740,1000),(840,1000)])
rh(840,1120,1000,'Rpre_fb','300 Ω · 0.1%')
wire([(1120,1000),(1320,1000),(1320,650)]);dot(1320,650)
txt(1020,1090,'前置增益：1 + 300 / 100 = 4',26,'middle',weight=600)
# AC interstage link.
wire([(1320,650),(1390,650)]);ch(1390,1690,650,'Cpre_vga','33 µF · 无极性')
wire([(1690,650),(1770,650),(1770,560),(1320,560)])
txt(1530,760,'PRAO 经电容接 VGAI，保留 V7 隔直结构',22,'middle',color='#526779')
# Output.
wire([(1320,420),(1840,420)]);port(1840,420)
txt(1545,373,'gain_device_out',23,'middle',color='#526779')
txt(1545,462,'接后级 OPA810 低通输入',25,'middle',weight=600)
# Power, ground, and mode pins.
for x,num,label in [(850,'EP','EPAD'),(930,'10','VNEG'),(1010,'3','VCOM'),(1090,'2','PWRA'),(1170,'12','GNEG')]:
 wire([(x,830),(x,920)])
 txt(x,798,label,19,'middle');txt(x+9,853,num,19)
 if label=='VNEG':
  port(x,920);txt(x,960,'−5VA',23,'middle',weight=600)
 else:gnd(x,920)
txt(1580,982,'地符号均为 AGND',20,'middle',color='#526779')
# NC pins have explicit no-connect markers.
for y,num in [(686,6),(706,7),(726,14),(746,15),(766,16)]:
 wire([(1220,y),(1253,y)])
 wire([(1255,y-6),(1267,y+6)]);wire([(1255,y+6),(1267,y-6)])
 txt(1200,y+6,str(num)+' NC',17,'end')
txt(1590,845,'NC 6 / 7 / 14 / 15 / 16：悬空',22,'middle',weight=600)
# Local decoupling is drawn separately and connected by rail names.
for x,title,rail,prefix in [(65,'正电源就地去耦','+5VA','P'),(1040,'负电源就地去耦','−5VA','N')]:
 add(f'<rect x="{x}" y="1140" width="895" height="245" rx="12" fill="#f8fafb" stroke="#d6e3e9" stroke-width="2"/>')
 txt(x+25,1178,title,25,weight=600)
 port(x+85,1225);wire([(x+85,1225),(x+610,1225)]);txt(x+75,1210,rail,24,weight=600)
 for xx,name,value in [(x+300,'Cdec_'+prefix,'100 nF'),(x+610,'Cbulk_'+prefix,'10 µF')]:
  dot(xx,1225);cv(xx,1225,1325,name,value);gnd(xx,1325)
 txt(x+26,1371,'100 nF 靠近电源脚；10 µF 选无极性陶瓷，封装按有效容值核对',20,color='#526779')
add('<line x1="65" y1="1415" x2="1935" y2="1415" stroke="#d6e3e9" stroke-width="2"/>')
txt(65,1451,'布局：反馈电阻靠近 5 / 8 脚；EPAD 接地并布置散热过孔。33 µF 的漏电、ESR 与封装需在选型时核对。',22)
txt(65,1487,'依据：AD8336 Rev.G 第 7、22、24–25 页 + V7 连接；本图无 49.9 Ω 测试终端，未包含外部 DAC、电源发生器与 PCB 寄生。',20,color='#526779')
add('</g></svg>')
svg='\n'.join(parts)+'\n'
(OUT/'V7_AD8336_模块原理图.svg').write_text(svg)
connections={
 'U6':{'1':'gain_device_out','2':'AGND','3':'AGND','4':'pre_in','5':'pre_fb','6':'NC','7':'NC','8':'pre_out','9':'vga_in','10':'-5VA','11':'gpos','12':'AGND','13':'+5VA','14':'NC','15':'NC','16':'NC','EPAD':'AGND'},
 'Cinter':['gain_buf_out','pre_in','33u, nonpolar'],
 'Rinter_bias':['pre_in','AGND','10k'],
 'Rpre_fb':['pre_out','pre_fb','300'],
 'Rpre_g':['pre_fb','AGND','100'],
 'Cpre_vga':['pre_out','vga_in','33u, nonpolar'],
 'Cdec_P':['+5VA','AGND','100n'], 'Cbulk_P':['+5VA','AGND','10u, ceramic'],
 'Cdec_N':['-5VA','AGND','100n'], 'Cbulk_N':['-5VA','AGND','10u, ceramic']}
(OUT/'connections.json').write_text(json.dumps(connections,ensure_ascii=False,indent=2)+'\n')
import xml.etree.ElementTree as ET
ET.fromstring(svg)
print(OUT/'V7_AD8336_模块原理图.svg')
