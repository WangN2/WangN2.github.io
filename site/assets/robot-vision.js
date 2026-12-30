(() => {
  const get = id => document.getElementById(id);
  function draw() {
    const z = Number(get('distance').value);
    const crop = Number(get('window-width').value);
    const pixel = 1000 * 3 / z;
    const scaled = pixel * 384 / crop;
    get('z-label').textContent = z + ' mm';
    get('crop-label').textContent = crop + ' px';
    for (const [id,n] of [['native',pixel],['overview',pixel/5],['detail',scaled]]) {
      get(id).textContent = n.toFixed(2) + ' px';
      const bar = get(id+'-bar');
      bar.setAttribute('width',n*4);
      bar.setAttribute('x',Number(bar.dataset.center)-n*2);
    }
  }
  document.querySelectorAll('.rv input').forEach(input => input.addEventListener('input',draw));
  draw();
})();
