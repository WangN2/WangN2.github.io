#!/usr/bin/env python3
"""Chinese code-native diagrams; original examples and attributed educational adaptation."""
from pathlib import Path
from html import escape
import math
OUT=Path(__file__).resolve().parents[1]/'site/assets/vla-forward'
B='#2563a6'; A='#b45309'; P='#7043a1'; I='#18324a'; G='#317451'; M='#526879'
F={B:'#edf5fd',A:'#fff4e8',P:'#f4effa',G:'#eaf5ee',M:'#f0f3f6'}
def text(x,y,s,size=28,c=I,anchor='middle'):
 return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Hiragino Sans GB,Microsoft YaHei,sans-serif" font-size="{size}" fill="{c}">{escape(s)}</text>'
def box(x,y,w,h,title,lines=(),c=B):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{F[c]}" stroke="{c}" stroke-width="2"/>'+text(x+w/2,y+42,title,32,c)+''.join(text(x+w/2,y+83+38*i,s,26) for i,s in enumerate(lines))
def line(x,y,x2,y2,c=I,width=2,head=True):
 return f'<path d="M{x} {y} L{x2} {y2}" fill="none" stroke="{c}" stroke-width="{width}"'+(' marker-end="url(#arrow)"' if head else '')+'/>'
def svg(name,h,title,d):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{h}" viewBox="0 0 1440 {h}" role="img" aria-labelledby="title"><title id="title">{escape(title)}</title><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M1 1 L9 5 L1 9" fill="none" stroke="{I}" stroke-width="1.5"/></marker></defs><rect width="1440" height="{h}" fill="#fff"/>'+''.join(d)+'</svg>'
 (OUT/name).write_text(s)
# Existing diagrams are translated in place; Q/K/V and shape symbols remain mathematical labels.
translations={
'ONE DECODER LAYER · TWO STREAMS':'一层解码器：两条支路，一次联合注意力',
'PREFIX STREAM':'前缀支路','ACTION EXPERT':'动作专家',
'Image / language / query tokens':'图像／语言／辅助查询词元',
'Hidden width: 2560':'每个词元的隐藏宽度：2560',
'State + noisy action tokens':'状态词元＋带噪动作词元',
'Hidden width: 768':'每个词元的隐藏宽度：768',
'OWN Q / K / V PROJECTIONS':'各自的 Q／K／V 投影',
'Norm → Q, K, V':'归一化 → 生成 Q、K、V',
'Prefix only: Q/K head norm':'前缀额外对 Q、K 做头归一化',
'Time-conditioned normalization':'专家归一化受时间条件影响',
'CONCATENATE ALONG TOKEN AXIS':'沿词元轴拼接，保留各自身份',
'Apply shared mRoPE to Q and K only':'只对 Q、K 应用共同的多轴旋转位置编码',
'MASKED JOINT ATTENTION':'按掩码限制的联合注意力',
'Query → match Keys → weighted sum of Values':'查询 Q → 匹配键 K → 加权汇总值 V',
'Output: one 4096-wide vector per query token':'每个查询词元得到一个 4096 维向量',
'SPLIT BACK TO OWN STREAM':'按原词元边界拆回各自支路',
'Own output projection: 4096 → 2560':'前缀输出投影：4096 → 2560',
'Own output projection: 4096 → 768':'专家输出投影：4096 → 768',
'+ input residual':'＋该层原输入：第一次残差',
'Norm → Dense FFN → + residual':'归一化 → 前馈网络 → ＋第二次残差',
'Norm → MoE FFN → + residual':'条件归一化 → 专家前馈网络 → ＋残差',
'Next layer: updated prefix + updated action states':'进入下一层：更新后的前缀＋动作表示',
'Repeat with different parameters for 36 layers → final norms':'按不同层参数重复 36 次 → 各自最终归一化',
'SAME ATTENTION GEOMETRY · DIFFERENT HIDDEN WIDTHS':'隐藏宽度不同，注意力头的形状相同',
'PREFIX':'前缀支路','ATTENTION HEADS':'投影后的注意力头',
'Own learned projections':'使用本支路学习得到的投影参数',
'GQA: 4 query heads share one KV head':'分组查询：每 4 个 Q 头共用一个 KV 头',
'Concatenation changes token length P + S, not head count or head dimension.':'拼接改变词元总数 P＋S，不改变头数和每头维度。',
'CACHE PREFIX K / V · RECOMPUTE ACTION STATES':'缓存前缀键值，每次重算当前动作',
'ONCE PER OBSERVATION':'每次观测：前缀只算一次',
'Prefix-only pass: 36 layers':'前缀单独通过 36 层',
'Save Kp / Vp at every layer':'每层保存前缀 K_p／V_p',
'REUSE IN EACH DENOISING STEP':'每一步去噪：复用同一份前缀',
'Same prefix Kp / Vp':'前缀 K_p／V_p 保持不变',
'No action states appended to this cache':'不把动作的键值写入前缀缓存',
'CURRENT NOISY ACTIONS':'当前的带噪动作＋状态',
'New Qa / Ka / Va at every layer':'每层重新生成动作 Qₐ／Kₐ／Vₐ',
'Q length: S':'当前查询的长度：S',
'ACTION QUERIES READ':'动作查询读取两部分键值',
'[cached Kp ; current Ka]':'键：[缓存前缀 K_p；当前动作 Kₐ]',
'[cached Vp ; current Va]  — length P + S':'值：[缓存前缀 V_p；当前动作 Vₐ]',
'UPDATE WHOLE ACTION CHUNK':'预测速度 → 更新整个动作块',
'Next step: recompute action-side Q / K / V':'下一步：重算动作支路的 Q／K／V',
'A new observation needs':'换了观测之后，',
'a new prefix cache.':'需要重建前缀缓存。',
}
for name in ['layer.svg','shapes.svg','cache.svg']:
 p=OUT/name;s=p.read_text()
 # Only text nodes, so "PREFIX" cannot corrupt longer labels.
 import re
 def replace(m):
  v=m[1];v=translations.get(v,v)
  v=v.replace('values / token','个数／词元')
  return '>'+v+'<'
 s=re.sub(r'>([^<>]+)<',replace,s).replace('Arial,sans-serif','Hiragino Sans GB,Microsoft YaHei,sans-serif')
 s=re.sub(r'<title id="title">.*?</title>','<title id="title">'+{'layer.svg':'双支路单层流程','shapes.svg':'两支路的注意力张量形状','cache.svg':'前缀键值缓存复用'}[name]+'</title>',s)
 p.write_text(s)
