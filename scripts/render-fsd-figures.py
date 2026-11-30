#!/usr/bin/env python3
"""Render original FSD research diagrams; no measured Tesla data is used."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
OUT=Path(__file__).resolve().parents[1]/'site/assets/fsd-v15'
FONT='/System/Library/Fonts/Supplemental/Arial.ttf'
BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
NAVY='#19334d'; MUTED='#536b82'; BLUE='#dcebf7'; PURPLE='#e9e3f6'; GREEN='#dfefe7'; LINE='#8da4bb'
class Figure:
 def __init__(self,h,title,sub):
  self.h=h; self.im=Image.new('RGB',(2880,h*2),'#f5f8fc'); self.d=ImageDraw.Draw(self.im); self.labels=[]
  self.text(48,32,title,36,True);self.text(48,86,sub,25,color=MUTED)
 def text(self,x,y,s,size=28,bold=False,color=NAVY):self.labels.append((x,y,s,size,bold,color))
 def line(self,pts,color=LINE,width=3):self.d.line([(int(x*2),int(y*2)) for x,y in pts],fill=color,width=width*2)
 def arrow(self,pts,color=LINE):
  self.line(pts,color,4);x,y=pts[-1];a,b=pts[-2];ang=math.atan2(y-b,x-a)
  self.d.polygon([(x*2,y*2),((x-15*math.cos(ang-.5))*2,(y-15*math.sin(ang-.5))*2),((x-15*math.cos(ang+.5))*2,(y-15*math.sin(ang+.5))*2)],fill=color)
 def box(self,x,y,w,h,title,lines=(),fill=BLUE):
  self.d.rounded_rectangle((x*2,y*2,(x+w)*2,(y+h)*2),radius=24,fill=fill)
  self.text(x+24,y+20,title,30,True)
  for i,s in enumerate(lines):self.text(x+24,y+66+i*34,s,26)
 def save(self,name):
  im=self.im.resize((1440,self.h),Image.Resampling.LANCZOS);d=ImageDraw.Draw(im)
  for x,y,s,size,bold,c in self.labels:d.text((x,y),s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=c)
  im.save(OUT/name,optimize=True)
f=Figure(820,'01 / TWO OUTPUTS, DIFFERENT CONTRACTS','Proposed research architecture — not a disclosed Tesla network')
f.box(48,155,360,144,'Synchronized sensors',['Images + calibration','Ego poses + timestamps'])
f.arrow([(408,225),(490,225)])
f.box(490,155,460,144,'Temporal visual representation',['Shared trunk + task adapters','Geometry / motion / appearance'])
f.arrow([(720,299),(720,345),(350,345),(350,385)])
f.arrow([(720,345),(1090,345),(1090,385)])
f.box(48,385,610,146,'Planning branch',['State + navigation goal','Candidates → constraints → trajectory'])
f.box(780,385,612,146,'Generation branch',['Virtual pose + history + observations','Conditional model → rendered video'],PURPLE)
f.arrow([(350,531),(350,590)]);f.arrow([(1090,531),(1090,590)])
f.box(48,590,610,118,'Tracking control',['Execution feedback → next observation'])
f.box(780,590,612,118,'Human interface',['RGB + depth + evidence + frame ID'],PURPLE)
f.arrow([(658,460),(710,460),(710,650),(780,650)])
f.text(48,754,'Trajectory overlay is explicit. Generated pixels are not a control input here.',27)
f.save('architecture.png')
f=Figure(720,'02 / NOVEL VIEW, INCOMPLETE EVIDENCE','Schematic side view — illustrative camera positions')
f.line([(55,555),(880,555)],NAVY,4)
f.d.rectangle((400*2,345*2,540*2,555*2),fill='#c2ccd9')
f.text(390,570,'Occluder',26,True)
f.box(50,210,270,105,'Physical camera',[],BLUE)
f.box(530,155,320,105,'Virtual camera',[],PURPLE)
f.arrow([(200,315),(400,345)],'#3a7daa');f.arrow([(690,260),(700,550)],'#8561b0')
f.line([(200,315),(400,555)],'#3a7daa',3)
f.d.rectangle((545*2,540*2,865*2,555*2),fill='#d8c4ef')
f.text(560,580,'No current observation',24,color='#76529d')
f.box(950,165,440,120,'Current evidence',['Visible in synchronized inputs'],BLUE)
f.box(950,320,440,120,'Historical evidence',['Warped using ego / object motion'],GREEN)
f.box(950,475,440,120,'Prior-based completion',['Plausible, not a measurement'],PURPLE)
f.text(48,656,'Visibility, recency and confidence must remain separate from rendered appearance.',27)
f.save('geometry.png')
f=Figure(760,'03 / LEARNING A FINITE DISPLACEMENT','MeanFlow mechanism + proposed conditional video interface')
pts=[]
for i in range(101):
 t=i/100;pts.append((110+720*t,320-120*math.sin(t*math.pi)+20*t))
f.line(pts,'#397baa',5);f.arrow([(110,320),(830,340)],'#8966ac')
f.text(85,350,'Noise / t = 1',27,True);f.text(700,365,'Data / r = 0',27,True)
f.text(320,155,'Continuous flow path',27,color='#397baa');f.text(315,350,'Interval displacement',27,color='#8966ac')
f.box(960,160,430,220,'Condition c',['Visual features','Virtual camera pose','History + optional geometry'],PURPLE)
f.box(48,460,610,150,'Training',['Data + noise + sampled (r, t)','Average-velocity identity + JVP'])
f.box(780,460,612,150,'Inference',['Noise + condition c','One model evaluation → sample'],PURPLE)
f.text(48,664,'One function evaluation does not include encoding, decoding, queues or display.',27)
f.text(48,702,'Video history, geometry constraints and runtime scheduling require additional design.',25,color=MUTED)
f.save('meanflow.png')
# Scientific plot: Matplotlib at the final 1440 px width.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.size':20,'text.color':NAVY,'axes.labelcolor':NAVY,'xtick.color':MUTED,'ytick.color':MUTED})
fig,ax=plt.subplots(figsize=(14.4,8.2),dpi=100,facecolor='#f5f8fc')
fig.subplots_adjust(left=.10,right=.96,bottom=.18,top=.77)
ax.set_facecolor('#f5f8fc')
t=np.linspace(0,500,101)
for speed,c in [(20,'#4f947e'),(50,'#397baa'),(100,'#8966ac')]:
 ax.plot(t,speed/3.6*t/1000,label=f'{speed} km/h',color=c,lw=3)
ax.scatter([300],[50/3.6*.3],color='#397baa',s=65,zorder=5)
ax.annotate('50 km/h × 300 ms = 4.17 m',xy=(300,50/3.6*.3),xytext=(155,10),fontsize=19,arrowprops={'arrowstyle':'->','color':MUTED},bbox={'boxstyle':'round,pad=.5','fc':BLUE,'ec':'none'})
ax.set(xlim=(0,500),ylim=(0,15),xlabel='Observation age (ms)',ylabel='Uncompensated displacement (m)')
ax.set_yticks([0,3,6,9,12,15]);ax.grid(color='#dce4ed');ax.set_axisbelow(True)
for spine in ax.spines.values():spine.set_visible(False)
ax.legend(loc='upper left',frameon=False,fontsize=17)
fig.text(.04,.93,'04 / INFORMATION AGE HAS A SPATIAL COST',fontsize=25,weight='bold')
fig.text(.04,.87,'Analytic example: d = v × Δt. Not FSD measurements.',fontsize=19,color=MUTED)
fig.text(.04,.045,'Motion compensation does not reveal new events or remove prediction errors.',fontsize=18)
fig.savefig(OUT/'latency.png',dpi=100);plt.close(fig)
print('Rendered 4 original figures at 1440 px')
