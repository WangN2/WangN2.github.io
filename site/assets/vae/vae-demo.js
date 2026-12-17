(function(){
 var root=document.querySelector('.vae-lab'); if(!root) return;
 var cv=root.querySelector('[data-canvas]'), st=root.querySelector('[data-status]');
 var M=window.VAE_MODEL, D=window.VAE_DATA;
 var R=3.0;                       // 两个面板的世界范围 [-R, R]
 function mat(W,x){var y=new Array(W.length);for(var i=0;i<W.length;i++){var w=W[i],s=0;for(var j=0;j<w.length;j++)s+=w[j]*x[j];y[i]=s;}return y;}
 function addb(y,b){return y.map(function(v,i){return v+b[i];});}
 function relu(v){return v.map(function(x){return x>0?x:0;});}
 function lin(layer,x,act){var y=addb(mat(layer.W,x),layer.b);return act?relu(y):y;}
 function encLayer(x){var h=lin(M.enc0,x,true);return lin(M.enc1,h,true);}
 function encode(x){var h=encLayer(x);return {mu:lin(M.mu,h,false),lv:lin(M.lv,h,false)};}
 function decode(z){var h=lin(M.dec0,z,true);h=lin(M.dec1,h,true);return lin(M.dec3,h,false);}

 var z=[0,0], mode='free', A=null, B=null, t=0.5, last=null;

 function draw(){
  var W0=340, H0=340, dpr=Math.min(devicePixelRatio||1,2);
  cv.width=W0*2*dpr; cv.height=H0*dpr; cv.style.width=(W0*2)+'px'; cv.style.height=H0+'px';
  var g=cv.getContext('2d'); g.setTransform(dpr,0,0,dpr,0,0); g.clearRect(0,0,W0*2,H0);
  var box={x:0,y:0,w:W0,h:H0}, box2={x:W0,y:0,w:W0,h:H0};
  function sx(b,p){return b.x+b.w*((p[0]+R)/(2*R));}
  function sy(b,p){return b.y+b.h*(1-(p[1]+R)/(2*R));}
  [box,box2].forEach(function(b,i){
    g.fillStyle='#fbfdff'; g.fillRect(b.x,b.y,b.w,b.h);
    g.strokeStyle='#eef2f6'; g.lineWidth=1;
    for(var k=-3;k<=3;k++){
      var px=b.x+b.w*((k+R)/(2*R)), py=b.y+b.h*(1-(-k+R)/(2*R));
      g.beginPath();g.moveTo(px,b.y);g.lineTo(px,b.y+b.h);g.stroke();
      g.beginPath();g.moveTo(b.x,py);g.lineTo(b.x+b.w,py);g.stroke();
    }
    g.strokeStyle='#dbe4eb'; g.strokeRect(b.x+0.5,b.y+0.5,b.w-1,b.h-1);
  });
  g.font='12px -apple-system,"PingFang SC",sans-serif'; g.fillStyle='#5d7083';
  g.fillText('潜空间 z',12,20); g.fillText('数据空间 x',W0+12,20);

  // 左侧：先验 1σ 圆 + 编码后的后验均值
  g.save(); g.strokeStyle='#b9cfe0'; g.setLineDash([4,4]);
  g.beginPath(); g.ellipse(sx(box,[0,0]),sy(box,[0,0]),box.w*(1/(2*R)),box.h*(1/(2*R)),0,0,Math.PI*2); g.stroke();
  g.restore();
  g.fillStyle='rgba(23,109,174,.28)';
  D.mus.forEach(function(p){g.beginPath();g.arc(sx(box,p),sy(box,p),1.4,0,Math.PI*2);g.fill();});
  // 右侧：数据
  g.fillStyle='rgba(93,112,131,.30)';
  D.pts.forEach(function(p){g.beginPath();g.arc(sx(box2,p),sy(box2,p),1.4,0,Math.PI*2);g.fill();});

  var cur;
  if(mode==='interp'&&A&&B){
    g.strokeStyle='#176dae'; g.lineWidth=2; g.setLineDash([5,4]);
    g.beginPath(); g.moveTo(sx(box,A),sy(box,A)); g.lineTo(sx(box,B),sy(box,B)); g.stroke(); g.setLineDash([]);
    cur=[A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t];
    // 右侧解码轨迹
    g.strokeStyle='#b0592f'; g.lineWidth=2; g.beginPath();
    for(var i=0;i<=40;i++){var tt=i/40;var zz=[A[0]+(B[0]-A[0])*tt,A[1]+(B[1]-A[1])*tt];var x=decode(zz);
      if(i===0)g.moveTo(sx(box2,x),sy(box2,x));else g.lineTo(sx(box2,x),sy(box2,x));}
    g.stroke();
    g.fillStyle='#176dae'; [A,B].forEach(function(p){g.beginPath();g.arc(sx(box,p),sy(box,p),3.5,0,Math.PI*2);g.fill();});
    g.fillStyle='#b0592f'; [A,B].forEach(function(p){var x=decode(p);g.beginPath();g.arc(sx(box2,x),sy(box2,x),3.5,0,Math.PI*2);g.fill();});
  } else cur=z;

  var x=decode(cur);
  g.fillStyle='#176dae'; g.beginPath(); g.arc(sx(box,cur),sy(box,cur),4.5,0,Math.PI*2); g.fill();
  g.strokeStyle='#fff'; g.lineWidth=1.5; g.stroke();
  g.fillStyle='#b0592f'; g.beginPath(); g.arc(sx(box2,x),sy(box2,x),4.5,0,Math.PI*2); g.fill();
  g.strokeStyle='#fff'; g.lineWidth=1.5; g.stroke();

  // 采样点（N(0,I)）用浅色点显示，采样时累积
  if(last){ g.fillStyle='rgba(176,89,47,.45)'; last.forEach(function(p){g.beginPath();g.arc(sx(box2,p),sy(box2,p),2,0,Math.PI*2);g.fill();}); }

  var tx=root.querySelector('[data-z]'), tx2=root.querySelector('[data-x]');
  if(tx) tx.textContent='('+cur[0].toFixed(2)+', '+cur[1].toFixed(2)+')';
  if(tx2) tx2.textContent='('+x[0].toFixed(2)+', '+x[1].toFixed(2)+')';
  var s=root.querySelector('[data-in="z1"]'), s2=root.querySelector('[data-in="z2"]');
  if(mode==='free'){ if(s)s.value=cur[0].toFixed(2); if(s2)s2.value=cur[1].toFixed(2); }
  var tr=root.querySelector('[data-in="t"]'); if(tr) tr.value=t;
  var o1=root.querySelector('[data-out="z1"]'), o2=root.querySelector('[data-out="z2"]'), ot=root.querySelector('[data-out="t"]');
  if(o1)o1.textContent=cur[0].toFixed(2); if(o2)o2.textContent=cur[1].toFixed(2); if(ot)ot.textContent=t.toFixed(2);
  if(st){
    if(mode==='interp') st.textContent='从 A 到 B 在潜空间里走直线，右边是解码出的轨迹。两个团之间的空白处，轨迹会“折”回数据上。';
    else st.textContent='拖动 z，右边是解码出的点。潜空间里每一点都能解出一个数据点——这就是「可采样」。';
  }
 }

 function setZ(v){ if(mode!=='free'){mode='free';} z=v.slice(); draw(); }
 root.querySelector('[data-in="z1"]').addEventListener('input',function(e){ setZ([Number(e.target.value),z[1]]); });
 root.querySelector('[data-in="z2"]').addEventListener('input',function(e){ setZ([z[0],Number(e.target.value)]); });
 root.querySelector('[data-in="t"]').addEventListener('input',function(e){ if(mode==='interp'){ t=Number(e.target.value); draw(); } });
 root.querySelector('[data-btn="sample"]').addEventListener('click',function(){
   z=[gauss(),gauss()]; mode='free'; setZ(z);
 });
 root.querySelector('[data-btn="reset"]').addEventListener('click',function(){ z=[0,0]; mode='free'; setZ(z); });
 root.querySelector('[data-btn="interp"]').addEventListener('click',function(){
   // 取两个编码点作为端点
   var i=Math.floor(Math.random()*D.mus.length), j=Math.floor(Math.random()*D.mus.length);
   A=D.mus[i]; B=D.mus[j]; t=0.5; mode='interp'; draw();
 });
 function gauss(){var u=0,v=0;while(u===0)u=Math.random();while(v===0)v=Math.random();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v);}

 draw(); root.dataset.ready='true';
})();
