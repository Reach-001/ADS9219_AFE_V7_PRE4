from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
P=Path(__file__).resolve().parent
fig,ax=plt.subplots(figsize=(16,10)); ax.set_xlim(0,16);ax.set_ylim(0,10);ax.axis('off')
def line(x1,y1,x2,y2,lw=1.5):ax.plot([x1,x2],[y1,y2],color='#182b44',lw=lw)
def txt(x,y,s,size=10,ha='center',color='#172638',weight='normal'):ax.text(x,y,s,fontsize=size,ha=ha,va='center',color=color,fontweight=weight)
def box(x,y,w,h,s,size=10):ax.add_patch(Rectangle((x,y),w,h,facecolor='white',edgecolor='#233a57',lw=1.5));txt(x+w/2,y+h/2,s,size)
def dot(x,y):ax.plot(x,y,'o',color='#182b44',ms=4)
def gnd(x,y):
 line(x,y,x,y-.18);line(x-.18,y-.18,x+.18,y-.18);line(x-.12,y-.24,x+.12,y-.24);line(x-.06,y-.30,x+.06,y-.30)
def cap(x,top,label):
 line(x,top,x,top-.38);line(x-.15,top-.38,x+.15,top-.38);line(x-.15,top-.48,x+.15,top-.48);line(x,top-.48,x,top-.70);gnd(x,top-.70);txt(x+.23,top-.43,label,9,'left')
ax.text(.5,9.7,'LT8364 | 12 V to -6.2 V Cuk converter',fontsize=18,fontweight='bold',color='#142e4e')
ax.text(.5,9.35,'Reference circuit for schematic entry  •  component ratings and startup remain under review',fontsize=10,color='#9c471e')
# power section
Y=8.3
line(.7,Y,2.1,Y);box(2.1,Y-.18,1.0,.36,'L1 1.5uH',9);line(3.1,Y,4.6,Y); dot(1.2,Y);dot(4.6,Y)
line(4.6,Y,5.2,Y);line(5.2,Y-.17,5.2,Y+.17);line(5.32,Y-.17,5.32,Y+.17);line(5.32,Y,7.3,Y);dot(7.3,Y)
line(7.3,Y,8.5,Y);box(8.5,Y-.18,1,.36,'L2 1.5uH',9);line(9.5,Y,14.3,Y);dot(11.0,Y);dot(12.6,Y)
txt(.7,Y+.28,'VIN +12V',11,'left',weight='bold');txt(4.6,Y+.28,'SW',10,weight='bold');txt(5.7,Y+.55,'CFLY 1uF / 50V',9);txt(7.3,Y+.28,'X',10,weight='bold');txt(14.3,Y+.28,'VNEG -6.2V',11,'right',weight='bold')
cap(1.2,Y,'CIN 4.7uF');cap(11.0,Y,'COUT1 22uF');cap(12.6,Y,'COUT2 22uF')
line(7.3,Y,7.3,7.76);box(6.65,7.10,1.3,.64,'D1\nA → K',9);line(7.3,7.76,7.3,7.74);line(7.3,7.10,7.3,6.95);gnd(7.3,6.95);txt(8.1,7.47,'A = X\nK = GND',9,'left')
line(.5,6.47,15.5,6.47,lw=.7)
# IC
box(3.2,2.0,3.7,3.95,'',9);txt(5.05,5.65,'U1  LT8364EDE',13,weight='bold');txt(5.05,5.35,'DFN-12, 4 x 3 mm',10)
left=[('1 NC','NC'),('2 EN/UVLO','VIN'),('3 VIN','VIN'),('4 INTVCC','VCC_INT'),('5 BIAS','GND'),('6 VC','VC')]
right=[('12 SW1','SW'),('11 SW2','SW'),('10 SYNC/MODE','OPEN'),('9 SS','SS'),('8 RT','RT'),('7 FBX','FBX')]
for i,(pin,net) in enumerate(left):
 y=4.96-i*.43;line(2.6,y,3.2,y);txt(3.3,y,pin,9,'left');txt(2.52,y,net,9,'right',weight='bold')
for i,(pin,net) in enumerate(right):
 y=4.96-i*.43;line(6.9,y,7.5,y);txt(6.8,y,pin,9,'right');txt(7.58,y,net,9,'left',weight='bold')
line(5.05,2,5.05,1.68);gnd(5.05,1.68);txt(5.45,1.75,'13 EP = GND',9,'left')
# supporting networks as labelled terminal-node schematic
ax.text(9,6.02,'NET-LABELLED CONTROL NETWORKS',fontsize=11,fontweight='bold',color='#142e4e')
def branch(y,source,desc,dest):
 txt(9,y,source,10,'left',weight='bold');line(9.8,y,10.15,y);box(10.15,y-.17,2.2,.34,desc,9);line(12.35,y,12.65,y);txt(12.75,y,dest,10,'left',weight='bold')
branch(5.52,'VCC_INT','CINT 1uF','GND')
branch(4.99,'SS','CSS 10nF','GND')
branch(4.46,'RT','RRT 20k','GND')
branch(3.93,'VC','RC 36.5k','COMP')
branch(3.40,'COMP','CC 2.2nF','GND')
branch(2.87,'VNEG','RFB1 675k','FBX')
branch(2.34,'FBX','RFB2 100k','GND')
ax.text(.5,.75,'D1: X anode → GND cathode. COUT capacitors are non-polar. Identical net names are electrically connected.',fontsize=10,color='#172638')
ax.text(.5,.36,'Prototype only: load-transient response, startup positive voltage, compensation stability and component ratings must be verified.',fontsize=10,color='#a13820')
fig.savefig(P/'LT8364_参考原理图.svg',bbox_inches='tight');fig.savefig(P/'LT8364_参考原理图.png',dpi=150,bbox_inches='tight')
