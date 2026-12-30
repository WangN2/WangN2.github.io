// A rectified scanline. The right signal is the same surface shifted by 100 px.
function stereoSweep(radius, mark) {
  function signal(x) {
    const phase = ((x % 12) + 12) % 12;
    return mark && x >= 22 && x <= 26 ? 2 : Number(phase < 4);
  }
  return Array.from({length: 37}, (_, i) => {
    const disparity = 82 + i;
    let cost = 0;
    for (let x = -radius; x <= radius; x++) {
      cost += Math.abs(signal(x) - signal(x - disparity + 100));
    }
    return {disparity, cost: cost / (2 * radius + 1)};
  });
}
if (typeof module !== 'undefined') module.exports = stereoSweep;
if (typeof document !== 'undefined') {
  const box = document.getElementById('stereo-lab');
  const radius = box.querySelector('input[type=range]');
  const mark = box.querySelector('input[type=checkbox]');
  function render() {
    const r = Number(radius.value);
    const rows = stereoSweep(r, mark.checked);
    const minimum = Math.min(...rows.map(row => row.cost));
    const winners = rows.filter(row => row.cost === minimum);
    const next = [...rows].sort((a,b) => a.cost-b.cost)[1];
    const y = c => 151 - 120 * c;
    box.querySelector('output').textContent = (r*2+1) + ' px';
    box.querySelector('polyline').setAttribute('points',rows.map(({cost},i) => (36+i*10)+','+y(cost)).join(' '));
    const points = box.querySelector('.minima');
    points.replaceChildren();
    for (const {disparity,cost} of winners) {
      const dot = document.createElementNS('http://www.w3.org/2000/svg','circle');
      dot.setAttribute('cx',36+10*(disparity-82));
      dot.setAttribute('cy',y(cost));
      dot.setAttribute('r',5);
      points.append(dot);
    }
    box.querySelector('.rv-result').textContent = '最优视差 ' + winners.map(w=>w.disparity).join(' / ') +
      ' px　·　代价差 ' + (next.cost-minimum).toFixed(3);
    box.querySelector('.rv-depth').textContent = '对应深度 ' + winners.map(w=>(60000/w.disparity).toFixed(1)).join(' / ') +
      ' mm。' + (winners.length===1 ? '当前合成信号有唯一最优解。' : '存在并列解，应保留歧义。');
  }
  box.addEventListener('input', render);
  render();
}
