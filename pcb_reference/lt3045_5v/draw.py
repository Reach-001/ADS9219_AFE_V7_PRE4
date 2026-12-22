from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
P=Path(__file__).resolve().parent
fig,ax=plt.subplots(figsize=(16,8.5));ax.set_xlim(0,16);ax.set_ylim(0,9.0);ax.set_aspect('equal');ax.axis('off');ink='#192b42'
def line(*pts,lw=2):
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]):ax.plot([x1,x2],[y1,y2],lw=lw,color=ink,solid_capstyle='round')
def text(x,y,s,size=10,ha='center',color=ink,weight='normal'):ax.text(x,y,s,fontsize=size,ha=ha,va='center',color=color,fontweight=weight)
def dot(x,y):ax.plot(x,y,'o',color=ink,ms=5)
def ground(x,y):
 line((x,y),(x,y-.15));line((x-.16,y-.15),(x+.16,y-.15));line((x-.10,y-.22),(x+.10,y-.22));line((x-.05,y-.29),(x+.05,y-.29))
def cap(x,top,bottom,label,side='right'):
 mid=(top+bottom)/2;line((x,top),(x,mid+.1));line((x-.2,mid+.1),(x+.2,mid+.1));line((x-.2,mid-.1),(x+.2,mid-.1));line((x,mid-.1),(x,bottom))
 if label:text(x+(.28 if side=='right' else -.28),mid,label,10,'left' if side=='right' else 'right')
def res(x,top,bottom,label,side='right'):
 mid=(top+bottom)/2;line((x,top),(x,mid+.31));ax.add_patch(Rectangle((x-.13,mid-.31),.26,.62,facecolor='white',edgecolor=ink,lw=1.6));line((x,mid-.31),(x,bottom));text(x+(.24 if side=='right' else -.24),mid,label,10,'left' if side=='right' else 'right')
text(.5,8.55,'LT3045EDD · +7 V to +5 V · direct-wired reference',17,'left',weight='bold')
text(.5,8.18,'Adapted from ADI DC2491A  •  DFN-10  •  PG feedback enables fast start',10,'left',color='#9a4b1d')
# chip
ax.add_patch(Rectangle((4,3.65),4.2,2.9,edgecolor=ink,facecolor='#f9e5e0',lw=2));text(6.1,5.93,'LT3045EDD',15,weight='bold');text(6.1,5.58,'DFN-10  •  EP 11',10)
# input top
Y=7.20;line((.8,Y),(5.25,Y));text(.8,7.58,'VIN  +7 V',11,'left',weight='bold');dot(1.5,Y);dot(2.8,Y);dot(4.65,Y);dot(5.20,Y)
line((4.65,Y),(4.65,6.55));line((5.20,Y),(5.20,6.55));text(4.65,6.38,'1 IN',9);text(5.20,6.16,'2 IN',9)
cap(1.5,Y,5.85,'CIN\n10 µF');ground(1.5,5.85)
# enable
line((2.8,Y),(2.8,5.03),(4,5.03));text(4.12,5.03,'3 EN/UV',10,'left')
line((3.65,4.48),(4,4.48));text(3.57,4.48,'OPEN',9,'right');text(4.12,4.48,'4 PG',10,'left')
# output pins two wires, joined outside
line((8.2,6.09),(9.65,6.09),(9.65,Y),(14.8,Y));line((8.2,5.61),(9.35,5.61),(9.35,6.09));dot(9.35,6.09);dot(10.65,Y);dot(12.1,Y);dot(13.65,Y)
text(8.08,6.09,'10 OUT',10,'right');text(8.08,5.61,'9 OUTS',10,'right');text(14.8,7.58,'VOUT  +4.99 V',11,'right',weight='bold')
cap(10.65,Y,6.20,'COUT1\n22 µF');ground(10.65,6.20);cap(12.1,Y,6.20,'COUT2\n22 µF');ground(12.1,6.20)
# feedback network
line((8.2,5.03),(13.65,5.03));text(8.08,5.03,'6 PGFB',10,'right');dot(13.65,5.03)
res(13.65,Y,5.03,'RPG2\n274 kΩ');res(13.65,5.03,1.30,'RPG1\n20 kΩ')
# bottom to common ground; ILIM, SET branch GND + EP
base=1.30;line((4.7,base),(13.65,base));ground(7.4,base)
text(4.70,3.87,'5 ILIM',10);line((4.7,3.65),(4.7,base));dot(4.7,base)
text(5.60,3.87,'7 SET',10);line((5.6,3.65),(5.6,3.02));dot(5.6,3.02);line((5.6,3.02),(5.0,3.02));res(5,3.02,base,'RSET\n49.9 kΩ','left');cap(5.6,3.02,base,'CSET\n4.7 µF');dot(5,base);dot(5.6,base)
text(7.00,3.87,'8 GND',10);line((7,3.65),(7,base));dot(7,base)
text(7.70,3.87,'11 EP',10);line((7.7,3.65),(7.7,base));dot(7.7,base);dot(13.65,base)
text(.5,.60,'PG is left open. ILIM tied to GND disables programmable current limit; internal protection remains.',10,'left')
text(.5,.28,'COUT effective capacitance ≥10 µF at bias; verify ESR / ESL, load transients and thermal layout.',10,'left',color='#a23b22')
fig.savefig(P/'LT3045EDD_5V_完整连线.svg',bbox_inches='tight');fig.savefig(P/'LT3045EDD_5V_完整连线.png',dpi=160,bbox_inches='tight')