# A Chinese adaptation of Jay Alammar's two-word calculation, using original scores.
w1=math.exp(14)/(math.exp(14)+math.exp(12));w2=1-w1
assert abs(w1-.88079707798)<1e-10
D=[text(720,48,'把一个词的注意力，拆成六个看得见的步骤',36),text(720,97,'改编自 Jay Alammar 的两词算例；分数沿用原例，值向量在本图中另设。',26,c=M)]
for x,title in [(440,'“思考”词元'),(1040,'“机器”词元')]:
 D +=[box(x-240,130,480,115,title,['各自生成 Q、K、V'],B)]
rows=[('① 选出查询','只更新第一个词：使用它的 q₁','同一个 q₁ 也会匹配第二个词'),('② 查询与键点积','q₁ · k₁ = 112','q₁ · k₂ = 96'),('③ 按每头维度缩放','112 ÷ √64 = 14','96 ÷ √64 = 12'),('④ 归一化为权重','权重约 88.08%','权重约 11.92%'),('⑤ 乘上值向量','本图设 v₁ = (2, 0)','本图设 v₂ = (0, 4)')]
for i,(label,a,b) in enumerate(rows):
 y=290+i*85;D +=[text(30,y,label,26,anchor='start'),text(480,y,a,27),text(1080,y,b,27)]
