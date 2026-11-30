#!/usr/bin/env python3
"""Render original FSD research diagrams; no measured Tesla data is used."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math
OUT=Path(__file__).resolve().parents[1]/'site/assets/fsd-v15'
FONT='/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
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
f=Figure(820,'01 / 复现架构：生成与行动分离','本文的研究设计：模块接口可验证，不代表 Tesla 内部网络')
f.box(48,155,360,144,'同步传感器输入',['多摄像头图像与标定','自车位姿与时间戳'])
f.arrow([(408,225),(490,225)])
f.box(490,155,460,144,'时序视觉表征',['共享主干与任务适配器','几何、运动与外观特征'])
f.arrow([(720,299),(720,345),(350,345),(350,385)])
f.arrow([(720,345),(1090,345),(1090,385)])
f.box(48,385,610,146,'驾驶规划分支',['自车状态与导航目标','候选轨迹 → 约束检查 → 轨迹选择'])
f.box(780,385,612,146,'画面生成分支',['虚拟视点、历史与当前观测','条件生成模型 → 连续画面'],PURPLE)
f.arrow([(350,531),(350,590)]);f.arrow([(1090,531),(1090,590)])
f.box(48,590,610,118,'跟踪控制',['实际执行反馈 → 下一轮观测'])
f.box(780,590,612,118,'座舱交互界面',['颜色、深度、证据与帧编号'],PURPLE)
f.arrow([(658,460),(710,460),(710,650),(780,650)])
f.text(48,754,'显式叠加规划轨迹；本复现方案不将生成像素直接作为车辆控制输入。',27)
f.save('architecture.png')
f=Figure(720,'02 / 新视点合成：观测与补全的边界','侧视几何示意：相机位置仅用于解释遮挡关系')
f.line([(55,555),(880,555)],NAVY,4)
f.d.rectangle((400*2,345*2,540*2,555*2),fill='#c2ccd9')
f.text(390,570,'遮挡物',26,True)
f.box(50,210,270,105,'真实摄像头',[],BLUE)
f.box(530,155,320,105,'虚拟摄像头',[],PURPLE)
f.arrow([(200,315),(400,345)],'#3a7daa');f.arrow([(690,260),(700,550)],'#8561b0')
f.line([(200,315),(400,555)],'#3a7daa',3)
f.d.rectangle((545*2,540*2,865*2,555*2),fill='#d8c4ef')
f.text(560,580,'当前观测不可见区域',24,color='#76529d')
f.box(950,165,440,120,'当前观测',['同步图像中直接可见'],BLUE)
f.box(950,320,440,120,'历史观测',['通过自车与物体运动补偿'],GREEN)
f.box(950,475,440,120,'先验补全',['生成结果，不等于实际测量'],PURPLE)
f.text(48,656,'系统应独立记录可见性、观测时间与置信度，不能只保留最终画面。',27)
f.save('geometry.png')
f=Figure(760,'03 / MeanFlow：学习有限区间的位移','平均速度机制与本文提出的条件视频接口')
pts=[]
for i in range(101):
 t=i/100;pts.append((110+720*t,320-120*math.sin(t*math.pi)+20*t))
f.line(pts,'#397baa',5);f.arrow([(110,320),(830,340)],'#8966ac')
f.text(85,350,'噪声 / t = 1',27,True);f.text(700,365,'数据 / r = 0',27,True)
f.text(320,155,'连续生成路径',27,color='#397baa');f.text(315,350,'区间位移',27,color='#8966ac')
f.box(960,160,430,220,'条件 c',['视觉特征','虚拟摄像头位姿','历史与可选几何约束'],PURPLE)
f.box(48,460,610,150,'训练阶段',['数据、噪声与采样区间 (r, t)','平均速度恒等式与方向导数'])
f.box(780,460,612,150,'推理阶段',['噪声与条件 c','一次模型求值 → 生成样本'],PURPLE)
f.text(48,664,'一次网络求值不包含视觉编码、解码、排队和屏幕显示的开销。',27)
f.text(48,702,'视频历史、几何一致性与运行调度仍需单独设计。',25,color=MUTED)
f.save('meanflow.png')
# Scientific plot: Matplotlib at the final 1440 px width.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
font_manager.fontManager.addfont(FONT)
plt.rcParams['font.family']=font_manager.FontProperties(fname=FONT).get_name()
plt.rcParams['axes.unicode_minus']=False
plt.rcParams.update({'font.size':20,'text.color':NAVY,'axes.labelcolor':NAVY,'xtick.color':MUTED,'ytick.color':MUTED})
fig,ax=plt.subplots(figsize=(14.4,8.2),dpi=100,facecolor='#f5f8fc')
fig.subplots_adjust(left=.10,right=.96,bottom=.18,top=.77)
ax.set_facecolor('#f5f8fc')
t=np.linspace(0,500,101)
for speed,c in [(20,'#4f947e'),(50,'#397baa'),(100,'#8966ac')]:
 ax.plot(t,speed/3.6*t/1000,label=f'{speed} 千米/时',color=c,lw=3)
ax.scatter([300],[50/3.6*.3],color='#397baa',s=65,zorder=5)
ax.annotate('50 千米/时 × 300 毫秒 = 4.17 米',xy=(300,50/3.6*.3),xytext=(155,10),fontsize=19,arrowprops={'arrowstyle':'->','color':MUTED},bbox={'boxstyle':'round,pad=.5','fc':BLUE,'ec':'none'})
ax.set(xlim=(0,500),ylim=(0,15),xlabel='观测年龄（毫秒）',ylabel='未补偿位移（米）')
ax.set_yticks([0,3,6,9,12,15]);ax.grid(color='#dce4ed');ax.set_axisbelow(True)
for spine in ax.spines.values():spine.set_visible(False)
ax.legend(loc='upper left',frameon=False,fontsize=17)
fig.text(.04,.93,'04 / 观测延迟对应多大的空间位移？',fontsize=25,weight='bold')
fig.text(.04,.87,'解析示例：d = v × Δt。并非 FSD 实测数据。',fontsize=19,color=MUTED)
fig.text(.04,.045,'运动补偿不能消除新事件带来的信息缺失，也不能消除预测误差。',fontsize=18)
fig.savefig(OUT/'latency.png',dpi=100);plt.close(fig)
print('Rendered original Chinese figures at 1440 px')

# Public evidence map: deliberately excludes undisclosed implementation details.
f=Figure(1000,'FSD v15：公开线索下的技术架构','实线为公开描述的关系；下方列出未公开接口，不以复现方案替代官方实现')
f.box(48,160,390,145,'车辆外部摄像头',['近期视觉观测','多视角、连续时间输入'],BLUE)
f.arrow([(438,230),(510,230)])
f.box(510,160,880,145,'Tesla Universal Vision Encoder',['视觉编码器：将近期观测转换为特征序列','线索来源：Musk 技术帖可直接核对的开头'],BLUE)
f.arrow([(950,305),(950,365)])
f.box(510,365,880,150,'较小的条件 MeanFlow 模型',['使用近期视觉编码器特征作为条件','生成车外虚拟视点画面'],PURPLE)
f.arrow([(950,515),(950,575)])
f.box(510,575,880,145,'Reality View 座舱显示',['连续生成式驾驶可视化','可切换可视化、地图或分屏'],PURPLE)
f.box(48,365,390,355,'驾驶网络',['官方确认端到端网络更新','导航、检测与行为改进','','与显示模型的完整接口','及资源隔离方式未公开'],GREEN)
f.box(48,780,1342,145,'尚未公开：不能从演示反推出的实现细节',['层数、张量维度、训练损失、三维中间表示、历史缓存与控制接口','图中不声称 Tesla 采用 3DGS，也不声称驾驶策略读取生成像素。'],'#eceff3')
f.text(48,950,'来源：Tesla 官方 v15 发布；Musk 关于条件 MeanFlow 与视觉编码器的技术说明。',25)
f.save('tesla-architecture.png')
