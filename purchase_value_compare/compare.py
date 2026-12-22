"""Compare V7 design values with the authoritative Excel BOM purchase values."""
from pathlib import Path
import csv,hashlib,json,re,sys,zipfile,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from raw_io import parse

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
STEMS=['12_BOM_DESIGN_AC','13_BOM_PURCHASE_AC']
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def bom():
    with zipfile.ZipFile(ROOT/'V7_BOM_RC.xlsx') as z:
        ss=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            ss=[''.join(t.text or '' for t in si.findall('.//s:t',NS)) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',NS)]
        rows=[]
        for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//s:row',NS):
            d={}
            for c in row.findall('s:c',NS):
                v=c.find('s:v',NS);s=''.join(t.text or '' for t in c.findall('.//s:t',NS))
                if v is not None:s=ss[int(v.text)] if c.attrib.get('t')=='s' else v.text
                d[re.sub(r'\d','',c.attrib['r'])]=s
            rows.append(d)
    header=next(r for r in rows if {'位号','设计值','采购值','容差'}.issubset(set(r.values())))
    col={v:k for k,v in header.items()}
    return {r[col['位号']]:{name:r.get(c,'') for name,c in col.items()} for r in rows if r.get(col['类别']) in ['R','C']}

def number(s):
    s=s.strip().replace(' ','').replace('Ω','').replace('F','').replace('µ','u')
    m=re.fullmatch(r'([\d.]+)([pnumkM]?)',s);assert m,s
    return float(m[1])*{'':1,'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'k':1e3,'M':1e6}[m[2]]

def write_csv(name,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def build():
    b=bom();changes=[];core=(ROOT/'core.inc').read_text();purchase=core
    for ref,row in b.items():
        if row['设计值']==row['采购值']:continue
        old,new=number(row['设计值']),number(row['采购值'])
        assert ref.startswith('R_HP'),ref
        pattern=rf'(?m)^({re.escape(ref)}\s+\S+\s+\S+\s+)\{{[\d.]+\*(S_R\d)\}}$'
        purchase,n=re.subn(pattern,lambda m:m[1]+'{'+f'{new:.12g}'+'*'+m[2]+'}',purchase)
        assert n==1,(ref,n)
        changes.append(dict(ref=ref,design_ohm=old,purchase_ohm=new,nominal_change_pct=(new/old-1)*100,tolerance=row['容差']))
    # Split the capacitor exactly as drawn in the BOM; the nominal parallel value is unchanged.
    a,c=number(b['CskA1']['采购值']),number(b['CskA2']['采购值'])
    purchase,n=re.subn(r'(?m)^CskA (\S+) (\S+) 124\.7p$',lambda m:f'CskA1 {m[1]} {m[2]} {a:.12g}\nCskA2 {m[1]} {m[2]} {c:.12g}',purchase)
    assert n==1 and np.isclose(a+c,124.7e-12,rtol=1e-12,atol=0)
    template=(ROOT/'02_ALL_RANGES_AC.cir').read_text()
    for stem,body in zip(STEMS,[core,purchase]):
        deck=template.replace('.include core.inc',body).replace('.ac dec 160 100 120Meg','.ac dec 600 10 30Meg')
        deck=re.sub(r'(?m)^\.save .*$', '.save V(src) V(hpf_feed) V(hpf) V(adc_p) V(adc_n)',deck)
        (ROOT/(stem+'.cir')).write_text(deck)
    stages=[]
    for h in ['10','30','50']:
        for stage,i in [(1,1),(2,3)]:
            r1,r2=[number(b[f'R_HP{h}_{k}']['设计值']) for k in [i,i+1]]
            n1,n2=[number(b[f'R_HP{h}_{k}']['采购值']) for k in [i,i+1]]
            fc=lambda x,y:1/(2*np.pi*4.7e-9*np.sqrt(x*y))
            q=lambda x,y:.5*np.sqrt(y/x)
            stages.append(dict(hpf_khz=int(h),stage=stage,design_f0_hz=fc(r1,r2),purchase_f0_hz=fc(n1,n2),f0_shift_pct=(fc(n1,n2)/fc(r1,r2)-1)*100,
                               design_q=q(r1,r2),purchase_q=q(n1,n2),q_shift_pct=(q(n1,n2)/q(r1,r2)-1)*100))
    write_csv('resistor_changes.csv',changes);write_csv('stage_parameters.csv',stages)
    metadata=dict(bom_source='V7_BOM_RC.xlsx',bom_sha256=sha(ROOT/'V7_BOM_RC.xlsx'),changes=changes,stages=stages,
        unchanged_sources={n:sha(ROOT/n) for n in ['core.inc','gain_control.inc','ADS9219_AFE_V7_前置4倍_完整连线版.asc']},
        included_in_decks={'design_core_sha256':hashlib.sha256(core.encode()).hexdigest(),'purchase_core_sha256':hashlib.sha256(purchase.encode()).hexdigest()},
        statement='Purchase-value nominal comparison. Same original GPOS controls; no recalibration. No random tolerances, ESR/leakage/dielectric absorption, new PCB parasitics, noise or overload requalification.')
    (OUT/'inputs.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
    print('Built two independent 52-case AC decks; 11 resistor changes and an ideal parallel-capacitor split.',flush=True)

if __name__=='__main__':
    if sys.argv[1]=='build':build()
    elif sys.argv[1]=='analyze':
        from analysis_impl import analyze
        analyze()
