(() => {
  // Equal links, elbow-up branch. All lengths in mm.
  const $ = id => document.getElementById(id);
  const polar = a => [100*Math.cos(a),100*Math.sin(a)];
  function ik(x) {
    const h = Math.acos(Math.hypot(x,80)/200);
    return [Math.atan2(80,x)+h,-2*h];
  }
  const start=ik(50), end=ik(150);
  function points(t,line) {
    const [a,b]=line ? ik(50+100*t) : start.map((v,i)=>v+t*(end[i]-v));
    const elbow=polar(a), hand=polar(a+b).map((v,i)=>v+elbow[i]);
    return [[0,0],elbow,hand];
  }
  const plot=([x,y])=>[320+5*x,675-5*y].join(',');
  $('arc').setAttribute('points',Array.from({length:101},(_,i)=>plot(points(i/100,false)[2])).join(' '));
  function draw(){
    const t=Number($('progress-arm').value)/100;
    for(const line of [false,true]){
      const joints=points(t,line);
      $(line?'linear':'joint').setAttribute('points',joints.map(plot).join(' '));
      joints.slice(1).forEach((p,i)=>{
        const dot=$((line?'l':'j')+i);
        const [x,y]=plot(p).split(',');
        dot.setAttribute('cx',x);
        dot.setAttribute('cy',y);
      });
    }
    const [x,y]=points(t,false)[2];
    $('position-report').textContent=Math.round(t*100)+'% 进度 · 蓝色 ('+x.toFixed(1)+', '+y.toFixed(1)+') mm，橙色 ('+(50+100*t).toFixed(1)+', 80.0) mm。蓝线垂直偏差 '+Math.abs(y-80).toFixed(1)+' mm。';
  }
  $('progress-arm').addEventListener('input',draw);
  draw();
})();
