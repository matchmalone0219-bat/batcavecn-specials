// Only explicit edits change the viewing log. Keep one key per title so unrelated
// edits in different tabs cannot overwrite each other.
(() => {
  const prefix = 'dark-deco:watch:v1:';
  const panels = [...document.querySelectorAll('[data-watch]')];
  const meters = [...document.querySelectorAll('[data-watch-total]')].map(node =>
    ({node, keys: node.dataset.watchTotal.split(' ')}));
  const library = document.querySelector('#watch-library');
  const catalog = document.querySelector('#episode-filter');
  const cache = new Map();
  const temporary = new Set();
  const notice = document.createElement('p');
  notice.className = 'watch-notice';
  notice.setAttribute('role', 'status');
  notice.hidden = true;
  const main = document.querySelector('main .section');
  main.querySelector('.screen-head')?.after(notice);
  if (!notice.isConnected) main.prepend(notice);

  function warn() {
    notice.textContent = '浏览器存储不可用。未能保存的改动只在本页有效。';
    notice.hidden = false;
  }

  function read(key) {
    if (temporary.has(key)) return cache.get(key);
    let raw;
    try {
      raw = localStorage.getItem(prefix + key);
    } catch {
      warn();
    }
    let data;
    try { data = JSON.parse(raw || 'null'); } catch { data = null; }
    return {
      favorite: data?.favorite === true,
      progress: Number.isInteger(data?.progress) && data.progress >= 0 && data.progress <= 100 ? data.progress : 0,
      updated: Number.isFinite(data?.updated) ? data.updated : 0
    };
  }

  function get(key) {
    if (!cache.has(key)) cache.set(key, read(key));
    return cache.get(key);
  }

  function edit(key, action, percent) {
    const entry = read(key);
    if (action === 'favorite') {
      entry.favorite = !entry.favorite;
    } else {
      entry.progress = action === 'done' ? (entry.progress === 100 ? 0 : 100) : percent;
      entry.updated = Date.now();
    }
    cache.set(key, entry);
    try {
      if (!entry.favorite && !entry.progress) localStorage.removeItem(prefix + key);
      else localStorage.setItem(prefix + key, JSON.stringify(entry));
      temporary.delete(key);
      if (!temporary.size) notice.hidden = true;
    } catch {
      temporary.add(key);
      warn();
    }
    render();
  }

  function state(entry) {
    return entry.progress === 100 ? 'done' : entry.progress ? 'active' : 'unseen';
  }

  const controls = document.createElement('template');
  controls.innerHTML = `
    <button type="button" data-action="done" aria-pressed="false">
      <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8.4"/><path d="m6 10 3 3 5-6"/></svg>
      <span>标为已看</span></button>
    <button type="button" data-action="favorite" aria-pressed="false">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.5 12.6 7l6 .8-4.4 4.3 1 6L10 15.2l-5.3 2.9 1-6-4.4-4.3 6-.8Z"/></svg>
      <span>收藏</span></button>
    <button type="button" data-action="progress" aria-haspopup="dialog">进度 0%</button>`;

  const dialog = document.createElement('dialog');
  dialog.className = 'watch-dialog';
  dialog.setAttribute('aria-labelledby', 'watch-title');
  dialog.innerHTML = `
    <form>
      <p class="label">观影进度</p><h2 id="watch-title"></h2>
      <div class="watch-position"><label for="watch-value">已观看</label>
        <input id="watch-value" type="number" inputmode="numeric" min="0" max="100" step="1" required> %
      </div>
      <input id="watch-range" aria-label="观影进度百分比" type="range" min="0" max="100" step="1">
      <p>0% 为未观看，100% 为已观看。</p>
      <div class="watch-dialog-buttons"><button type="button">取消</button><button type="submit">保存进度</button></div>
    </form>`;
  const number = dialog.querySelector('#watch-value');
  const slider = dialog.querySelector('#watch-range');
  slider.addEventListener('input', () => { number.value = slider.value; });
  number.addEventListener('input', () => { if (number.validity.valid) slider.value = number.value; });
  dialog.querySelector('[type=button]').addEventListener('click', () => dialog.close());
  dialog.querySelector('form').addEventListener('submit', event => {
    event.preventDefault();
    dialog.close();
    edit(dialog.dataset.key, 'progress', number.valueAsNumber);
  });
  if (panels.length) document.body.append(dialog);

  function openDialog(group) {
    dialog.dataset.key = group.dataset.watch;
    dialog.querySelector('h2').textContent = group.dataset.title;
    number.value = slider.value = get(group.dataset.watch).progress;
    dialog.showModal();
  }

  for (const group of panels) {
    const buttons = controls.content.cloneNode(true);
    group.append(group.hasAttribute('data-star-only') ? buttons.querySelector('[data-action=favorite]') : buttons);
    if (group.classList.contains('watch-detail')) {
      const link = document.createElement('a');
      link.href = '/tas/watch/';
      link.textContent = '我的观影';
      group.append(link);
    }
    group.addEventListener('click', event => {
      const button = event.target.closest('button[data-action]');
      if (!button) return;
      if (button.dataset.action === 'progress') openDialog(group);
      else edit(group.dataset.watch, button.dataset.action);
    });
    group.hidden = false;
  }

  function renderPanel(group) {
    const entry = get(group.dataset.watch);
    const done = entry.progress === 100;
    const checked = group.querySelector('[data-action=done]');
    const favorite = group.querySelector('[data-action=favorite]');
    const progress = group.querySelector('[data-action=progress]');
    favorite.setAttribute('aria-pressed', String(entry.favorite));
    favorite.querySelector('span').textContent = entry.favorite ? '已收藏' : '收藏';
    if (group.hasAttribute('data-star-only')) return;
    checked.setAttribute('aria-pressed', String(done));
    checked.querySelector('span').textContent = done ? '已观看' : '标为已看';
    progress.textContent = '进度 ' + entry.progress + '%';
    progress.style.setProperty('--seen', entry.progress + '%');
    const episode = group.closest('[data-episode]');
    if (episode) episode.dataset.watchStates = state(entry) + (entry.favorite ? ' favorites' : '');
  }

  const rows = [...document.querySelectorAll('[data-library-row]')].map(row =>
    ({row, series: row.dataset.libraryRow, key: row.querySelector('[data-watch]').dataset.watch}));
  const seriesButtons = [...document.querySelectorAll('[data-library-group]')];
  const statusButtons = [...document.querySelectorAll('[data-library-status]')];
  let series = '', view = 'all';
  if (library) {
    const params = new URLSearchParams(location.search);
    const initial = rows.some(({key}) => state(get(key)) === 'active') ? 'active'
      : rows.some(({key}) => get(key).favorite) ? 'favorites' : 'all';
    series = seriesButtons.find(b => b.dataset.libraryGroup === params.get('series'))?.dataset.libraryGroup || '';
    view = statusButtons.find(b => b.dataset.libraryStatus === params.get('view'))?.dataset.libraryStatus || initial;
    library.addEventListener('click', event => {
      const filter = event.target.closest('[data-library-status], [data-library-group]');
      if (!filter) return;
      series = filter.dataset.libraryGroup ?? series;
      view = filter.dataset.libraryStatus ?? view;
      const url = new URL(location.href);
      if (series) url.searchParams.set('series', series);
      else url.searchParams.delete('series');
      url.searchParams.set('view', view);
      history.replaceState(history.state, '', url);
      renderLibrary();
    });
    library.hidden = false;
  }

  function renderLibrary() {
    const counts = {all: 0, active: 0, unseen: 0, done: 0, favorites: 0};
    let latest;
    for (const item of rows) {
      const entry = get(item.key);
      const matches = !series || series === item.series;
      const status = state(entry);
      if (matches) {
        counts.all++;
        counts[status]++;
        if (entry.favorite) counts.favorites++;
        if (status === 'active' && (!latest || entry.updated > get(latest.key).updated)) latest = item;
      }
      item.row.hidden = !matches || !(view === 'all' || view === status || (view === 'favorites' && entry.favorite));
    }
    const resume = document.querySelector('#watch-resume');
    resume.hidden = !latest;
    if (latest) {
      resume.href = latest.row.querySelector('a').href;
      const title = latest.row.querySelector('[data-watch]').dataset.title;
      resume.textContent = `上次看到　《${title}》 · ${get(latest.key).progress}%　→`;
    }
    seriesButtons.forEach(button => button.setAttribute('aria-pressed', String(series === button.dataset.libraryGroup)));
    statusButtons.forEach(button => {
      const tab = button.dataset.libraryStatus;
      button.setAttribute('aria-pressed', String(view === tab));
      button.querySelector('span').textContent = counts[tab];
    });
    const empty = {active: '暂时没有在看的作品。用「进度」记下看到哪里。', done: '还没有标为已观看的作品。',
      favorites: '收藏夹里还没有作品。选择「收藏」即可加入。', unseen: '这一组作品都已经看过或正在看。'};
    document.querySelector('#watch-result').textContent = (series || '全部作品') + ' · ' +
      (counts[view] ? `显示 ${counts[view]} 条` : empty[view]);
  }

  function render() {
    panels.forEach(renderPanel);
    for (const {node, keys} of meters) {
      const done = keys.filter(key => get(key).progress === 100).length;
      node.querySelector('span').textContent = `${done} / ${keys.length} ${node.dataset.unit}`;
      node.querySelector('progress').value = done;
      node.hidden = false;
    }
    if (library) renderLibrary();
    if (catalog) {
      catalog.querySelector('.watch-filter').hidden = false;
    }
    document.dispatchEvent(new Event('watch:updated'));
  }

  function sync() {
    for (const key of cache.keys()) if (!temporary.has(key)) cache.delete(key);
    render();
  }
  window.addEventListener('storage', event => {
    if (!event.key || event.key.startsWith(prefix)) sync();
  });
  window.addEventListener('pageshow', event => { if (event.persisted) sync(); });
  render();
})();
