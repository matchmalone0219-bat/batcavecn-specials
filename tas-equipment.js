(() => {
  const root = document.querySelector('#gear-index');
  if (!root) return;
  const groups = [...root.querySelectorAll('[data-group]')];
  const views = root.querySelectorAll('[data-view]');
  const field = root.querySelector('input');
  const grid = root.querySelector('.gear-grid');
  const reel = root.querySelector('.gear-reel');
  const empty = root.querySelector('#gear-empty');
  const normalize = value => value.toLowerCase().replace(/[\s·《》'’:\-]/g, '');
  const items = new Map([...grid.children].map(card => [
    card.dataset.gear, {card, terms: normalize(card.dataset.terms)}
  ]));
  const scenes = [...reel.children].map(row => ({
    row, terms: normalize(row.dataset.scene), links: row.querySelectorAll('[data-gear]')
  }));
  let group = '';
  let view = 'items';

  function filter() {
    const query = field.value.trim().replace(/(BTAS|TNBA)\s+(?=\d{3}\b)/gi, '$1').split(/\s+/).map(normalize);
    // Match a single appearance so one episode's number can't match another episode's title.
    const found = new Set();
    let count = 0;
    for (const scene of scenes) {
      let visible = false;
      for (const link of scene.links) {
        const item = items.get(link.dataset.gear);
        const match = (!group || group === item.card.dataset.kind)
          && query.every(term => item.terms.includes(term) || scene.terms.includes(term));
        link.hidden = !match;
        if (match) {
          found.add(item);
          visible = true;
        }
      }
      scene.row.hidden = !visible;
      if (visible) count++;
    }
    for (const item of items.values()) item.card.hidden = !found.has(item);
    grid.hidden = view !== 'items' || !found.size;
    reel.hidden = view !== 'episodes' || !found.size;
    for (const button of groups) button.setAttribute('aria-pressed', String(button.dataset.group === group));
    for (const button of views) button.setAttribute('aria-pressed', String(button.dataset.view === view));
    root.querySelector('[role=status]').textContent = found.size + ' 件 · ' + count + ' 集';
    empty.hidden = found.size !== 0;
  }

  function update() {
    filter();
    const url = new URL(location.href);
    for (const [key, value] of [['group', group], ['q', field.value.trim()], ['view', view === 'episodes' ? view : '']]) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    history.replaceState(history.state, '', url);
  }

  function restore() {
    const params = new URLSearchParams(location.search);
    const requested = params.get('group');
    group = groups.some(button => button.dataset.group === requested) ? requested : '';
    view = params.get('view') === 'episodes' ? 'episodes' : 'items';
    field.value = params.get('q') || '';
    filter();
  }

  for (const button of views) button.addEventListener('click', () => {
    view = button.dataset.view;
    update();
  });
  for (const button of groups) button.addEventListener('click', () => {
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
  for (const tools of root.querySelectorAll('.atlas-tools')) tools.hidden = false;
})();
