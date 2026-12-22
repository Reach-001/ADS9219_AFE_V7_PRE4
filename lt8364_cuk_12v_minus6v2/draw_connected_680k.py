from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Arc,Polygon
P=Path(__file__).resolve().parent
fig,ax=plt.subplots(figsize=(16,8.8));ax.set_xlim(0,16);ax.set_ylim(0,9.1);ax.set_aspect('equal');ax.axis('off'); dark='#172638'
def line(*pts,lw=2):
 for (x1,y1),(x2,y2) in zip(pts,pts[1:]):ax.plot([x1,x2],[y1,y2],color=dark,lw=lw,solid_capstyle='round')
def text(x,y,s,size=11,ha='center',color=dark,weight='normal',va='center'):ax.text(x,y,s,fontsize=size,ha=ha,va=va,color=color,fontweight=weight)
def dot(x,y):ax.plot(x,y,'o',ms=5,color=dark)
def ground(x,y):
 line((x,y),(x,y-.18));line((x-.17,y-.18),(x+.17,y-.18));line((x-.11,y-.25),(x+.11,y-.25));line((x-.05,y-.32),(x+.05,y-.32))
def cap_vertical(x,top,bottom,name):
 mid=(top+bottom)/2;line((x,top),(x,mid+.10));line((x-.20,mid+.10),(x+.20,mid+.10));line((x-.20,mid-.10),(x+.20,mid-.10));line((x,mid-.10),(x,bottom));text(x+.28,mid,name,10,'left')
def resistor_vertical(x,top,bottom,name):
 mid=(top+bottom)/2;line((x,top),(x,mid+.30));ax.add_patch(Rectangle((x-.13,mid-.30),.26,.60,facecolor='white',edgecolor=dark,lw=1.7));line((x,mid-.30),(x,bottom));text(x+.24,mid,name,10,'left')
def inductor(x1,x2,y,label):
 w=(x2-x1)/4
 for i in range(4): ax.add_patch(Arc((x1+(i+.5)*w,y),w,.37,theta1=0,theta2=180,lw=1.8,color=dark))
 text((x1+x2)/2,y+.52,label,10)
text(.6,8.7,'LT8364 · 12 V to −6.24 V · directly wired reference',17,'left',weight='bold')
text(.6,8.3,'DFN-12 / provisional schematic for JLCEDA entry',10,'left',color='#8d4926')
# main power bus
Y=7.2
line((.75,Y),(3.8,Y));line((4.8,Y),(7.65,Y));line((7.65,Y),(8.35,Y));line((8.47,Y),(9.15,Y));line((9.15,Y),(9.65,Y));line((10.65,Y),(14.1,Y))
inductor(3.8,4.8,Y,'L1  1.5 µH');inductor(9.65,10.65,Y,'L2  1.5 µH')
line((8.35,Y-.22),(8.35,Y+.22));line((8.47,Y-.22),(8.47,Y+.22));text(8.41,7.75,'CFLY\n1 µF / 50 V',10)
text(.75,7.55,'VIN  +12 V',11,'left',weight='bold');text(14.1,7.55,'VNEG  −6.24 V',11,'right',weight='bold')
for x in [1.35,2.45,3.45,6.25,6.55,9.15,11.0,12.55,13.6]:dot(x,Y)
# input cap and input connection
cap_vertical(1.35,Y,5.78,'CIN\n4.7 µF');ground(1.35,5.78)
line((2.45,Y),(2.45,5.52),(3.2,5.52));line((3.45,Y),(3.45,6.35));line((6.25,Y),(6.25,6.35));line((6.55,Y),(6.55,6.35))
# output cap nodes
cap_vertical(11.0,Y,6.02,'COUT1\n22 µF');ground(11.0,6.02)
cap_vertical(12.55,Y,6.02,'COUT2\n22 µF');ground(12.55,6.02)
# D1 anode upper node, cathode bar lower
line((9.15,Y),(9.15,6.88));ax.add_patch(Polygon([(8.96,6.88),(9.34,6.88),(9.15,6.53)],closed=True,facecolor=dark,edgecolor=dark));line((8.94,6.53),(9.36,6.53));line((9.15,6.53),(9.15,6.16));ground(9.15,6.16);text(9.42,6.74,'D1 Schottky\nA = X; K = GND',9,'left')
# chip
ax.add_patch(Rectangle((3.2,3.45),4.0,2.9,facecolor='#f8e4df',edgecolor=dark,lw=2));text(5.2,5.70,'LT8364EDE',15,weight='bold');text(5.2,5.36,'DFN-12  •  EP 13',10)
text(3.55,6.15,'3 VIN',10);text(6.40,6.15,'SW 11, 12',10);text(3.31,5.52,'2 EN/UVLO',10,'left');text(3.31,4.86,'10 SYNC/MODE',10,'left');line((2.85,4.86),(3.2,4.86));text(2.78,4.86,'OPEN',9,'right')
text(7.08,5.38,'7 FBX',10,'right');text(7.08,4.90,'5 BIAS',10,'right');text(7.08,4.42,'4 INTVCC',10,'right')
text(3.7,3.68,'8 RT',10);text(4.55,3.68,'9 SS',10);text(5.5,3.68,'13 GND',10);text(6.4,3.68,'6 VC',10)
text(3.30,4.27,'1 NC: OPEN',9,'left')
# bottom ground bus
bus=1.12
line((3.7,bus),(13.6,bus));ground(5.5,bus)
resistor_vertical(3.7,3.45,bus,'');text(3.48,2.28,'RRT\n20 kΩ',10,'right');cap_vertical(4.55,3.45,bus,'CSS\n10 nF');line((5.5,3.45),(5.5,bus));dot(5.5,bus)
# compensation network vertically in series
line((6.4,3.45),(6.4,3.06));resistor_vertical(6.4,3.06,2.22,'RC\n36.5 kΩ');cap_vertical(6.4,2.22,bus,'CC\n2.2 nF')
# bias to ground bus
line((7.2,4.90),(8.0,4.90),(8.0,bus));dot(8.0,bus)
# intvcc to cap
line((7.2,4.42),(7.65,4.42));cap_vertical(7.65,4.42,bus,'');text(8.25,2.77,'CINT\n1 µF',10,'left');dot(7.65,bus)
# feedback top and lower resistor
line((7.2,5.38),(13.6,5.38));dot(13.6,5.38)
resistor_vertical(13.6,Y,5.38,'RFB1\n680 kΩ');resistor_vertical(13.6,5.38,bus,'RFB2\n100 kΩ');dot(13.6,bus)
text(.6,.52,'Prototype only: transient / startup limits and actual component ratings require verification.',10,'left',color='#a63822')
fig.savefig(P/'LT8364_完整连线原理图_680k.svg',bbox_inches='tight');fig.savefig(P/'LT8364_完整连线原理图_680k.png',dpi=170,bbox_inches='tight')
