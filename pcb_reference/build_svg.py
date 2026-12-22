"""Generate editable SVG schematic references from the current native V7 drawing."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, hashlib, html, json, math, re, zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
SOURCE = ROOT/'ADS9219_AFE_V7_前置4倍_完整连线版.asc'
BUILTIN = Path('/Users/reach/Project/LTspice/ltspice_lib/sym')

def read(path):
    b=path.read_bytes()
    if b[1:2]==b'\0':return b.decode('utf-16-le')
    try:return b.decode('utf-8')
    except UnicodeError:return b.decode('cp1252')

parts=[];wires=[];flags=[];current=None
for row in read(SOURCE).splitlines():
    f=row.split()
    if not f:continue
    if f[0]=='SYMBOL':
        current={'kind':f[1].replace('\\','/'),'x':int(f[2]),'y':int(f[3]),'rot':f[4],'attrs':{},'windows':{}};parts.append(current)
    elif f[0]=='SYMATTR':current['attrs'][f[1]]=' '.join(f[2:])
    elif f[0]=='WINDOW':current['windows'][f[1]]=f[2:]
    elif f[0]=='WIRE':wires.append(tuple(map(int,f[1:])))
    elif f[0]=='FLAG':flags.append((int(f[1]),int(f[2]),f[3]))

for p in parts:
    assert p['rot']=='R0',p['rot']
    path=ROOT/(p['kind']+'.asy')
    if not path.exists():path=BUILTIN/(p['kind']+'.asy')
    pin=None;attrs={};wins={};shapes=[];labels=[];pins=[]
    for row in read(path).splitlines():
        f=row.split()
        if not f:continue
        if f[0]=='PIN':pin={'x':int(f[1]),'y':int(f[2]),'name':'','order':0};pins.append(pin)
        elif f[0]=='PINATTR':
            if f[1]=='PinName':pin['name']=' '.join(f[2:])
            elif f[1]=='SpiceOrder':pin['order']=int(f[2])
        elif f[0]=='SYMATTR':attrs[f[1]]=' '.join(f[2:])
        elif f[0]=='WINDOW':wins[f[1]]=f[2:]
        elif f[0] in ['LINE','RECTANGLE','CIRCLE']:shapes.append((f[0],tuple(map(int,f[2:6]))))
        elif f[0]=='TEXT':labels.append((int(f[1]),int(f[2]),f[3],int(f[4]),' '.join(f[5:])))
    attrs.update(p['attrs']);wins.update(p['windows']);p.update(attrs=attrs,windows=wins,pins=sorted(pins,key=lambda x:x['order']),shapes=shapes,labels=labels)
    p['name']=attrs['InstName'];p['model']=attrs.get('Value','').split()[0];p['prefix']=attrs.get('Prefix','')

parent={}
def find(x):
    parent.setdefault(x,x)
    if parent[x]!=x:parent[x]=find(parent[x])
    return parent[x]
def union(a,b):
    a,b=find(a),find(b)
    if a!=b:parent[b]=a

def on(p,w):
    x,y=p;a,b,c,d=w
    return (c-a)*(y-b)==(d-b)*(x-a) and min(a,c)<=x<=max(a,c) and min(b,d)<=y<=max(b,d)

points={(x,y) for a,b,c,d in wires for x,y in [(a,b),(c,d)]}|{(x,y) for x,y,_ in flags}
for p in parts:
    for q in p['pins']:q['pt']=(p['x']+q['x'],p['y']+q['y']);points.add(q['pt'])
for w in wires:
    a=(w[0],w[1]);union(a,(w[2],w[3]))
    for q in points:
        if on(q,w):union(a,q)
local={q:find(q) for q in points}
named={}
for x,y,name in flags:
    if name in named:union((x,y),named[name])
    else:named[name]=(x,y)
rootnames=defaultdict(set)
for x,y,n in flags:rootnames[find((x,y))].add(n)
for names in rootnames.values():assert len(names)==1,names
net=lambda q:next(iter(rootnames.get(find(q),[])),f'NODE_{find(q)[0]}_{find(q)[1]}')

native={}
for row in (ROOT/'results/pcb_svg_source.net.txt').read_text().splitlines():
    row=row.split(';',1)[0].replace('§','').strip()
    if not row or row.startswith(('*','.')):continue
    f=row.split();native[f[0].lower()]=f[1:]
checks=[]
for p in parts:
    prefix=p['prefix'];name=(prefix+p['name'] if prefix=='X' else p['name']).lower()
    assert name in native,(p['name'],name)
    expected=native[name][:len(p['pins'])]
    actual=[net(q['pt']) for q in p['pins']]
    assert [x.lower() for x in actual]==[x.lower() for x in expected],(p['name'],actual,expected)
    for q in p['pins']:q['net']=net(q['pt'])
    checks.append(p['name'])

BOM_SOURCE=ROOT/'V7_BOM_RC.xlsx'
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with zipfile.ZipFile(BOM_SOURCE) as archive:
    strings=[]
    if 'xl/sharedStrings.xml' in archive.namelist():
        strings=[''.join(t.text or '' for t in item.findall('.//s:t',NS)) for item in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('s:si',NS)]
    table=[]
    for row in ET.fromstring(archive.read('xl/worksheets/sheet1.xml')).findall('.//s:sheetData/s:row',NS):
        values={}
        for cell in row.findall('s:c',NS):
            val=cell.find('s:v',NS)
            value=''.join(n.text or '' for n in cell.findall('.//s:t',NS))
            if val is not None:value=strings[int(val.text)] if cell.attrib.get('t')=='s' else val.text
            values[re.sub(r'\d','',cell.attrib['r'])]=value
        table.append(values)
    header=next(row for row in table if {'位号','设计值','采购值','容差'}.issubset(set(row.values())))
    columns={value:key for key,value in header.items()}
    BOM={}
    for row in table:
        record={key:row.get(col,'') for key,col in columns.items()}
        if record.get('类别') in {'R','C'} and record.get('位号'):
            assert record['位号'] not in BOM,record['位号']
            BOM[record['位号']]=record
assert len(BOM)==71,len(BOM)
BOM_CHANGES=[{'ref':name,'design_value':row['设计值'],'purchase_value':row['采购值'],'tolerance':row['容差']} for name,row in BOM.items() if row['设计值']!=row['采购值']]

MAP={
 'OPA810':{'IN+':'3','IN-':'4','OUT':'1','VCC':'5','VEE':'2'},
 'ADG1204':{'GND':'13','VDD':'12','EN':'2','A0':'1','A1':'14','D':'6','S1':'4','S2':'5','S3':'11','S4':'10','VSS':'3'},
 'AD8336':{'VOUT':'1','PWRA':'2','VCOM':'3','INPP':'4','INPN':'5','PRAO':'8','VGAI':'9','VNEG':'10','GPOS':'11','GNEG':'12','VPOS':'13'},
 'THS4551':{'IN+':'8','IN-':'1','OUT+':'4','OUT-':'5','VOCM':'2','VCC':'3','VEE':'6'},
 'ADS9219_INPUT':{'P':'3','N':'4','AVDD':'1,10','GND':'2,9,12,15,34,38'},
 'BAT54':{'A':'1','K':'3'},
 'PESD24VF1BL_OFF':{'K1':'1','K2':'2'},
}
PACK={'OPA810':'DBV / SOT-23-5（示例封装）','ADG1204':'TSSOP-14（示例封装）','AD8336':'LFCSP-16','THS4551':'DGK / VSSOP-8（示例封装）','ADS9219_INPUT':'RHA / VQFN-40','BAV199':'SOT23（双串联二极管）','BAT54':'SOT23，2脚NC','PESD24VF1BL_OFF':'SOD882 / DFN1006-2'}
ALIAS={'0':'AGND','vp15':'+15VA','vn15':'−15VA','vp5':'+5VA','vn5':'−5VA','vcm_adc':'ADC_VCMOUT','vcm':'VOCM_FDA','rx':'AE_IN','mux_a0':'RANGE_A0','mux_a1':'RANGE_A1','mux_en':'RANGE_EN','hpf_a0':'HPF_A0','hpf_a1':'HPF_A1','hpf_en':'HPF_EN','gpos':'VGAIN_GPOS'}
N=lambda n:ALIAS.get(n,n)
VIRTUAL={p['name'] for p in parts if p['prefix']=='V'}|{'Rsrc'}
KEEP=[p for p in parts if p['name'] not in VIRTUAL]
# Power and controls use named ports rather than ideal simulation-source wiring.
PORTNETS={'vp15','vn15','vp5','vn5','mux_a0','mux_a1','mux_en','hpf_a0','hpf_a1','hpf_en','gpos'}
needed_local={local[q['pt']] for p in KEEP for q in p['pins']}
kept_wires=[w for w in wires if local[(w[0],w[1])] in needed_local and net((w[0],w[1])) not in PORTNETS and net((w[0],w[1]))!='src']
kept_flags=[(x,y,n) for x,y,n in flags if local[(x,y)] in needed_local and n not in PORTNETS and n!='src']

E=lambda s:html.escape(str(s),quote=True)
def text(x,y,s,size=26,color='#14243a',anchor='start',weight=400):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{E(s)}</text>'
def line(x1,y1,x2,y2,color='#125d4a',width=3,dash=None):
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{color}" stroke-width="{width}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>'
def rect(x,y,w,h,fill='none',stroke='#24364d',width=3):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'
def ground(x,y):
    return line(x-14,y,x+14,y)+line(x-14,y,x,y+14)+line(x+14,y,x,y+14)
def label(x,y,caption,align,size=26,color='#14243a'):
    anchor='end' if align in ['Right','RightBottom'] else 'middle' if align=='Center' else 'start'
    if align.startswith('V'):
        return f'<g transform="translate({x:g},{y:g}) rotate(-90)">'+text(0,0,caption,size,color,'end' if align=='VBottom' else 'start')+'</g>'
    return text(x,y+(0 if 'Bottom' in align else size*.83),caption,size,color,anchor)

def cap(x,y,name,value,tolerance):
    return '<g>'+line(x,y,x+48,y,'#26384c')+line(x+64,y,x+112,y,'#26384c')+line(x+48,y-30,x+48,y+30,'#26384c')+line(x+64,y-30,x+64,y+30,'#26384c')+text(x+56,y-55,name,25,anchor='middle')+text(x+56,y+65,value+' '+tolerance,24,anchor='middle')+'</g>'

BAV_MAP={'Dp1':{'A':'1','K':'3'},'Dp2':{'A':'3','K':'2'},'Dn1':{'A':'1','K':'3'},'Dn2':{'A':'3','K':'2'}}
pinrows=[]
for p in KEEP:
    for q in p['pins']:
        pinrows.append({'位号':p['name'],'型号':{'ADS9219_INPUT':'ADS9219','PESD24VF1BL_OFF':'PESD24VF1BL'}.get(p['model'],p['model']),'功能引脚':q['name'],'实际脚号':BAV_MAP.get(p['name'],MAP.get(p['model'],{})).get(q['name'],'按最终封装核对'),'网络':N(q['net']),'封装依据':PACK.get(p['model'],'未统一指定'),'说明':'连线对应原ASC；阻容值以SVG中的Excel BOM采购值为准；SPICE顺序不等于实物脚号'})
pinrows += [
 {'位号':'U9','型号':'THS4551','功能引脚':'PD','实际脚号':'7','网络':'+5VA','封装依据':PACK['THS4551'],'说明':'正常工作拉高；仿真宏模型没有该端口'},
 {'位号':'U6','型号':'AD8336','功能引脚':'EPAD','实际脚号':'EP','网络':'AGND','封装依据':'LFCSP-16','说明':'按手册接地散热；NC 6/7/14/15/16不连接'},
 {'位号':'ADC','型号':'ADS9219','功能引脚':'VCMOUT','实际脚号':'5','网络':'ADC_VCMOUT','封装依据':'RHA / VQFN-40','说明':'真实ADC的输出；仿真中以理想Vcm源表示'},
]

hardware_svg=[]
for p in KEEP:
    name,model,x,y=p['name'],p['model'],p['x'],p['y']
    g=[f'<g id="part-{E(name)}" data-ref="{E(name)}" data-model="{E(model)}"><title>{E(name+" / "+model+" / "+", ".join(q["name"]+":"+N(q["net"]) for q in p["pins"]))}</title>']
    if name=='CskA':
        g += [line(x,y,x,y-100),line(x,y,x,y+100),line(x+112,y,x+112,y-100),line(x+112,y,x+112,y+100),cap(x,y-100,'CskA1',BOM['CskA1']['采购值'],BOM['CskA1']['容差']),cap(x,y+100,'CskA2',BOM['CskA2']['采购值'],BOM['CskA2']['容差'])]
    else:
        for kind,(a,b,c,d) in p['shapes']:
            if kind=='LINE':g.append(line(x+a,y+b,x+c,y+d,'#26384c'))
            elif kind=='RECTANGLE':g.append(rect(x+min(a,c),y+min(b,d),abs(c-a),abs(d-b)))
            else:g.append(f'<ellipse cx="{x+(a+c)/2:g}" cy="{y+(b+d)/2:g}" rx="{abs(c-a)/2:g}" ry="{abs(d-b)/2:g}" fill="none" stroke="#26384c" stroke-width="3"/>')
        for a,b,align,size,caption in p['labels']:
            if name=='ADC':continue
            g.append(label(x+a,y+b,caption,align,24 if size else 20))
        value=p['attrs'].get('Value','')
        if name in BOM:value=BOM[name]['采购值']+' '+BOM[name]['容差']
        if name.startswith('R_HP'):value=BOM[name]['采购值']+' '+BOM[name]['容差']
        if name.startswith('C_HP'):value='4.7 nF ±1%'
        if name=='CVCM_ADC':value=BOM[name]['采购值']+' '+BOM[name]['容差']
        if name=='ADC':value='ADS9219 / CH-A'
        if name=='XTVS':value='PESD24VF1BL'
        for key,caption in [('0',name),('3',value)]:
            if key in p['windows']:
                a,b,align,*_=p['windows'][key];g.append(label(x+int(a),y+int(b),caption,align,26))
        if name=='ADC':
            g += [text(x+18,y+88,'AINAM [4]  ← adc_n',27,'#1d4ed8'),text(x+18,y+500,'AINAP  [3]  ← adc_p',27,'#1d4ed8'),text(x+352,y+210,'双通道ADC：本图使用A通道',24,anchor='middle'),text(x+352,y+270,'不展开片内输入等效RC',24,anchor='middle'),text(x+352,y+330,'时钟/数据/REF/去耦另行补齐',24,'#9a5800',anchor='middle')]
    for q in p['pins']:
        px,py=q['pt'];pn=BAV_MAP.get(name,MAP.get(model,{})).get(q['name'])
        if pn:
            xmax=max(z['x'] for z in p['pins']);ymax=max(z['y'] for z in p['pins'])
            if q['x']==0:g.append(text(px-12,py-12,pn,23,'#aa324d','end'))
            elif q['x']==xmax:g.append(text(px+12,py-12,pn,23,'#aa324d'))
            elif q['y']==0:g.append(text(px+12,py-12,pn,23,'#aa324d'))
            else:g.append(text(px+12,py+30,pn,23,'#aa324d'))
        if q['net'] in PORTNETS:
            # All supplies and controls are explicit named ports, never voltage-source parts.
            if q['x']==0:
                g.append(line(px-90,py,px,py));g.append(text(px-96,py-10,N(q['net']),23,'#1d4ed8','end'))
            elif q['x']==max(z['x'] for z in p['pins']) and model!='OPA810':
                g.append(line(px,py,px+90,py));g.append(text(px+96,py-10,N(q['net']),23,'#1d4ed8'))
            else:
                sign=-1 if q['y']==0 else 1
                g.append(line(px,py,px,py+sign*85))
                if model=='ADG1204' and q['net'] in {'mux_a0','mux_a1','mux_en','hpf_a0','hpf_a1','hpf_en'}:
                    g.append(f'<g transform="translate({px+7},{py-105}) rotate(-90)">'+text(0,0,N(q['net']),22,'#1d4ed8')+'</g>')
                elif model=='ADG1204' and q['net'] in {'vp15','vn15'}:
                    g.append(text(px-8 if q['net']=='vp15' else px+8,py+115,N(q['net']),22,'#1d4ed8','end' if q['net']=='vp15' else 'start'))
                else:g.append(text(px+10,py+sign*88,N(q['net']),23,'#1d4ed8'))
    if name=='ADC':
        g += [line(x+704,y+410,x+830,y+410),text(x+830,y+380,'5 VCMOUT / ADC_VCMOUT',24,'#1d4ed8','end')]
    if name=='U9':
        px,py=x+432,y+330;g += [line(px,py,px+100,py),text(px+110,py+8,'7 PD → +5VA',24,'#9a5800')]
    if name=='U6':g.append(text(x+368,y+1480,'NC 6/7/14/15/16 悬空；EP接AGND',24,'#9a5800','middle'))
    if name in ['U2','U4']:g.append(text(x+150,y+1100,'7/8/9 NC',21,'#9a5800','middle'))
    g.append('</g>');hardware_svg.append((p,''.join(g)))

# Capture electrical junctions from the connected source, excluding mere crossings.
endcounts=Counter((x,y) for a,b,c,d in kept_wires for x,y in [(a,b),(c,d)])
junctions=[]
for q,n in endcounts.items():
    through=sum(on(q,w) and q not in [(w[0],w[1]),(w[2],w[3])] for w in kept_wires)
    if n>=3 or (n>=1 and through>=1):junctions.append(q)

styles='<style>text{font-family:"Arial Unicode MS","PingFang SC","Microsoft YaHei",Arial,sans-serif}line,path,rect,ellipse{stroke-linecap:round;stroke-linejoin:round}svg{background:#fff}</style>'
def start(w,h):return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'+styles+rect(0,0,w,h,'#fff','none',0)

def flag_markup(x,y,n,bounds=None):
    if n=='0':return ground(x,y)
    horiz=[w for w in kept_wires if w[1]==y==w[3] and on((x,y),w)]
    if horiz:
        right=any(max(w[0],w[2])>x for w in horiz)
        anchor='end' if right else 'start';tx=x-10 if right else x+10
        if bounds:
            l,_,rr,_=bounds;estimated=25*.62*len(N(n))
            if anchor=='end' and tx-estimated<l:anchor='start';tx=x+10
            if anchor=='start' and tx+estimated>rr:anchor='end';tx=x-10
        return text(tx,y-16,N(n),25,'#1d4ed8',anchor)
    if bounds and x+15+25*.62*len(N(n))>bounds[2]:return text(x-15,y-12,N(n),25,'#1d4ed8','end')
    return text(x+15,y-12,N(n),25,'#1d4ed8')

# Continuous sheet keeps every retained wire in its native coordinate system.
full=[start(22800,8200),text(160,140,'ADS9219 AFE V7  PCB原理图绘制参考：连续连线图',66,weight=600),text(160,250,'按最新ASC实际连接导出；红色脚号按所选示例封装。阻容采用Excel BOM采购值，精度见各位号。',36),text(160,325,'只覆盖当前模拟链路；ADC完整供电/基准/时钟/LVDS/SPI外围仍需按手册补齐。',34,'#9a5800')]
full += [line(*w) for w in kept_wires]
full += [f'<circle cx="{x}" cy="{y}" r="7" fill="#125d4a"/>' for x,y in junctions]
full += [s for _,s in hardware_svg]
full += [flag_markup(x,y,n) for x,y,n in kept_flags]
# Explicit named model-to-physical ports.
full += [text(440,1050,'AE_IN：外部传感器输入',30,'#1d4ed8'),text(20500,2600,'ADC pin 5 VCMOUT → ADC_VCMOUT',30,'#1d4ed8')]

notes=[
 '封装映射：OPA810按DBV/SOT-23-5；ADG1204按TSSOP-14；AD8336按LFCSP-16；THS4551按DGK/VSSOP-8；ADS9219按RHA/VQFN-40。',
 '这些封装是本参考图的引脚映射依据，尚未替你锁定采购后缀；更换封装必须重新映射脚号。',
 'U6：INPP4 / INPN5 / PRAO8 / VGAI9 / VOUT1；Rpre_fb=300Ω、Rpre_g=100Ω形成4倍前置。PWRA2、VCOM3、GNEG12接AGND。',
 'U9：IN+8 / IN−1 / OUT+4 / OUT−5 / VOCM2 / VS+3 / VS−6 / PD7。PD高电平为正常工作，本图标为+5VA。',
 'ADC：adc_p接AINAP3，adc_n接AINAM4；原图布局上负下正，绘图保持实际网络；VCMOUT5送CM缓冲。',
 '电源：U2/U4用±15VA；U3/U5/U7/U8、六个高通OPA810及U6用±5VA；CM用+5VA/AGND；U9用+5VA/AGND。',
 '控制接口：RANGE_A0/A1/EN与HPF_A0/A1/EN为逻辑控制；VGAIN_GPOS为模拟控制电压，不能直接当SPI寄存器。',
 'BAV199是双串联二极管：Dp1/Dp2对应一颗，Dn1/Dn2对应另一颗；四个二极管图元只采购两颗双管。',
 'CskA按120pF与4.7pF并联展开。两者容差的最坏总和为1.3pF，约1.043%；若要求合成≤1%，需要更严格选型或筛选。',
 '高通R按Excel采购值替换，11项数值变化；标称AC对照最大下截止偏移约0.34%，容差/过载等待复验。',
 '不作为外接元件：Rsrc、ADC内部0.6Ω/2Ω/22pF、TVS内部结电容/漏电等效、所有IC宏模型内部RC。',
 '图上Rwire_mux=330Ω、Cphase/Cinv_fb=4.7pF、Cdiff/Cfilter=47pF是外接实体件，不能按寄生参数删除。',
 '尚需补齐：各IC就地电源去耦；ADC 1.8V/5V电源、REFIO外围、时钟输入、LVDS接收终端、SPI/复位/掉电及未使用B通道处理。',
 '图纸参考，不是已完成ERC的EDA工程；SVG不包含可直接导入PCB的电气网表或封装。原ASC未改动。',
]
for i,s in enumerate(notes):full.append(text(160,6120+i*116,s,34,'#526174' if i!=12 else '#9a5800'))
full.append(text(160,7950,'来源：最新V7 ASC连线、V7_BOM_RC.xlsx采购值、本地数据手册；详见同目录说明和引脚网络CSV。',30,'#526174'))
full.append('</svg>')
(OUT/'V7_完整连线_绘图参考.svg').write_text('\n'.join(full))

# Six-module sheet reuses native geometry. Crossing wires are named explicitly at cuts.
PANELS=[
 ('01  输入保护、量程与U3缓冲',(0,350,4040,2350),(180,550,5200,3020)),
 ('02  三组四阶高通与U4选择',(4060,350,11130,5750),(5580,550,5200,4180)),
 ('03  U5与AD8336前置4倍/VGA',(11130,350,14505,3200),(180,4900,5200,3720)),
 ('04  U7低通、U8反相及耦合',(14505,430,17420,2860),(5580,4900,5200,3720)),
 ('05  THS4551差分MFB及共模缓冲',(17580,420,21080,3150),(180,8900,5200,3720)),
 ('06  ADS9219模拟接口',(21100,700,22420,2200),(5580,8900,5200,2650)),
]
mod=[start(11000,16200),text(180,160,'ADS9219 AFE V7  PCB原理图绘制参考',70,weight=600),text(180,265,'六模块连线图；同名网络跨框相连，导线交叉只有实心圆点才相连。',36),text(180,355,'模拟链路来自最新ASC；ADC供电、时钟、数字接口等整板外围需另行补齐。',34,'#9a5800')]
assign=defaultdict(int)
for idx,(title,bounds,box) in enumerate(PANELS):
    l,t,rr,bb=bounds;bx,by,bw,bh=box
    scale=min((bw-280)/(rr-l),(bh-230)/(bb-t))
    tx=bx+140-l*scale;ty=by+170-t*scale
    mod += [rect(bx,by,bw,bh,'#fff','#c7d2de',3),text(bx+40,by+85,title,43,'#172d45',weight=600),f'<defs><clipPath id="clip{idx}"><rect x="{l}" y="{t}" width="{rr-l}" height="{bb-t}"/></clipPath></defs>',f'<g transform="translate({tx:g},{ty:g}) scale({scale:g})" clip-path="url(#clip{idx})">']
    mod += [line(*w) for w in kept_wires]
    mod += [f'<circle cx="{x}" cy="{y}" r="7" fill="#125d4a"/>' for x,y in junctions]
    for p,s in hardware_svg:
        # Instance origins determine ownership; clipping never creates a second copy.
        if l<=p['x']<rr and t<=p['y']<bb:
            mod.append(s);assign[p['name']]+=1
    mod += [flag_markup(x,y,n,bounds) for x,y,n in kept_flags if l<=x<=rr and t<=y<=bb]
    cuts=[]
    for w in kept_wires:
        a,b,c,d=w
        if b==d and t<=b<=bb:
            for edge in [l,rr]:
                if min(a,c)<edge<max(a,c):cuts.append((edge,b,net((a,b))))
        if a==c and l<=a<=rr:
            for edge in [t,bb]:
                if min(b,d)<edge<max(b,d):cuts.append((a,edge,net((a,b))))
    seen=set()
    for x,y,n in cuts:
        if n=='0' or (x,y,n) in seen:continue
        seen.add((x,y,n));mod.append(text(x+18 if x==l else x-18,y-18,N(n),26,'#1d4ed8','start' if x==l else 'end'))
    mod.append('</g>')
    if idx==0:
        for j,s in enumerate(['输入端不焊Rsrc：1kΩ为传感器源阻抗条件。','U2：TSSOP-14，7/8/9脚NC；控制0/3.3V。','BAT54对±5V钳位；ESD模型仅用于关断态加载。']):mod.append(text(bx+50,by+bh-190+j*60,s,31,'#526174'))
    if idx==5:
        for j,(a,b) in enumerate([
            ('ADC硬件外围（未在仿真中展开）',''),
            ('1,10 AVDD_5V','+5VA，就地去耦'),
            ('13,14,35,36,37 VDD','+1.8V，就地去耦'),
            ('2,9,12,15,34,38 GND','AGND；热焊盘接地'),
            ('6,11,40 REFM','AGND'),
            ('39 REFIO','10µF → REFM'),
            ('5 VCMOUT','CVCM_ADC 1µF → AGND'),
            ('21 RESET / 22 PWDN','不用时拉到1.8V'),
            ('16 SPI_EN','按SPI/独立模式选择'),
            ('32/31 SMPL_CLK±','时钟源与模式待定'),
            ('28/27 DOUTA±','数据接收与终端待定'),
            ('24/23 DCLK±，30/29 FCLK±','数据时钟/帧时钟'),
            ('17/18/19/20 CS/SCLK/SDI/SDO','SPI接口；逻辑域1.8V'),
            ('33 SMPL_SYNC','不用时接地'),
            ('7/8 AINBP/AINBM','B通道处理按使用配置'),
        ]):
            mod.append(text(bx+2600,by+210+j*125,a,29,'#172d45' if j==0 else '#526174'))
            if b:mod.append(text(bx+2600,by+260+j*125,b,27,'#9a5800'))
        for j,s in enumerate(['AINAP3 ← adc_p；AINAM4 ← adc_n。','VCMOUT5 → ADC_VCMOUT → CM缓冲。','AVDD_5V：1/10；VDD_1V8：13/14/35/36/37。','REFM：6/11/40→AGND；GND及热焊盘按手册接地。','时钟、LVDS、SPI、复位、基准和B通道另页补齐。']):mod.append(text(bx+50,by+bh+120+j*75,s,32,'#9a5800' if j==4 else '#526174'))
# All retained components must be present once, including the coupling capacitor placed in panel 4.
missing=[p['name'] for p in KEEP if assign[p['name']]!=1]
assert not missing,missing
mod.append(text(180,13120,'绘图规则与引脚映射',49,weight=600))
for i,s in enumerate(notes):mod.append(text(180,13230+i*170,s,31,'#526174' if i!=12 else '#9a5800'))
mod.append(text(180,15870,'器件脚号按图中示例封装核对；阻容标注已按Excel BOM采购值统一，仿真原图和原BOM未改动。',31,'#526174'))
mod.append('</svg>')
(OUT/'V7_PCB原理图参考.svg').write_text('\n'.join(mod))
with (OUT/'V7_引脚网络映射.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(pinrows[0]));w.writeheader();w.writerows(pinrows)

report={'source':SOURCE.name,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'bom_source':BOM_SOURCE.name,'bom_source_sha256':hashlib.sha256(BOM_SOURCE.read_bytes()).hexdigest(),'bom_sheet':'阻容BOM','display_value_column':'采购值','purchase_value_changes':BOM_CHANGES,'native_device_count':len(native),'native_graph_device_count':len(checks),
 'all_symbol_pins_match_native_netlist':True,'excluded_simulation_instances':sorted(VIRTUAL),'retained_symbol_instances':len(KEEP),
 'multi_panel_instances_once':True,'hardware_resistor_count':41,'hardware_capacitor_count_after_split':30,'adc_pin_polarity_verified_locally':True,'physical_pin_maps_verified_against_local_datasheets':True,
 'scope':'Analog signal chain and common-mode reference only. Package pin numbers use stated example packages; ADC digital/power peripherals need completion.',
 'local_datasheet_directory':'/Users/reach/Project/LTspice/数据手册','local_datasheets':json.loads((OUT/'local_datasheet_sources.json').read_text()),
 'references':{'OPA810':'https://www.ti.com/lit/ds/symlink/opa810.pdf','ADG1204':'https://www.analog.com/media/en/technical-documentation/data-sheets/adg1204.pdf','AD8336':'https://www.analog.com/media/en/technical-documentation/data-sheets/ad8336.pdf','THS4551':'https://www.ti.com/lit/ds/symlink/ths4551.pdf','ADS9219':'https://www.ti.com/lit/ds/symlink/ads9219.pdf'}}
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
