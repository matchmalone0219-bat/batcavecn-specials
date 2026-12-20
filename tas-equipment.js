(() => {
  const root = document.querySelector('#gear-index');
  if (!root) return;
  const groups = [...root.querySelectorAll('[data-group]')];
  const views = root.querySelectorAll('[data-view]');
  const field = root.querySelector('input');
  const member = root.querySelector('select');
  const grid = root.querySelector('.gear-grid');
  const reel = root.querySelector('.gear-reel');
  const empty = root.querySelector('#gear-empty');
  const normalize = value => value.toLowerCase().replace(/[\s·《》'’:\-]/g, '');
  const items = new Map([...grid.children].map(card => [
    card.dataset.gear, {card, terms: normalize(card.dataset.terms)}
  ]));
  const scenes = [...reel.children].map(row => ({
    row, terms: normalize(row.dataset.scene), links: [...row.querySelectorAll('[data-gear]')].map(link => ({
      link, item: items.get(link.dataset.gear), members: link.dataset.members.split(' '),
      names: normalize(link.dataset.names)
    }))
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
      for (const {link, item, members, names} of scene.links) {
        const match = (!group || group === item.card.dataset.kind)
          && (!member.value || members.includes(member.value))
          && query.every(term => item.terms.includes(term) || names.includes(term) || scene.terms.includes(term));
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
    for (const [key, value] of [['group', group], ['member', member.value], ['q', field.value.trim()], ['view', view === 'episodes' ? view : '']]) {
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
    member.value = params.get('member') || '';
    if (member.selectedIndex < 0) member.value = '';
    refreshArchiveSelects(root);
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
  member.addEventListener('change', update);
  field.addEventListener('input', update);
  empty.querySelector('button').addEventListener('click', () => {
    group = member.value = field.value = '';
    refreshArchiveSelects(root);
    update();
    field.focus();
  });
  window.addEventListener('pageshow', restore);
  restore();
  for (const tools of root.querySelectorAll('.atlas-tools')) tools.hidden = false;
})();
// The illustrated cave and the searchable catalogue share the same dossiers.
(() => {
  const storageKey = 'dark-deco.equipment.opened.v1';
  const seen = new Set();
  function read() {
    try {
      const values = JSON.parse(localStorage.getItem(storageKey));
      if (Array.isArray(values)) values.forEach(value => seen.add(value));
    } catch { /* Reading remains available without storage. */ }
  }
  function remember(slug) {
    read();
    if (seen.has(slug)) return;
    seen.add(slug);
    try { localStorage.setItem(storageKey, JSON.stringify([...seen])); } catch { /* Keep session progress. */ }
  }
  const page = document.querySelector('[data-dossier]');
  if (page) remember(page.dataset.dossier);
  const cave = document.querySelector('#gear-cave');
  if (!cave) return;
  const find = selector => cave.querySelector(selector);
  const all = selector => [...cave.querySelectorAll(selector)];
  const stage = find('#cave-stage');
  const map = find('.cave-map');
  const pan = find('.cave-pan');
  const zoom = find('.cave-zoom');
  const mode = find('.cave-mode');
  const reader = find('.cave-reader');
  const back = find('.cave-back');
  const pins = all('.cave-pin');
  const tabs = all('.cave-tabs button');
  const shelves = all('[data-shelf]');
  const picks = all('[data-pick]');
  const catalogue = document.querySelectorAll('.gear-card');
  const files = new Map(all('[data-file]').map(file => [file.dataset.file, file]));
  const stations = new Map(shelves.map(shelf => [shelf.dataset.shelf, [...shelf.querySelectorAll('button')]]));
  let current, frame = 0, opener;
  const position = (index, length) => [index + 1, length].map(n => String(n).padStart(2, '0')).join(' / ');

  function progress() {
    const total = picks.filter(pick => seen.has(pick.dataset.pick)).length;
    find('.cave-progress').textContent = '已调阅 ' + total + ' / ' + picks.length;
    catalogue.forEach(card => card.classList.toggle('viewed', seen.has(card.dataset.gear)));
    picks.forEach(pick => pick.classList.toggle('viewed', seen.has(pick.dataset.pick)));
    for (const tab of tabs) {
      const group = stations.get(tab.dataset.zone);
      const count = group.filter(pick => seen.has(pick.dataset.pick)).length;
      tab.querySelector('small').textContent = count + ' / ' + group.length;
      tab.style.setProperty('--read', (count * 100 / group.length) + '%');
    }
  }

  function showFrame(index) {
    const plates = [...current.querySelectorAll('figure')];
    frame = (index + plates.length) % plates.length;
    plates.forEach((plate, i) => plate.classList.toggle('projected', i === frame));
    find('.cave-controls span').textContent = position(frame, plates.length);
  }

  function syncUrl() {
    const url = new URL(location.href);
    url.searchParams.delete('inspect');
    url.searchParams.delete('catalog');
    if (stage.hidden) url.searchParams.set('catalog', '1');
    else if (current) url.searchParams.set('inspect', current.dataset.file);
    history.replaceState(history.state, '', url);
  }

  function inspect(slug, fromUrl = false) {
    const leavingFile = current?.contains(document.activeElement);
    if (current) current.hidden = true;
    current = files.get(slug);
    reader.hidden = !current;
    map.hidden = !!current;
    const zone = current?.dataset.station;
    tabs.forEach(tab => tab.setAttribute('aria-pressed', String(tab.dataset.zone === zone)));
    if (current) {
      current.hidden = false;
      const group = stations.get(zone);
      shelves.forEach(shelf => shelf.hidden = shelf.dataset.shelf !== zone);
      const selected = group.findIndex(pick => pick.dataset.pick === slug);
      group.forEach((pick, i) => pick.setAttribute('aria-pressed', String(i === selected)));
      find('.cave-top span').textContent = group[selected].textContent + '　' + position(selected, group.length);
      const shelf = group[selected].parentElement;
      shelf.scrollLeft = group[selected].offsetLeft - (shelf.clientWidth - group[selected].offsetWidth) / 2;
      showFrame(0);
      if (leavingFile) group[selected].focus({preventScroll: true});
      remember(slug);
      progress();
    }
    if (!fromUrl) syncUrl();
  }

  function step(amount) {
    const group = stations.get(current.dataset.station);
    const index = group.findIndex(pick => pick.dataset.pick === current.dataset.file);
    inspect(group[(index + amount + group.length) % group.length].dataset.pick);
  }

  function overview() {
    const pin = pins.find(button => button.dataset.zone === current.dataset.station);
    inspect(null);
    center(pin);
    (opener || pin).focus({preventScroll: true});
  }

  function center(pin) {
    pan.scrollLeft = pin.offsetLeft - pan.clientWidth / 2;
  }

  function lock(pin) {
    for (const button of [...tabs, ...pins]) button.classList.toggle('locked', button.dataset.zone === pin?.dataset.zone);
  }

  for (const button of [...pins, ...tabs]) {
    button.addEventListener('pointerenter', () => lock(button));
    button.addEventListener('pointerleave', () => lock(null));
    button.addEventListener('focus', () => {
      lock(button);
      if (button.matches('.cave-pin:focus-visible')) center(button);
    });
    button.addEventListener('click', () => {
      lock(null);
      opener = button;
      const group = stations.get(button.dataset.zone);
      inspect(group[0].dataset.pick);
      back.focus({preventScroll: true});
      if (stage.getBoundingClientRect().top < 0) stage.scrollIntoView({block: 'start'});
    });
  }
  for (const pick of picks) pick.addEventListener('click', () => inspect(pick.dataset.pick));
  for (const button of all('[data-step]')) button.addEventListener('click', () => step(Number(button.dataset.step)));
  for (const button of all('[data-frame]')) button.addEventListener('click', () => showFrame(frame + Number(button.dataset.frame)));
  back.addEventListener('click', overview);

  // A short click selects an object. Capture a drag only after it moves off the spot.
  let drag;
  pan.addEventListener('pointerdown', event => {
    if (event.pointerType === 'mouse' && !event.button)
      drag = {start: event.clientX, left: pan.scrollLeft};
  });
  pan.addEventListener('pointermove', event => {
    if (!drag || !(event.buttons & 1) || event.pointerType !== 'mouse') return;
    const distance = event.clientX - drag.start;
    if (!pan.hasPointerCapture(event.pointerId) && Math.abs(distance) > 5)
      pan.setPointerCapture(event.pointerId);
    if (pan.hasPointerCapture(event.pointerId)) pan.scrollLeft = drag.left - distance;
  });
  const endDrag = () => { drag = null; };
  pan.addEventListener('pointerup', endDrag);
  pan.addEventListener('pointercancel', endDrag);

  // Preserve native vertical scrolling and pinch zoom on the film plates.
  let swipe;
  reader.addEventListener('touchstart', event => {
    swipe = event.touches.length === 1 && event.target.closest('.projected img') ? event.touches[0] : null;
  }, {passive: true});
  reader.addEventListener('touchend', event => {
    if (!swipe || !current) return;
    const end = event.changedTouches[0];
    const dx = end.clientX - swipe.clientX;
    if (Math.abs(dx) > 44 && Math.abs(dx) > 2 * Math.abs(end.clientY - swipe.clientY)) {
      if (event.cancelable) event.preventDefault();
      showFrame(dx < 0 ? 1 : -1);
    }
    swipe = null;
  }, {passive: false});
  reader.addEventListener('touchcancel', () => { swipe = null; });
  zoom.addEventListener('click', () => {
    const middle = (pan.scrollLeft + pan.clientWidth / 2) / pan.scrollWidth;
    const large = pan.classList.toggle('enlarged');
    zoom.setAttribute('aria-pressed', String(large));
    zoom.textContent = large ? '缩小 ⊖' : '放大 ⊕';
    pan.scrollLeft = middle * pan.scrollWidth - pan.clientWidth / 2;
  });

  function fold(collapsed) {
    stage.hidden = collapsed;
    mode.textContent = collapsed ? '展开蝙蝠洞 ↓' : '装备目录 ↓';
    mode.setAttribute('aria-expanded', String(!collapsed));
  }
  mode.addEventListener('click', () => {
    fold(!stage.hidden);
    syncUrl();
  });
  cave.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey || stage.hidden) return;
    const delta = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -1, ArrowDown: 1}[event.key];
    if (event.key === 'Escape' && current) overview();
    else if (!delta) return;
    else if (current) {
      if (event.key === 'ArrowUp' || event.key === 'ArrowDown') showFrame(frame + delta);
      else {
        step(delta);
        if (event.target.closest('[data-pick]')) find('[data-pick][aria-pressed=true]').focus({preventScroll: true});
      }
    } else {
      const at = pins.findIndex(pin => pin.dataset.zone === event.target.dataset.zone);
      pins[(at + delta + pins.length) % pins.length].focus({preventScroll: true});
    }
    event.preventDefault();
  });

  function restore() {
    read();
    progress();
    const params = new URLSearchParams(location.search);
    const slug = params.get('inspect');
    fold(!files.has(slug) && ['catalog', 'group', 'member', 'q', 'view'].some(key => params.has(key)));
    inspect(slug, true);
  }
  cave.hidden = false;
  restore();
  window.addEventListener('pageshow', restore);
  window.addEventListener('storage', () => { read(); progress(); });
})();
