from pathlib import Path
from html import escape
out=Path('site/assets/acupuncture')
front=[('中脘 CV12','上腹部正中区域',720,440,'left',340),('气海 CV6','下腹部正中区域',720,505,'left',500),('曲池 LI11','肘部外侧区域',873,430,'right',335),('内关 PC6','前臂掌侧区域',932,535,'right',500),('足三里 ST36','小腿前外侧区域',767,740,'right',730)]
back=[('风池 GB20','枕骨下方、后颈两侧',746,278,'right',245),('大椎 GV14','后颈与上背交界正中',720,307,'left',330),('肾俞 BL23','腰部脊柱两侧区域',750,480,'right',445),('委中 BL40','膝关节后方区域',748,695,'left',650),('承山 BL57','小腿后方区域',750,794,'right',780)]
def text(x,y,s,size=26,fill='#193c50'):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}">{escape(s)}</text>'
for side,points,title in [('front',front,'正面／前侧'),('back',back,'背面／后侧')]:
 s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 1080" font-family="PingFang SC,Microsoft YaHei,sans-serif"><rect width="1440" height="1080" rx="24" fill="#f3f7fa"/>'
 s+=text(50,65,'常见穴位区域示意 · '+title,38)+text(50,110,'中文名称＋国际常用代号｜仅选取部分穴位，不是完整经络图',25)
 # Simplified body silhouette, not a clinical positioning model.
 s+='<g fill="#dce7ed" stroke="#9db4c2" stroke-width="3"><ellipse cx="720" cy="223" rx="53" ry="65"/><path d="M692 280 L690 306 Q640 303 616 340 L573 420 L531 523 L512 565 Q505 588 520 599 Q536 606 547 582 L559 553 L606 457 L651 382 L655 490 Q644 531 656 571 L670 686 L666 815 L650 934 Q633 953 646 966 L696 966 L707 819 L717 691 L720 597 L723 691 L733 819 L744 966 L794 966 Q807 953 790 934 L774 815 L770 686 L784 571 Q796 531 785 490 L789 382 L834 457 L881 553 L893 582 Q904 606 920 599 Q935 588 928 565 L909 523 L867 420 L824 340 Q800 303 750 306 L748 280 Z"/></g>'
 # actual arm points aligned with silhouette
 if side=='front':
  points=[(n,d,(849 if n.startswith('曲池') else 895 if n.startswith('内关') else x),(430 if n.startswith('曲池') else 535 if n.startswith('内关') else y),a,b) for n,d,x,y,a,b in points]
  s+='<path d="M703 230 Q720 240 737 230 M705 255 Q720 264 735 255" fill="none" stroke="#9db4c2" stroke-width="3"/><circle cx="720" cy="484" r="4" fill="#9db4c2"/>'
 else:s+='<path d="M720 310 L720 555 M666 350 Q690 380 690 420 M774 350 Q750 380 750 420" fill="none" stroke="#b3c5cf" stroke-width="3"/>'
 for name,desc,x,y,align,ly in points:
  lx=60 if align=='left' else 1035
  end=405 if align=='left' else 1020
  s+=f'<path d="M{x} {y} L{end-15 if align=="left" else end+15} {y} L{end} {ly+15}" fill="none" stroke="#3d8b83" stroke-width="2"/><circle cx="{x}" cy="{y}" r="8" fill="#007f77" stroke="white" stroke-width="3"/>'
  s+=text(lx,ly,name,30)+text(lx,ly+39,desc,23)
 s+=text(50,1025,'双侧穴位仅标一侧以便阅读；体表投影为概略示意，不能据此定位或进针。',25)
 s+='</svg>';(out/f'acupoints-{side}.svg').write_text(s)