D +=[box(200,710,1100,120,'⑥ 把加权后的值向量相加',['z₁ = 0.8808 × (2, 0) ＋ 0.1192 × (0, 4) ≈ (1.7616, 0.4768)'],P),text(720,880,'这里只展示一个头；原例每头 64 维，本文模型每头 128 维，缩放因子不同。',26),text(720,930,'中文改编：WangN2；原图作者：Jay Alammar（2018）；CC BY-NC-SA 4.0。',24,c=M)]
svg('qkv-example.svg',960,'中文两词注意力计算实例，原图作者Jay Alammar，CC BY-NC-SA 4.0',D)
# A concrete original robotic scene, not a measured attention map.
D=[text(720,48,'抓杯实例：动作词元怎样读取图像和指令',36),text(720,95,'原创教学示意：场景、连接及权重均非模型实测，不代表关节命令。',26,c=M)]
D +=[f'<rect x="45" y="135" width="650" height="360" rx="12" fill="#f5f8fc" stroke="{B}" stroke-width="2"/>',text(370,180,'相机画面：杯子、桌面和夹爪',29,B)]
D +=[f'<path d="M90 395 L650 395 L610 470 L120 470 Z" fill="#d7e2e9"/>',f'<path d="M245 280 L345 280 L335 385 L255 385 Z" fill="#c94e46"/>',f'<ellipse cx="295" cy="280" rx="50" ry="14" fill="#e68d82"/>',f'<path d="M345 295 C405 280 405 365 340 350" fill="none" stroke="#c94e46" stroke-width="14"/>',f'<path d="M535 215 L535 255 M495 255 L575 255 M495 255 L495 315 L520 315 M575 255 L575 315 L550 315" fill="none" stroke="{I}" stroke-width="14" stroke-linejoin="round"/>']
for x in [175,305,435,565]:D +=[line(x,210,x,395,'#a8becf',1,False)]
for y in [245,320]:D +=[line(90,y,650,y,'#a8becf',1,False)]
D +=[box(750,135,645,130,'前缀中的语言信息',['“拿起红色杯子” → 指令词元'],B),box(750,300,645,170,'动作专家中的带噪动作',['A₁、A₂……共同更新','每个词元都生成自己的 Q、K、V'],A),line(370,510,370,550),line(1070,485,1070,550)]
D +=[box(45,565,650,130,'前缀提供可读取的键和值',['杯子图块、桌面图块、指令等 K／V'],B),box(750,565,645,130,'动作 A₁ 提供当前查询',['Qₐ₁：对允许读取的键打分'],A),line(720,710,720,755),box(160,770,1120,135,'联合注意力：加权汇总内容，更新 A₁ 的表示',['图像与语言线索＋状态信息＋动作块内部信息'],P),text(720,958,'注意力结果还要经过输出投影、残差和前馈网络；它本身不是夹爪位移。',26)]
svg('robot-example.svg',995,'机器人抓杯的教学场景，动作查询读取图像和文字信息，非实测注意力图',D)
# Exact four-token example: arbitrary post-scale logits and value vectors.
logits=[2,1,0,0];z=sum(math.exp(x) for x in logits);w=[math.exp(x)/z for x in logits]
assert abs(sum(w)-1)<1e-12
assert abs(w[0]+w[2]-.6928902)<1e-6 and abs(w[1]+w[2]-.3071098)<1e-6
D=[text(720,48,'从“允许读取”，走到“实际读了多少”',36),text(720,95,'单头教学算例：A₁ 可读取四个词元；分数和值向量均为手工设定。',26,c=M)]
xs=[240,570,900,1230]
for i,x in enumerate(xs):
 c=B if i<2 else A;D +=[box(x-145,130,290,115,['前缀 P₁','前缀 P₂','动作 A₁','动作 A₂'][i],[f'缩放后分数：{logits[i]}'],c),text(x,290,f'权重 {w[i]*100:.2f}%',30,c),f'<rect x="{x-110}" y="325" width="220" height="160" fill="#f0f3f6"/>',f'<rect x="{x-110}" y="{485-w[i]*240}" width="220" height="{w[i]*240}" fill="{c}"/>',text(x,535,['V₁ = (1, 0)','V₂ = (0, 1)','V₃ = (1, 1)','V₄ = (0, 0)'][i],27)]
D +=[box(90,590,1260,140,'A₁ 的注意力输出：不是只挑最高分的一个词元',[f'输出 = Σ 权重ᵢ × Vᵢ ≈ ({w[0]+w[2]:.4f}, {w[1]+w[2]:.4f})','掩码允许 ≠ 权重相同；分数通过归一化后决定读取比例。'],P),text(720,790,'若改成 P₂ 提问，动作列会先被屏蔽；假设前缀分数仍为 2、1，权重约为 73.11%、26.89%。',24)]
svg('weighted-example.svg',825,'四词元数值实例，区分掩码可见性与softmax权重',D)
# Original comparison of mathematical connectivity; no SD3 artwork is reproduced.
D=[text(720,48,'网上常见的联合注意力图，怎样对应到这份源码？',35),text(720,95,'基于 SD3 官方结构说明重绘连接关系；下方掩码来自本文核查配置。',26,c=M)]
D +=[box(40,140,650,125,'SD3：文本支路＋图像支路',['分别投影，联合注意后分别更新'],B),box(750,140,650,125,'本文：前缀支路＋动作专家',['分别投影，联合注意后分别更新'],A)]
for x,title,sub,c in [(365,'两路之间双向交流','文本能读图像；图像也能读文本',B),(1075,'信息读取受掩码限制','动作可读前缀；前缀不可读动作',A)]:
 D +=[line(x,280,x,325),box(x-325,340,650,125,title,[sub],c)]
D +=[text(365,520,'查询行 ↓ ／ 被读列 →',26),text(1075,520,'查询行 ↓ ／ 被读列 →',26)]
for ox,labels,mask in [(150,['文本','图像'],[[1,1],[1,1]]),(860,['前缀','动作'],[[1,0],[1,1]])]:
 for j,label in enumerate(labels):D +=[text(ox+160+j*180,565,label,28)]
 for i,label in enumerate(labels):
  D +=[text(ox-35,650+i*105,label,28)]
  for j in range(2):
   x=ox+80+j*180;y=595+i*105;allowed=mask[i][j];D +=[f'<rect x="{x}" y="{y}" width="160" height="85" rx="8" fill="{F[G] if allowed else F[M]}"/>',text(x+80,y+52,'可读取' if allowed else '屏蔽',28,G if allowed else M)]
D +=[text(1075,855,'此格只比较跨块连接；前缀内部仍是因果读取。',24,c=M),text(720,920,'相似的是“各自投影—共同计算—拆回”；不能据此认定层数、位置编码、归一化或训练目标相同。',25)]
svg('joint-comparison.svg',960,'SD3双向联合注意力与本文前缀动作掩码的连接关系对比，原创重绘',D)
print('Rendered seven Chinese figures; numeric examples checked.')
