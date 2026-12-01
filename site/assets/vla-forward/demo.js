(() => {
  const root = document.getElementById('vla-demo');
  if (!root) return;
  const names = ['P1', 'P2', 'A1', 'A2'];
  const visible = [[true,false,false,false],[true,true,false,false],[true,true,true,true],[true,true,true,true]];
  const buttons = root.querySelectorAll('[data-query]');
  function select(index) {
    buttons.forEach(button => button.setAttribute('aria-pressed', String(Number(button.dataset.query) === index)));
    root.querySelectorAll('[data-key]').forEach(source => {
      const allowed = visible[index][Number(source.dataset.key)];
      source.classList.toggle('blocked', !allowed);
      source.querySelector('strong').textContent = allowed ? '可读取' : '已屏蔽';
    });
    root.querySelector('#vla-query-detail').textContent = names[index] + ' 的 Q 可读取 ' + names.filter((_, key) => visible[index][key]).join('、') + ' 的 K/V。';
  }
  buttons.forEach(button => button.addEventListener('click', () => select(Number(button.dataset.query))));
  select(2);
})();
