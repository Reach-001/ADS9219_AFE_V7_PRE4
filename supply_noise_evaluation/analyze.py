from pathlib import Path
import sys,csv,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from raw_io import parse
names,steps,_=parse(ROOT/'28_SUPPLY_INJECTION_AC.raw')
out=Path(__file__).resolve().parent
with (out/'sensitivity.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['hpf','rail','frequency_hz','differential_output_per_rail_volt'])
 for i,a in enumerate(steps):
  diff=a[:,names.index('v(adc_p)')]-a[:,names.index('v(adc_n)')]; freq=a[:,0].real
  for target in [300e3,1e6,1.2e6,2e6]:
   k=np.argmin(abs(freq-target)); w.writerow([['OFF','10k','30k','50k'][i//2],['+5V','-5V'][i%2],freq[k],abs(diff[k])])
print('Saved',out/'sensitivity.csv')
