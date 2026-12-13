(()=>{
const root=document.querySelector('#epa-lab'), $=s=>root.querySelector(s);
const sub=([a,b],[x,y])=>[a-x,b-y], mul=([x,y],k)=>[x*k,y*k],dot=([x,y],[a,b])=>x*a+y*b;
function hull(points){
 const sorted=points.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
 function half(ps){
  const h=[];
  for(const p of ps){
   while(h.length>=2){
    const a=h.at(-2),b=h.at(-1),[x,y]=sub(b,a);
    if(dot([-y,x],sub(p,b))>1e-8)break;
    h.pop();
   }
   h.push(p);
  }
  return h.slice(0,-1);
 }
 return half(sorted).concat(half(sorted.reverse()));
}
function edges(poly){
 return poly.map((a,i)=>{
  const b=poly[(i+1)%poly.length],[x,y]=sub(b,a),n=mul([y,-x],1/Math.hypot(x,y));
  return {a,b,n,d:dot(n,a)};
 }).sort((a,b)=>a.d-b.d);
}
const A=[[-60,-48],[60,-48],[60,48],[-60,48]],base=[[-48,0],[-19,-53],[36,-40],[54,11],[13,56]];
const blue='#2460b2',green='#00796c',orange='#c75313',ink='#18354d';
const poly=(ps,c,f,extra='')=>'<polygon points="'+ps.join(' ')+'" stroke="'+c+'" stroke-width="2" fill="'+f+'" '+extra+'/>';
const line=(a,b,c,w=2,extra='')=>'<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'" stroke="'+c+'" stroke-width="'+w+'" '+extra+'/>';
const point=(p,c,r=4)=>'<circle cx="'+p[0]+'" cy="'+p[1]+'" r="'+r+'" fill="'+c+'" stroke="white"/>';
const label=(x,y,t,c)=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" font-size="15" font-weight="600">'+t+'</text>';
let step=0;
function draw(){
 const x=+$('#epa-x').value,B=base.map(([u,v])=>[u+x,v]),pairs=A.flatMap(a=>B.map(b=>sub(a,b))),D=hull(pairs);
 const frames=[];
 if(x<108){
  // Select a strictly enclosing teaching simplex, then use support queries.
  let P;
  for(let i=0;i<D.length&&!P;i++)for(let j=i+1;j<D.length&&!P;j++)for(let k=j+1;k<D.length&&!P;k++){
   const t=[D[i],D[j],D[k]];
   if(edges(t)[0].d>1e-7)P=t;
  }
  for(let i=0;i<=D.length;i++){
   const {a,b,n,d}=edges(P)[0],s=pairs.reduce((p,q)=>dot(q,n)>dot(p,n)?q:p),h=dot(s,n);
   frames.push({P,a,b,n,d,s,h});
   if(h-d<1e-7)break;
   P=hull([...P,s]);
  }
 }
 step=Math.min(step,Math.max(0,frames.length-1));
 const f=frames[step],done=f&&step===frames.length-1;
 const distance=108-x;
 let left=poly(A,blue,'#bcd9ff')+poly(B,green,'#66cfbb99')+label(-46,5,'A',blue)+label(x+5,-16,'B',green);
 if(x!==108)left+=line([x-48,0],[60,0],orange,3,'marker-end="url(#epa-tip)"');
 if(done)left+=poly(base.map(([u,v])=>[u+108,v]),orange,'none','stroke-dasharray="5 4"');
 $('#epa-world').innerHTML=left;
 let right=line([-290,0],[130,0],'#becdd8',1)+line([0,-119],[0,119],'#becdd8',1)+poly(D,blue,'#dbeaff88','stroke-dasharray="5 3"')+pairs.map(p=>point(p,blue,2.6)).join('');
 if(f){
  const {P,a,b,n,d,s,h}=f;
  right+=poly(P,green,'#6cd4bb55')+line(a,b,orange,4)+line([0,0],mul(n,h),orange,2,'marker-end="url(#epa-head)"')+line(mul(n,h),s,orange,1.6,'stroke-dasharray="3 3"')+point(s,orange,5)+label(s[0]+6,s[1]-7,'S',orange);
 }else right+=line([distance,0],[0,0],orange,3);
 $('#epa-space').innerHTML=right+point([0,0],ink,4)+label(5,18,'O',ink);
 $('#epa-xval').textContent=x;
 $('#epa-state').textContent=x>108?'分离 · 间距 '+(-distance):x===108?'相切 · 间距 0':done?'收敛 · 穿透深度 '+distance:'重叠 · EPA 第 '+(step+1)+' 轮';
 $('#epa-read').textContent=f?'最近边距离 d = '+f.d.toFixed(2)+'　支撑投影 h = '+f.h.toFixed(2)+'　差值 = '+Math.max(0,f.h-f.d).toFixed(2):'原点在差集'+(x===108?'边界上。此时只接触。':'外。橙线给出到差集的最短距离。');
 $('#epa-msg').textContent=!f?'此时无需 EPA。选择「重叠」查看扩张。':done?'最近边已贴到真实边界。固定 A，将 B 向右移动 '+distance+' 个图示单位即可恰好接触，虚线轮廓是终点。':'橙色粗边离 O 最近。沿外法向找到支撑点 S，下一步把 S 加入绿色凸包，再重新选边。';
 $('#epa-prev').disabled=!step;$('#epa-next').disabled=!f||done;$('#epa-end').disabled=!f||done;
}
function move(x){$('#epa-x').value=x;step=0;draw()}
root.querySelectorAll('[data-shift]').forEach(b=>b.onclick=()=>move(b.dataset.shift));
$('#epa-x').oninput=e=>move(e.target.value);
$('#epa-next').onclick=()=>{step++;draw()};$('#epa-prev').onclick=()=>{step--;draw()};$('#epa-end').onclick=()=>{step=99;draw()};
const svg=$('#epa-scene');
function drag(e){const p=new DOMPoint(e.clientX,e.clientY).matrixTransform($('#epa-world').getScreenCTM().inverse());move(Math.round(p.x))}
svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);drag(e)};svg.onpointermove=e=>{if(svg.hasPointerCapture(e.pointerId))drag(e)};
draw();
})();
