/* 动作块与推理延迟：chunk 覆盖多久、需要几块同时在飞。 */
(function(){
 const root=document.querySelector('.eb-lab');
 if(!root)return;
 const cv=root.querySelector('[data-canvas]'), st=root.querySelector('[data-status]');
 const read=n=>root.querySelector('[data-read="'+n+'"]'), out=n=>root.querySelector('[data-out="'+n+'"]');
 const S={T:300,K:8,f:100};   // 推理延迟 ms / chunk 步数 / 控制频率 Hz

 function draw(){
  const tChunk = S.K / S.f * 1000;          // 单块覆盖时长 ms
  const depth  = Math.ceil(S.T / tChunk);   // 要连续执行需要几块同时在飞
  const stallHz= 1000 / S.T;                // 同步模式下会掉到这个频率
  const stall  = tChunk < S.T;

  const W=560, H=250, dpr=Math.min(devicePixelRatio||1,2);
  cv.width=W*dpr; cv.height=H*dpr; cv.style.width=W+'px'; cv.style.height=H+'px';
  const g=cv.getContext('2d'); g.setTransform(dpr,0,0,dpr,0,0); g.clearRect(0,0,W,H);

  // 时间窗：3 个推理周期
  const total=S.T*3;
  const padL=76,padR=16,padT=46;
  const sc=(W-padL-padR)/total;
  const X=t=>padL+t*sc;
  const laneH=44, y1=padT, y2=padT+laneH+30;

  g.font='12px ui-sans-serif,system-ui,sans-serif'; g.textBaseline='middle';

  // 时间刻度（避开「首次动作」那条线）
  g.fillStyle='#8a9bab'; g.textAlign='center';
  for(let i=0;i<=3;i++){
   const t=total*i/3;
   if(Math.abs(X(t)-X(S.T))<34 && i>0 && i<3) continue;
   g.textAlign = i===0 ? 'left' : (i===3 ? 'right' : 'center');
   g.fillText(Math.round(t)+'ms', X(t), 22);
  }

  // 泳道底
  g.fillStyle='#f2f6fa';
  g.fillRect(padL,y1,(W-padL-padR),laneH);
  g.fillRect(padL,y2,(W-padL-padR),laneH);
  g.fillStyle='#5d7083'; g.textAlign='right';
  g.fillText('慢层推理', padL-10, y1+laneH/2);
  g.fillText('快层执行', padL-10, y2+laneH/2);

  // 推理块：背靠背，每 T 出一个结果
  for(let k=0;k<3;k++){
   const t0=k*S.T, w=S.T*sc;
   g.fillStyle='#cfe2f2'; g.fillRect(X(t0)+1,y1+4,w-2,laneH-8);
   g.fillStyle='#3c6b93'; g.textAlign='left'; g.font='12px ui-sans-serif,system-ui,sans-serif';
   if(w>60) g.fillText('推理 '+Math.round(S.T)+'ms', X(t0)+8, y1+laneH/2);
  }

  // 播放块：第 k 块在第 k*T 时刻才拿到，只能撑 tChunk
  for(let k=1;k<=2;k++){
   const t0=k*S.T, w=Math.min(tChunk,total-t0)*sc;
   g.fillStyle='#2f7d6a'; g.fillRect(X(t0)+1,y2+4,Math.max(w-1,2),laneH-8);

   // 之后的空档：等到下一块
   const gs=t0+tChunk, ge=Math.min((k+1)*S.T,total);
   if(ge>gs){
    const gx=X(gs), gw=(ge-gs)*sc;
    g.fillStyle='#fbe4da'; g.fillRect(gx,y2+4,gw,laneH-8);
    g.strokeStyle='#d6886b'; g.setLineDash([4,3]); g.lineWidth=1.5;
    g.strokeRect(gx+1,y2+5,Math.max(gw-2,2),laneH-10); g.setLineDash([]);
    if(gw>60){
     g.fillStyle='#a33a1c'; g.textAlign='center';
     g.fillText('停等 '+Math.round(ge-gs)+'ms', gx+gw/2, y2+laneH/2);
    }
   }
  }

  // 首次动作
  g.strokeStyle='#19334d'; g.lineWidth=1.5; g.setLineDash([5,4]);
  g.beginPath(); g.moveTo(X(S.T),y1-8); g.lineTo(X(S.T),y2+laneH+4); g.stroke(); g.setLineDash([]);
  g.fillStyle='#19334d'; g.textAlign='center'; g.font='11px ui-sans-serif,system-ui,sans-serif';
  g.fillText('首次动作', X(S.T), y1-18);

  // 底部结论
  g.textAlign='left'; g.font='13px ui-sans-serif,system-ui,sans-serif';
  g.fillStyle= stall ? '#a33a1c' : '#2f7d6a';
  g.fillText(stall ? '缺口 '+Math.round(S.T-tChunk)+' ms / 周期' : '无停等', padL, y2+laneH+22);
  g.fillStyle='#5d7083'; g.font='12px ui-sans-serif,system-ui,sans-serif';
  g.fillText('连续执行需 '+depth+' 块同时在飞', padL+150, y2+laneH+22);

  read('chunk').textContent=tChunk.toFixed(0)+' ms';
  read('depth').textContent=depth+' 块';
  read('depth').dataset.warn=String(depth>1);
  read('stall').textContent=stallHz.toFixed(1)+' Hz';
  read('stall').dataset.warn=String(stall);
  read('cfg').textContent=S.K+' 步 @ '+S.f+' Hz';
  out('T').textContent=S.T+' ms';
  out('K').textContent=S.K+' 步';
  out('f').textContent=S.f+' Hz';

  st.dataset.warn=String(stall);
  st.textContent = stall
   ? '单块只覆盖 '+tChunk.toFixed(0)+' ms，而推理要 '+S.T+' ms。同步执行的话，机器人播完一块就得停下来等下一块，实际控制频率掉到 '+stallHz.toFixed(1)+' Hz。要维持 '+S.f+' Hz，至少需要 '+depth+' 块同时在飞（流水线深度 '+depth+'）。'
   : '单块覆盖 '+tChunk.toFixed(0)+' ms ≥ 推理 '+S.T+' ms，同步执行也不会停等。但注意：chunk 越长，机器人对突发事件的反应越迟钝——首次动作之后，它要先把这块播完才可能改变主意。';
 }

 root.querySelectorAll('[data-in]').forEach(el=>{
  el.addEventListener('input',()=>{ S[el.dataset.in]=Number(el.value); draw(); });
 });
 draw(); root.dataset.ready='true';
})();
