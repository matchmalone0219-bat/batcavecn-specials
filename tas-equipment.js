(() => {
  const root = document.querySelector('#gear-index');
  if (!root) return;
  const tools = root.querySelector('.atlas-tools');
  const buttons = [...tools.querySelectorAll('[data-group]')];
  const field = tools.querySelector('input');
  const cards = [...root.querySelectorAll('.gear-card')];
  const empty = root.querySelector('#gear-empty');
  const normalize = value => value.toLowerCase().replace(/[\s·《》'’:\-]/g, '');
  const terms = cards.map(card => normalize(card.dataset.terms));
  let group = '';

  function filter() {
    const query = field.value.trim().replace(/(BTAS|TNBA)\s+(?=\d{3}\b)/gi, '$1').split(/\s+/).map(normalize);
    let count = 0;
    cards.forEach((card, index) => {
      const inGroup = !group || group === card.dataset.kind;
      card.hidden = !inGroup || !query.every(term => terms[index].includes(term));
      if (!card.hidden) count++;
    });
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.group === group));
    tools.querySelector('[role=status]').textContent = count + ' 件';
    empty.hidden = count !== 0;
  }

  // Preserve the reader's selection on back navigation and in shared catalogue links.
  function update() {
    filter();
    const url = new URL(location.href);
    for (const [key, value] of [['group', group], ['q', field.value.trim()]]) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    history.replaceState(history.state, '', url);
  }

  function restore() {
    const params = new URLSearchParams(location.search);
    const requested = params.get('group');
    group = buttons.some(button => button.dataset.group === requested) ? requested : '';
    field.value = params.get('q') || '';
    filter();
  }

  for (const button of buttons) button.addEventListener('click', () => {
    group = button.dataset.group;
    update();
  });
  field.addEventListener('input', update);
  empty.querySelector('button').addEventListener('click', () => {
    group = field.value = '';
    update();
    field.focus();
  });
  window.addEventListener('pageshow', restore);
  restore();
  tools.hidden = false;
})();
