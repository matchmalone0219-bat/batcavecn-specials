// Filters never change the premiere sequence or create a second copy of a title.
(() => {
  const root = document.querySelector('#timeline');
  if (!root) return;
  const controls = root.querySelector('#time-controls');
  const periods = [...root.querySelectorAll('[data-period]')];
  const years = [...controls.querySelectorAll('[data-year]')];
  const views = [...controls.querySelectorAll('[data-view]')];
  const entries = [...root.querySelectorAll('.time-entry')].map(row => ({
    row, year: row.closest('[data-period]').dataset.period,
    film: row.dataset.series === 'films',
    milestone: !!row.querySelector('.time-work p'),
    debut: !!row.querySelector('.time-debuts'),
    done: row.querySelector('[data-action=done]')
  }));
  const empty = root.querySelector('#time-empty');
  const params = new URLSearchParams(location.search);
  const unfinished = controls.querySelector('[data-view=unfinished]');
  unfinished.hidden = !entries[0].done;
  let year = years.find(b => b.dataset.year === params.get('year'))?.dataset.year || '';
  let view = views.find(b => !b.hidden && b.dataset.view === params.get('view'))?.dataset.view || 'all';

  function render() {
    let total = 0;
    for (const item of entries) {
      const match = view === 'all' || (view === 'milestones' && item.milestone) ||
        (view === 'debuts' && item.debut) || (view === 'films' && item.film) ||
        (view === 'unfinished' && item.done.getAttribute('aria-pressed') !== 'true');
      item.row.hidden = !match || !!(year && year !== item.year);
      if (!item.row.hidden) total++;
    }
    periods.forEach(section => { section.hidden = !section.querySelector('li:not([hidden])'); });
    years.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.year === year)));
    views.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === view)));
    root.querySelector('#time-count').textContent = '显示 ' + total + ' / ' + entries.length + ' 项';
    empty.hidden = total > 0;
  }

  function select(period, type) {
    year = period;
    view = type;
    const url = new URL(location.href);
    url.hash = '';
    if (year) url.searchParams.set('year', year);
    else url.searchParams.delete('year');
    if (view !== 'all') url.searchParams.set('view', view);
    else url.searchParams.delete('view');
    history.replaceState(history.state, '', url);
    render();
  }

  controls.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (button) select(button.dataset.year ?? year, button.dataset.view ?? view);
  });
  empty.querySelector('button').addEventListener('click', () => {
    select('', 'all');
    years[0].focus();
  });
  document.addEventListener('watch:updated', () => { if (view === 'unfinished') render(); });
  controls.hidden = false;
  render();
})();
