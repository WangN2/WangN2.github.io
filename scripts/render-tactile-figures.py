#!/usr/bin/env python3
"""Render original Chinese tactile engineering diagrams and an analytic plot."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
OUT=Path(__file__).resolve().parents[1]/'site/assets/tactile'
FONT='/System/Library/Fonts/Hiragino Sans GB.ttc'
BOLD=FONT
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
f=Figure(850,'01 / 触觉选型：先确定任务需要的证据','工程选型示意，不是产品排名；同一任务可以采用多种传感路线')
rows=[('确认接触与载荷','接触状态、法向载荷','电阻薄膜／电容 + 本体反馈',BLUE),('防滑与自适应抓取','法向力、剪切力、动态线索','三轴阵列／光学触觉 + 力限制',GREEN),('边缘定位与精密装配','局部几何、接触姿态、整体载荷','视触觉 + 腕力 + 外部视觉',PURPLE),('全手与大面积覆盖','接触位置、分布载荷、故障状态','分布式皮肤 + 关键区域高密度',BLUE)]
for i,(a,b,c,col) in enumerate(rows):
 y=160+i*145
 f.box(48,y,380,115,a,[],col);f.text(72,y+65,b,24)
 f.arrow([(428,y+57),(490,y+57)])
 f.box(490,y,900,115,c,['共同验收：时延、漂移、磨损、重装与任务成功率'],col)
f.text(48,775,'传感信息 → 接触估计 → 动作调整 → 失败率与维护成本',30,True)
f.save('selection.png')
f=Figure(890,'02 / 从接触形变到原始信号','简化结构剖面：原始信号需要经过标定，才能转化为可靠的接触估计')
for x,title,col in [(48,'光学：观察内部形变',BLUE),(520,'磁式：观察磁场变化',GREEN),(992,'电容：观察电极变化',PURPLE)]:
 f.box(x,155,400,570,title,[],col)
 f.arrow([(x+200,235),(x+200,290)],NAVY)
 f.text(x+215,240,'接触力',24)
 f.d.rounded_rectangle(((x+45)*2,300*2,(x+355)*2,370*2),radius=20,fill='#afc5d4')
 f.text(x+110,310,'柔性接触层',26)
 if x==48:
  f.d.rectangle(((x+135)*2,490*2,(x+265)*2,550*2),fill='#8ba5c0')
  f.text(x+163,503,'相机',25)
  f.line([(x+65,385),(x+200,490),(x+335,385)],'#658ab1',3)
  f.text(x+110,555,'照明与光路',25)
  f.text(x+30,595,'图像 → 几何／标记位移',25)
  f.text(x+30,642,'力估计需材料与加载标定',25)
 elif x==520:
  for xx in [100,200,300]:f.d.ellipse(((x+xx-16)*2,347*2,(x+xx+16)*2,367*2),fill='#507e6a')
  f.d.rectangle(((x+45)*2,485*2,(x+355)*2,535*2),fill='#91b6a5')
  f.text(x+100,494,'磁传感器阵列',25)
  f.text(x+65,405,'磁体／磁性颗粒',25)
  f.text(x+30,595,'磁场 → 位移／力／表征',25)
  f.text(x+30,642,'需处理外磁场与空间耦合',25)
 else:
  f.line([(x+55,405),(x+345,405)],'#81689f',9)
  f.line([(x+55,505),(x+345,505)],'#81689f',9)
  f.text(x+125,435,'介质与间距',25)
  f.text(x+30,595,'电容变化 → 接触载荷',25)
  f.text(x+30,642,'剪切感知需要专门结构',25)
f.box(48,765,1344,90,'机械层决定力学响应；读出与算法决定可用信息。',[], '#eceff3')
f.save('principles.png')
f=Figure(1030,'03 / 触觉操作系统：快反馈与高层策略分工','本文建议架构；实际更新频率依据传感延迟、执行器能力与稳定性验证确定')
f.box(48,155,630,130,'触觉与状态输入',['原始信号、时间戳、温度、饱和状态'],BLUE)
f.box(760,155,630,130,'视觉与本体输入',['相机、关节、腕力、任务目标'],BLUE)
f.arrow([(365,285),(365,330),(720,330),(720,375)])
f.arrow([(1075,285),(1075,330),(720,330)])
f.box(280,375,880,140,'同步、标定与接触状态估计',['接触位置、法向／剪切、滑移、不确定性'],GREEN)
f.arrow([(490,515),(490,560),(365,560),(365,610)])
f.arrow([(950,515),(950,560),(1075,560),(1075,610)])
f.box(48,610,630,150,'快速反馈',['夹持力与增力速率限制','超力、接触丢失、滑移后的响应'],BLUE)
f.box(760,610,630,150,'任务策略／多模态模型',['抓取、搜索、重抓、接触迁移','输出动作目标与阶段切换'],PURPLE)
f.arrow([(760,685),(678,685)],'#8a78a0')
f.arrow([(365,760),(365,815)])
f.box(48,815,630,130,'执行器与环境',['实际位置、速度、载荷反馈'],BLUE)
f.box(760,815,630,130,'同步日志与回放',['原始信号 + 标定版本 + 结果标签'],GREEN)
f.arrow([(678,880),(760,880)])
f.text(48,975,'执行结果进入下一轮估计；模型不能覆盖硬件与物体的载荷上限。',28)
f.save('architecture.png')
f=Figure(770,'05 / 从台架到任务：四层验收闭环','每个阶段保留原始数据、标定版本、配置与失败案例')
boxes=[(48,160,'① 器件台架',['多位置、多方向加载／卸载','零点、迟滞、蠕变与噪声'],BLUE),(780,160,'② 装机测试',['电机、布线、温度与姿态变化','检查磁干扰和机械预压'],GREEN),(780,440,'③ 任务闭环',['未见物体、扰动与异常恢复','成功、掉落、损伤、周期时间'],PURPLE),(48,440,'④ 维护复测',['更换皮肤、清洁、老化与重装','重新验证标定与策略适用性'],GREEN)]
for x,y,t,ls,c in boxes:f.box(x,y,610,180,t,ls,c)
f.arrow([(658,250),(780,250)]);f.arrow([(1085,340),(1085,440)])
f.arrow([(780,530),(658,530)]);f.arrow([(353,440),(353,340)])
f.text(48,690,'拒绝只测“能否触发”：性能应覆盖部署、长期使用和维护后的状态。',28)
f.save('validation.png')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
font_manager.fontManager.addfont(FONT)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=FONT).get_name(),'font.size':19,'axes.unicode_minus':False,'text.color':NAVY,'axes.labelcolor':NAVY,'xtick.color':MUTED,'ytick.color':MUTED})
fig,ax=plt.subplots(figsize=(14.4,8.2),dpi=100,facecolor='#f5f8fc');ax.set_facecolor('#f5f8fc')
fig.subplots_adjust(left=.10,right=.96,bottom=.18,top=.77)
mu=np.linspace(.1,.8,200);force=1.5*.2*9.81/(2*mu)
ax.plot(mu,force,color='#397baa',lw=3,label='每侧所需法向力')
ax.axhline(5,ls='--',color='#af6d60',lw=2,label='假设上限 5 N（非实测）')
ax.fill_between(mu,force,5,where=force<=5,color='#dfefe7',label='此简化模型下的可行区间')
ax.scatter([.2,.6],[7.3575,2.4525],color='#397baa',zorder=4)
ax.annotate('摩擦系数 0.2：约 7.36 N',(.2,7.3575),(.32,10),arrowprops={'arrowstyle':'->','color':MUTED},fontsize=18)
ax.annotate('摩擦系数 0.6：约 2.45 N',(.6,2.4525),(.44,6.7),arrowprops={'arrowstyle':'->','color':MUTED},fontsize=18)
ax.set(xlim=(.1,.8),ylim=(0,16),xlabel='摩擦系数 μ',ylabel='每侧法向力（N）');ax.grid(color='#dce4ed');ax.set_axisbelow(True)
for sp in ax.spines.values():sp.set_visible(False)
ax.legend(loc='upper right',fontsize=14,frameon=False)
fig.text(.04,.93,'04 / 防滑夹持：先看摩擦余量，再看力上限',fontsize=25)
fig.text(.04,.87,'解析示例：质量 0.2 kg，裕量系数 1.5；静态、对称两指、忽略接触力矩',fontsize=18,color=MUTED)
fig.text(.04,.045,'若所需夹持力超过物体允许值，应改变抓取或增加支撑，不能无限增力。',fontsize=18)
fig.savefig(OUT/'friction.png',dpi=100);plt.close(fig)
print('Rendered five original tactile figures')
