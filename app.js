const make = (tag, text, className) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
};

function refreshArchiveSelects(root) {
  root.querySelectorAll('select').forEach(select => select.dispatchEvent(new Event('archive:select-sync')));
}

function archiveSelects() {
  if (!document.body.matches('.arkham,.tas')) return;
  const selects = [...document.querySelectorAll('main select:not([data-archive-select])')];
  if (!selects.length) return;
  const lifecycle = new AbortController();
  const events = {signal: lifecycle.signal};
  selects.forEach((select, index) => {
    select.dataset.archiveSelect = 'true';
    const label = select.labels?.[0];
    const labelCopy = label?.cloneNode(true);
    labelCopy?.querySelectorAll('select,svg').forEach(node => node.remove());
    const name = select.getAttribute('aria-label') || labelCopy?.textContent.trim() || '筛选';
    const field = make('div', undefined, 'archive-select');
    const trigger = make('button', undefined, 'archive-select-trigger');
    const menu = make('div', undefined, 'archive-select-menu');
    const id = 'archive-select-' + (select.id || index);
    trigger.type = 'button'; trigger.id = id;
    trigger.setAttribute('role', 'combobox');
    trigger.setAttribute('aria-haspopup', 'listbox');
    trigger.setAttribute('aria-controls', id + '-options');
    trigger.setAttribute('aria-expanded', 'false');
    menu.id = id + '-options'; menu.hidden = true;
    menu.setAttribute('role', 'listbox'); menu.setAttribute('aria-label', name);
    select.before(field); field.append(trigger, menu);
    if (label) {
      label.htmlFor = id;
      if (label.contains(select)) label.after(select);
    }
    select.hidden = true;
    let choices = [], active = 0, typed = '', typedAt = 0;
    const opened = () => !menu.hidden;
    function close() {
      menu.hidden = true;
      trigger.setAttribute('aria-expanded', 'false');
      trigger.removeAttribute('aria-activedescendant');
    }
    function highlight(at) {
      active = at;
      [...menu.children].forEach((node, i) => node.classList.toggle('is-active', i === active));
      if (opened() && menu.children[active]) {
        trigger.setAttribute('aria-activedescendant', menu.children[active].id);
        menu.children[active].scrollIntoView({block: 'nearest'});
      }
    }
    function sync() {
      choices = [...select.options].filter(option => !option.hidden && !option.disabled && !option.parentElement.disabled);
      trigger.textContent = select.selectedOptions[0]?.textContent || '';
      trigger.setAttribute('aria-label', name + '：' + trigger.textContent);
      trigger.disabled = select.disabled || choices.length < 2;
      menu.replaceChildren(...choices.map((option, i) => {
        const node = make('div', option.textContent, 'archive-select-option');
        node.id = id + '-option-' + i;
        node.setAttribute('role', 'option');
        node.setAttribute('aria-selected', String(option.selected));
        node.dataset.option = String(i);
        return node;
      }));
      if (trigger.disabled) close();
      highlight(Math.max(0, choices.findIndex(option => option.selected)));
    }
    function open() {
      sync();
      if (trigger.disabled) return;
      const rect = trigger.getBoundingClientRect();
      const width = Math.min(Math.max(rect.width, 240), innerWidth - 24);
      menu.style.width = width + 'px';
      menu.style.left = Math.max(12, Math.min(rect.left, innerWidth - width - 12)) - rect.left + 'px';
      const below = innerHeight - rect.bottom - 12;
      const above = rect.top - 12;
      const up = below < 220 && above > below;
      field.classList.toggle('opens-up', up);
      menu.style.maxHeight = Math.max(44, Math.min(320, up ? above : below)) + 'px';
      menu.hidden = false; trigger.setAttribute('aria-expanded', 'true');
      highlight(active);
    }
    function choose(at) {
      const option = choices[at];
      if (!option) return;
      const changed = select.value !== option.value;
      select.value = option.value; close(); sync();
      if (changed) {
        select.dispatchEvent(new Event('input', {bubbles: true}));
        select.dispatchEvent(new Event('change', {bubbles: true}));
      }
    }
    trigger.addEventListener('click', () => opened() ? close() : open());
    trigger.addEventListener('keydown', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.isComposing) return;
      if (event.key === 'Tab') { close(); return; }
      if (event.key === 'Escape' && opened()) {
        event.preventDefault(); event.stopPropagation(); close(); return;
      }
      if (['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(event.key)) {
        event.preventDefault(); event.stopPropagation();
        const wasOpen = opened(); if (!wasOpen) open();
        if (event.key === 'Home') highlight(0);
        else if (event.key === 'End') highlight(choices.length - 1);
        else if (wasOpen) highlight(Math.max(0, Math.min(choices.length - 1, active + (event.key === 'ArrowDown' ? 1 : -1))));
      } else if ((event.key === 'Enter' || event.key === ' ') && opened()) {
        event.preventDefault(); event.stopPropagation(); choose(active);
      } else if (event.key.length === 1 && event.key !== ' ') {
        event.preventDefault();
        typed = Date.now() - typedAt > 700 ? event.key : typed + event.key; typedAt = Date.now();
        if (!opened()) open();
        const at = choices.findIndex(option => option.textContent.toLocaleLowerCase().startsWith(typed.toLocaleLowerCase()));
        if (at >= 0) highlight(at);
      }
    });
    menu.addEventListener('pointerdown', event => event.preventDefault());
    menu.addEventListener('click', event => {
      const option = event.target.closest('[data-option]');
      if (option) { event.preventDefault(); choose(Number(option.dataset.option)); }
    });
    menu.addEventListener('pointermove', event => {
      const option = event.target.closest('[data-option]');
      if (option) highlight(Number(option.dataset.option));
    });
    select.addEventListener('change', sync);
    select.addEventListener('archive:select-sync', sync);
    select.form?.addEventListener('reset', () => setTimeout(() => { close(); sync(); }, 0), events);
    document.addEventListener('pointerdown', event => { if (!field.contains(event.target)) close(); }, events);
    document.addEventListener('focusin', event => { if (!field.contains(event.target)) close(); }, events);
    window.addEventListener('resize', close, events);
    window.addEventListener('pagehide', close, events);
    const observer = new MutationObserver(sync);
    observer.observe(select, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['hidden', 'disabled', 'selected']});
    lifecycle.signal.addEventListener('abort', () => observer.disconnect(), {once: true});
    sync();
  });
  document.addEventListener('arkham:page', () => { if (!selects.some(select => select.isConnected)) lifecycle.abort(); }, events);
}

async function searchPage() {
  const form = document.querySelector("#search-form");
  if (!form) return;
  const results = document.querySelector("#search-results");
  const count = document.querySelector("#search-count");
  try {
    const response = await fetch("/content/search.json");
    if (!response.ok) throw new Error("index");
    const index = await response.json();
    const query = document.querySelector("#query");
    const scope = document.querySelector("#scope");
    const params = new URLSearchParams(location.search);
    query.value = params.get("q") || "";
    const arkhamOnly = document.body.classList.contains("arkham");
    const site = arkhamOnly ? "arkham" : document.body.classList.contains("tas") ? "tas" : "";
    if (site) scope.value = site;
    const render = () => {
      const terms = query.value.trim().toLocaleLowerCase().split(/\s+/u).filter(Boolean);
      results.replaceChildren();
      if (!terms.length) { count.textContent = "输入作品、角色或事件关键词开始检索。"; return; }
      const found = index.filter(item =>
        (site ? [site, "shared"].includes(item.site) : (scope.value === "all" || item.site === scope.value || item.site === "shared")) &&
        (!site || !item.scopedUrls || item.scopedUrls[site]) &&
        terms.every(term => [item.title, item.original, item.summary, ...item.tags].join(" ").toLocaleLowerCase().includes(term))
      );
      count.textContent = found.length ? `找到 ${found.length} 条相关记录 · 点击可直接查看。` : "未找到匹配记录，可尝试更换关键词。";
      for (const item of found) {
        const card = make("a", undefined, "route-card");
        const scopedConroy = { arkham: "/?route=arkham#kevin-conroy", tas: "/?route=tas#kevin-conroy" }[site];
        card.href = item.scopedUrls?.[site] || (scopedConroy && item.url === "/#kevin-conroy" ? scopedConroy : item.url);
        card.append(make("p", `${item.site === "arkham" ? "PROTOCOL ARKHAM" : item.site === "tas" ? "DARK DECO" : "两站共同档案"} / ${item.status}`, "label"), make("h3", item.title), make("p", item.original), make("p", item.summary));
        results.append(card);
      }
    };
    form.addEventListener("submit", event => {
      event.preventDefault();
      const params = new URLSearchParams({q: query.value.trim(), scope: scope.value});
      history.replaceState(null, "", `?${params}`);
      render();
    });
    scope.addEventListener("change", render);
    query.addEventListener("input", render);
    render();
  } catch {
    count.textContent = "搜索目录读取失败，请刷新后重试。";
  }
}

async function editorPage() {
  const form = document.querySelector("#editor-form");
  if (!form) return;
  const status = document.querySelector("#editor-status");
  const entrySelect = document.querySelector("#entry");
  const fieldSelect = document.querySelector("#field");
  const text = document.querySelector("#text");
  const preview = document.querySelector("#text-preview");
  const link = document.querySelector("#preview-link");
  let payload, original = "", dirty = false;
  const selectedEntry = () => payload.entries[Number(entrySelect.value)];
  const selectedField = () => selectedEntry().fields[Number(fieldSelect.value)];
  const readValue = path => path.reduce((current, part) => current[part], payload.content);
  const displayText = () => {
    preview.textContent = text.value;
    dirty = text.value !== original;
  };
  const loadField = () => {
    original = readValue(selectedField().path);
    text.value = original;
    displayText();
  };
  const loadEntry = () => {
    fieldSelect.replaceChildren();
    selectedEntry().fields.forEach((field, i) => {
      const option = make("option", field.label);
      option.value = String(i);
      fieldSelect.append(option);
    });
    link.href = selectedEntry().url;
    loadField();
  };
  const refresh = async () => {
    const response = await fetch("/api/editor", {cache:"no-store"});
    if (!response.ok) throw new Error("editor");
    payload = await response.json();
  };
  try {
    await refresh();
    payload.entries.forEach((entry, i) => {
      const option = make("option", entry.label);
      option.value = String(i);
      entrySelect.append(option);
    });
    loadEntry();
    status.textContent = "本地编辑已就绪。保存后重新打开页面即可看到持久化结果。";
    let selectedEntryValue = entrySelect.value, selectedFieldValue = fieldSelect.value;
    entrySelect.addEventListener("change", () => {
      if (dirty && !window.confirm("当前文字尚未保存。放弃修改并切换条目？")) {
        entrySelect.value = selectedEntryValue;
        return;
      }
      selectedEntryValue = entrySelect.value;
      loadEntry();
      selectedFieldValue = fieldSelect.value;
    });
    fieldSelect.addEventListener("change", () => {
      if (dirty && !window.confirm("当前文字尚未保存。放弃修改并切换字段？")) {
        fieldSelect.value = selectedFieldValue;
        return;
      }
      selectedFieldValue = fieldSelect.value;
      loadField();
    });
    text.addEventListener("input", displayText);
    document.querySelector("#reset-text").addEventListener("click", loadField);
    window.addEventListener("beforeunload", event => {if (dirty) {event.preventDefault(); event.returnValue = "";}});
    form.addEventListener("submit", async event => {
      event.preventDefault();
      const button = form.querySelector('button[type="submit"]');
      button.disabled = true;
      status.textContent = "正在保存并更新页面…";
      try {
        const response = await fetch("/api/editor", {
          method:"POST", headers:{"Content-Type":"application/json","X-Editor-Token":payload.token},
          body:JSON.stringify({version:payload.version, path:selectedField().path, value:text.value})
        });
        const saved = await response.json();
        if (!response.ok) throw new Error(saved.error || "保存失败");
        await refresh();
        loadField();
        status.textContent = `已保存。自动备份：${saved.backup}。页面文案已更新，样式保持独立。`;
      } catch(error) {
        status.textContent = error.message;
      } finally {button.disabled = false;}
    });
  } catch {
    form.hidden = true;
    status.textContent = "文案编辑需要本地编辑服务；静态预览仍可阅读，不能在这里保存。";
  }
}

// Wide screens: the hovered or focused episode appears as a ticket beside the programme.
function episodePreview() {
  const panel = document.querySelector('[data-episode-preview]');
  if (!panel) return;
  const wide = window.matchMedia('(min-width: 1100px)');
  const rows = [...document.querySelectorAll('[data-episode]')];
  let current = null;
  function show(row) {
    if (!row || row === current) return;
    current = row;
    rows.forEach(other => other.classList.toggle('is-previewed', other === row));
    const link = row.querySelector('a.episode-row-link');
    const ticket = document.createElement(link ? 'a' : 'div');
    ticket.className = 'preview-ticket';
    if (link) ticket.href = link.href;
    const screen = document.createElement('div');
    screen.className = 'preview-screen';
    if (row.dataset.card) {
      const image = document.createElement('img');
      image.src = row.dataset.card;
      image.alt = '';
      screen.append(image);
    } else {
      const number = document.createElement('strong');
      number.textContent = row.querySelector('.label').textContent;
      screen.append(number);
    }
    const body = document.createElement('div');
    body.className = 'preview-body';
    const label = document.createElement('p');
    label.className = 'preview-number';
    label.textContent = `No. ${row.querySelector('.label').textContent} · ${row.dataset.series}`;
    const copy = row.querySelector('.label').parentElement.querySelector(':scope > div');
    body.append(label, ...[...copy.children].map(node => node.cloneNode(true)));
    if (link) {
      const cue = document.createElement('p');
      cue.className = 'preview-cue';
      cue.textContent = '分集导读';
      body.append(cue);
    }
    ticket.append(screen, body);
    panel.replaceChildren(ticket);
  }
  function firstVisible() {
    return rows.find(row => !row.hidden && row.dataset.guided === 'true' && row.offsetParent) || rows.find(row => !row.hidden && row.offsetParent);
  }
  function sync() {
    panel.hidden = !wide.matches;
    rows.filter(row => row.dataset.guided !== 'true').forEach(row => { row.tabIndex = wide.matches ? 0 : -1; });
    if (!wide.matches) return;
    if (!current || current.hidden || !current.offsetParent) { current = null; show(firstVisible()); }
  }
  rows.forEach(row => {
    row.addEventListener('pointerenter', () => wide.matches && show(row));
    row.addEventListener('focusin', () => wide.matches && show(row));
  });
  document.addEventListener('episodes:filtered', () => {
    if (current && current.hidden) current = null;
    sync();
    if (!current) panel.replaceChildren();
  });
  wide.addEventListener('change', sync);
  sync();
}

function characterDirectory() {
  const form = document.querySelector('#role-filter');
  if (!form) return;
  const query = form.querySelector('#role-query');
  const buttons = [...form.querySelectorAll('[data-group]')];
  const normalise = value => value.normalize('NFKC').toLowerCase().replace(/[\s·.・’'\-]/g, '');
  const cards = [...document.querySelectorAll('.bill-cover[data-category]')].map(card =>
    ({card, terms: normalise(card.dataset.terms)}));
  const status = document.querySelector('#role-count');
  const url = new URL(location.href);
  let category = buttons.find(button => button.dataset.group === url.searchParams.get('group'))?.dataset.group || '';
  query.value = url.searchParams.get('q') || '';
  function update() {
    const words = query.value.split(/\s+/).map(normalise).filter(Boolean);
    let count = 0;
    for (const {card, terms} of cards) {
      card.hidden = (category && category !== card.dataset.category) || !words.every(word => terms.includes(word));
      if (!card.hidden) count++;
    }
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.group === category)));
    status.textContent = `显示 ${count} / ${cards.length} 组角色`;
    document.querySelector('#role-empty').hidden = count !== 0;
    for (const [key, value] of [['group', category], ['q', query.value.trim()]]) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    if (url.href !== location.href) history.replaceState(history.state, '', url);
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    category = button.dataset.group;
    update();
  }));
  form.addEventListener('submit', event => event.preventDefault());
  query.addEventListener('input', update);
  form.addEventListener('reset', event => {
    event.preventDefault();
    query.value = category = '';
    update();
    query.focus();
  });
  form.hidden = status.hidden = false;
  update();
}

function characterStudies() {
  const nav = document.querySelector('.study-index');
  if (!nav) return;
  const panels = [...document.querySelectorAll('.study-book .study')];
  function show(move) {
    const selected = panels.find(panel => panel.id === location.hash.slice(1)) || panels[0];
    panels.forEach(panel => { panel.hidden = panel !== selected; });
    nav.querySelectorAll('a').forEach(link => {
      if (link.hash.slice(1) === selected.id) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    });
    if (move) {
      selected.focus({preventScroll: true});
      selected.scrollIntoView({block:'start'});
    }
  }
  show(false);
  window.addEventListener('hashchange', () => show(true));
}

function episodeCatalogPage() {
  const form = document.querySelector('#episode-filter');
  if (!form) return;
  const query = form.querySelector('#episode-query');
  const series = form.querySelector('#episode-series');
  const watch = form.querySelector('#episode-watch');
  const credits = [...form.querySelectorAll('[data-credit]')];
  const rows = [...document.querySelectorAll('[data-episode]')];
  const groups = [...document.querySelectorAll('[data-episode-series]')];
  const normalise = value => value.normalize('NFKC').toLocaleLowerCase().trim();
  function filter() {
    const words = normalise(query.value).split(/\s+/).filter(Boolean);
    let count = 0;
    rows.forEach(row => {
      const matches = (series.value === 'all' || row.dataset.series === series.value) &&
        (!watch || watch.value === 'all' || row.dataset.watchStates?.split(' ').includes(watch.value)) &&
        credits.every(select => select.value === 'all' || (row.dataset[select.dataset.credit] || '').split('|').includes(select.value)) &&
        words.every(word => normalise(row.dataset.query).includes(word));
      row.hidden = !matches;
      if (matches) count++;
    });
    document.querySelectorAll('[data-episode-run]').forEach(run => { run.hidden = !run.querySelector('[data-episode]:not([hidden])'); });
    groups.forEach(group => { group.hidden = !group.querySelector('[data-episode]:not([hidden])'); });
    form.dispatchEvent(new CustomEvent('episodes:filtered', {bubbles: true}));
    document.querySelector('#episode-count').textContent = `显示 ${count} / ${rows.length} 集`;
    document.querySelector('#episode-empty').hidden = count > 0;
    refreshArchiveSelects(form);
  }
  form.hidden = false;
  form.addEventListener('submit', event => event.preventDefault());
  document.addEventListener('watch:updated', filter);
  form.addEventListener('input', filter);
  form.addEventListener('change', filter);
  form.addEventListener('reset', () => setTimeout(filter, 0));
  document.querySelectorAll('.episode-series-links a').forEach(link => {
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      query.value = '';
      credits.forEach(select => { select.value = 'all'; });
      if (watch) watch.value = 'all';
      series.value = link.hash.slice(1).toUpperCase();
      filter();
    });
  });
  filter();
}

function clueZonePage() {
  const zones = document.querySelector('.clue-zones');
  if (!zones || zones.closest('[data-clue-workspace], [data-riddler-workspace]')) return;
  const gameButtons = [...zones.querySelectorAll('[data-zone-game]')];
  const boards = [...zones.querySelectorAll('[data-zone-board]')];
  const tiles = [...zones.querySelectorAll('[data-zone]')];
  const groups = [...document.querySelectorAll('[data-zone-group]')];
  const status = zones.querySelector('.clue-zone-status');
  const reset = zones.querySelector('.clue-zone-reset');
  let game = 'all';
  let zone = null;
  function render() {
    gameButtons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.zoneGame === game)));
    boards.forEach(board => { board.hidden = game !== 'all' && board.dataset.zoneBoard !== game; });
    tiles.forEach(tile => tile.setAttribute('aria-current', String(tile.dataset.zone === zone)));
    let shown = 0;
    groups.forEach(group => {
      const visible = zone ? group.id === zone : game === 'all' || group.dataset.zoneGroup === game;
      group.hidden = !visible;
      if (visible) shown += group.querySelectorAll('article').length;
    });
    const tile = tiles.find(item => item.dataset.zone === zone);
    status.textContent = zone ? `${tile.querySelector('strong').textContent} · ${shown} 处场景` : `显示 ${shown} 处场景`;
    reset.hidden = !zone && game === 'all';
    document.querySelector('.clue-browser')?.dispatchEvent(new Event('browse:refresh'));
  }
  gameButtons.forEach(button => button.addEventListener('click', () => { game = button.dataset.zoneGame; zone = null; render(); }));
  tiles.forEach(tile => tile.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    zone = zone === tile.dataset.zone ? null : tile.dataset.zone;
    render();
    if (zone) document.getElementById(zone).scrollIntoView({ block: 'start' });
  }));
  reset.addEventListener('click', () => { game = 'all'; zone = null; render(); });
  zones.querySelector('.clue-zone-games').hidden = false;
  status.hidden = false;
  const initial = tiles.find(tile => `#${tile.dataset.zone}` === location.hash);
  if (initial) zone = initial.dataset.zone;
  render();
}

const protocolRecord = (() => {
  const KEY = 'protocol-arkham-record-v1';
  const strings = value => Array.isArray(value) ? value.filter(item => typeof item === 'string') : [];
  function storage() { try { return window.localStorage; } catch { return null; } }
  function read() {
    try {
      const saved = JSON.parse(storage()?.getItem(KEY) || '{}');
      return { heard: strings(saved.heard), riddles: strings(saved.riddles) };
    } catch { return { heard: [], riddles: [] }; }
  }
  function write(record) { try { storage()?.setItem(KEY, JSON.stringify(record)); } catch {} }
  function add(list, value) {
    const record = read();
    if (!record[list].includes(value)) { record[list].push(value); write(record); }
  }
  return {
    read,
    heard(src) {
      const name = String(src).split('/').pop();
      if (/^(patient|transmission)-[a-z0-9-]+\.m4a$/.test(name)) add('heard', name);
    },
    clear() { try { storage()?.removeItem(KEY); } catch {} window.ArkhamRecent?.clear(); }
  };
})();
window.ProtocolRecord = protocolRecord;

function protocolRecordPanel() {
  const panel = document.querySelector('[data-protocol-record]');
  if (!panel) return;
  const fields = name => panel.querySelectorAll(`[data-record="${name}"]`);
  const total = name => Number(fields(name)[0].dataset.total);
  function render() {
    const record = protocolRecord.read();
    const patients = new Set(record.heard.map(name => name.match(/^patient-(.+)-\d+\.m4a$/)?.[1]).filter(Boolean)).size;
    const transmissions = record.heard.filter(name => name.startsWith('transmission-')).length;
    const values = { patients, transmissions };
    Object.entries(values).forEach(([name, value]) => {
      const all = total(name);
      fields(name).forEach(field => {
        field.textContent = `${field.dataset.recordLabel} ${value} / ${all}`;
        field.closest('li').classList.toggle('is-complete', value === all);
      });
    });
  }
  const reset = panel.querySelector('[data-record-reset]');
  let armed = false;
  reset.addEventListener('click', () => {
    if (!armed) { armed = true; reset.textContent = '再次点击，确认清除'; return; }
    protocolRecord.clear(); armed = false; reset.textContent = '清除本机记录'; render();
  });
  reset.addEventListener('blur', () => { armed = false; reset.textContent = '清除本机记录'; });
  panel.hidden = false;
  panel.classList.add('has-record');
  render();
}

function riddlerArchive() {
  const root = document.querySelector('[data-riddler-workspace]');
  if (!root || root.dataset.riddlerReady) return;
  root.dataset.riddlerReady = 'true';
  const lifecycle = new AbortController();
  const options = {signal: lifecycle.signal};
  const browser = root.querySelector('.clue-browser');
  const list = root.querySelector('.clue-list');
  const items = [...root.querySelectorAll('[data-riddler-item]')];
  const buttons = [...root.querySelectorAll('[data-riddler-game]')];
  const regionSelect = root.querySelector('[data-riddler-region]');
  let region = 'all';
  const detail = root.querySelector('[data-riddler-detail]');
  const back = root.querySelector('[data-riddler-back]');
  const status = root.querySelector('[data-riddler-status]');
  const references = [...root.querySelectorAll('[data-riddler-reference]')];
  const background = [...root.querySelectorAll('[data-riddler-background]')];
  const wide = matchMedia('(min-width: 961px)');
  const key = 'protocol-arkham:riddler-browser:v1';
  let saved = {};
  try { saved = JSON.parse(sessionStorage.getItem(key) || '{}') || {}; } catch {}
  let game = buttons.some(button => button.dataset.riddlerGame === saved.game) ? saved.game : 'all';
  region = [...regionSelect.options].some(option => option.value === saved.region) ? saved.region : 'all';
  let current = null;
  const inGame = item => game === 'all' || item.dataset.games.split(' ').includes(game);
  const matches = item => inGame(item) && (region === 'all' || item.dataset.region === region);
  function save() {
    try { sessionStorage.setItem(key, JSON.stringify({game, region, selected: current?.id, detailOpen: browser.classList.contains('is-detail'), listTop: list.scrollTop, hash: location.hash})); } catch {}
  }
  function select(item, open = false, remember = true) {
    if (!item || item.hidden) return;
    detail.dispatchEvent(new Event('riddler:dispose', {bubbles: true}));
    current = item;
    items.forEach(other => other.setAttribute('aria-current', String(other === item)));
    const copy = document.createElement('div');
    copy.className = 'clue-preview-body';
    copy.append(item.querySelector('.label').cloneNode(true), item.querySelector('h3').cloneNode(true), item.querySelector('[data-detail]').cloneNode(true));
    detail.replaceChildren(copy);
    browser.querySelector('.clue-preview').scrollTop = 0;
    detail.dispatchEvent(new Event('riddler:detail', {bubbles: true}));
    browser.classList.toggle('is-detail', open && !wide.matches);
    if (remember) { history.replaceState(history.state, '', '#' + item.id); save(); }
    if (open && !wide.matches) {
      const heading = detail.querySelector('h3');
      heading.tabIndex = -1; heading.focus({preventScroll: true});
      browser.scrollIntoView({block: 'start'});
    }
  }
  function render(preferred = null, remember = true) {
    items.forEach(item => { item.hidden = !matches(item); });
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.riddlerGame === game)));
    [...regionSelect.options].forEach(option => { option.hidden = option.value !== 'all' && !items.some(item => inGame(item) && item.dataset.region === option.value); });
    regionSelect.value = region;
    refreshArchiveSelects(root);
    status.textContent = `显示 ${items.filter(item => !item.hidden).length} 道原版扫描谜题`;
    references.forEach(item => { item.hidden = true; });
    select(preferred && !preferred.hidden ? preferred : current && !current.hidden ? current : items.find(item => !item.hidden), false, remember);
  }
  function revealHash() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return false; }
    const relocated = root.querySelector('[data-riddler-relocated]');
    if (id === relocated.id) { location.replace(relocated.href); return true; }
    const item = items.find(item => item.id === id);
    if (item) {
      if (!matches(item)) { game = 'all'; region = 'all'; }
      render(item, false); select(item, !wide.matches, false); return true;
    }
    const reference = references.find(item => item.id === id);
    if (reference) {
      references.forEach(other => { other.hidden = other !== reference; });
      reference.scrollIntoView({block: 'start'}); return true;
    }
    const related = background.find(item => item.id === id);
    if (related) {
      let parent = related.parentElement;
      while (parent && parent !== root) {
        if (parent.matches('details') && !parent.classList.contains('spoiler')) parent.open = true;
        parent = parent.parentElement;
      }
      related.scrollIntoView({block: 'start'}); return true;
    }
    return false;
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    game = button.dataset.riddlerGame; region = 'all'; current = null; render(); list.scrollTop = 0;
  }));
  regionSelect.addEventListener('change', () => { region = regionSelect.value; current = null; render(); list.scrollTop = 0; });
  items.forEach(item => {
    item.tabIndex = 0; item.setAttribute('role', 'button');
    item.setAttribute('aria-label', item.querySelector('h3').textContent);
    item.addEventListener('click', event => { if (!event.target.closest('a')) select(item, true); });
    item.addEventListener('keydown', event => {
      if (event.target !== item || event.ctrlKey || event.metaKey || event.altKey) return;
      const shown = items.filter(item => !item.hidden);
      const index = shown.indexOf(item);
      let next;
      if (event.key === 'ArrowDown') next = shown[index + 1];
      if (event.key === 'ArrowUp') next = shown[index - 1];
      if (event.key === 'Home') next = shown[0];
      if (event.key === 'End') next = shown[shown.length - 1];
      if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); select(item, true); }
      if (next) { event.preventDefault(); select(next); next.focus({preventScroll: true}); next.scrollIntoView({block: 'nearest'}); }
    });
  });
  back.addEventListener('click', () => {
    detail.dispatchEvent(new Event('riddler:cancel', {bubbles: true}));
    browser.classList.remove('is-detail'); current?.focus({preventScroll: true}); current?.scrollIntoView({block: 'nearest'}); save();
  });
  root.classList.add('clue-workspace-ready'); browser.classList.add('is-browsing');
  root.querySelector('.clue-zone-games').hidden = false; root.querySelector('[data-riddler-region-control]').hidden = false; status.hidden = false; back.hidden = false;
  const restored = saved.hash === location.hash && (!location.hash || location.hash === '#' + saved.selected) && items.find(item => item.id === saved.selected);
  render(restored, false);
  if (!restored) revealHash();
  else { select(restored, Boolean(saved.detailOpen), false); list.scrollTop = Number(saved.listTop) || 0; }
  window.addEventListener('hashchange', () => { revealHash(); save(); }, options);
  window.addEventListener('pagehide', save, options);
  wide.addEventListener('change', () => browser.classList.remove('is-detail'), options);
  document.addEventListener('arkham:page', () => { if (!root.isConnected) lifecycle.abort(); }, options);
}

function collectiblesPage() {
  const form = document.querySelector('[data-merch-filter]');
  if (!form) return;
  const items = [...document.querySelectorAll('[data-merch]')];
  const sections = [...document.querySelectorAll('[data-merch-section]')];
  const chips = [...form.querySelectorAll('[data-merch-category]')];
  const selects = [...form.querySelectorAll('[data-merch-select]')];
  const empty = document.querySelector('.merch-empty');
  let category = 'all';
  function render() {
    let shown = 0;
    items.forEach(item => {
      const visible = (category === 'all' || item.dataset.category === category) &&
        selects.every(select => select.value === 'all' || item.dataset[select.dataset.merchSelect] === select.value);
      item.hidden = !visible;
      if (visible) shown++;
    });
    sections.forEach(section => { section.hidden = !section.querySelector('[data-merch]:not([hidden])'); });
    chips.forEach(chip => chip.setAttribute('aria-pressed', String(chip.dataset.merchCategory === category)));
    form.querySelector('.merch-count').textContent = `显示 ${shown} / ${items.length} 项`;
    empty.hidden = shown > 0;
    document.querySelectorAll('[data-row-for]').forEach(row => { row.hidden = document.getElementById(row.dataset.rowFor).hidden; });
    document.querySelector('.merch-browser')?.dispatchEvent(new Event('browse:refresh'));
    refreshArchiveSelects(form);
  }
  chips.forEach(chip => chip.addEventListener('click', () => { category = chip.dataset.merchCategory; render(); }));
  selects.forEach(select => select.addEventListener('change', render));
  form.addEventListener('submit', event => event.preventDefault());
  document.querySelectorAll('[data-merch-thumb]').forEach(thumb => thumb.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const gallery = thumb.closest('.merch-gallery-main');
    const main = gallery.querySelector('.merch-main');
    const image = main.querySelector('img');
    const source = thumb.querySelector('img');
    main.href = thumb.href;
    image.src = source.src; image.alt = source.alt;
    gallery.querySelectorAll('[data-merch-thumb]').forEach(other => other.setAttribute('aria-current', String(other === thumb)));
  }));
  window.addEventListener('hashchange', () => {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.hidden) { category = 'all'; selects.forEach(select => { select.value = 'all'; }); render(); target.scrollIntoView(); }
  });
  form.hidden = false;
  render();
}

function pageToc() {
  const main = document.querySelector('main');
  if (!main || main.querySelector('.chapter-nav, [data-merch-filter], .clue-zones, #episode-filter, #role-filter, .study-book, .atlas, .crossover, [data-patient-terminal], [data-transmissions-terminal]')) return;
  const headings = [...main.querySelectorAll('h2')].filter(h => !h.closest('nav, details:not([open]), [hidden]'));
  if (headings.length < 8 || document.body.scrollHeight < innerHeight * 4.5) return;
  const targets = headings.map((heading, index) => {
    const holder = heading.closest('[id]:not(main)');
    const target = holder && holder.querySelector('h2') === heading ? holder : heading;
    if (!target.id) target.id = `section-${index + 1}`;
    return target;
  });
  const nav = document.createElement('nav');
  nav.className = 'page-toc';
  nav.setAttribute('aria-label', '本页目录');
  const details = document.createElement('details');
  const summary = document.createElement('summary');
  summary.textContent = `本页目录 · ${headings.length} 节`;
  const list = document.createElement('ol');
  const links = headings.map((heading, index) => {
    const item = document.createElement('li');
    const link = document.createElement('a');
    link.href = `#${targets[index].id}`;
    link.textContent = heading.textContent.replace(/\s+/g, ' ').trim();
    item.append(link); list.append(item);
    return link;
  });
  details.append(summary, list); nav.append(details);
  let host = headings[0];
  const column = main.querySelector('.room-main');
  if (column && column.contains(host)) { while (host.parentElement !== column) host = host.parentElement; }
  else { while (host.parentElement && host.parentElement.parentElement && host.parentElement.parentElement !== main) host = host.parentElement; }
  host.before(nav);
  const railSlot = document.querySelector('[data-rail-toc]');
  function layout() {
    nav.classList.remove('is-side');
    if (railSlot) {
      const inRail = innerWidth > 960;
      if (inRail && nav.parentElement !== railSlot) railSlot.append(nav);
      if (!inRail && nav.parentElement === railSlot) host.before(nav);
      details.open = inRail ? true : details.open;
      return;
    }
    const left = headings[0].getBoundingClientRect().left;
    const width = Math.min(210, left - 40);
    const side = innerWidth >= 1200 && width >= 170;
    nav.classList.toggle('is-side', side);
    if (side) { nav.style.width = `${width}px`; nav.style.left = `${left - 24 - width}px`; details.open = true; } else { nav.style.width = ''; nav.style.left = ''; nav.style.top = ''; nav.style.maxHeight = ''; }
    place();
  }
  let pending = false;
  function place() {
    pending = false;
    if (!nav.classList.contains('is-side')) return;
    const top = Math.max(120, headings[0].getBoundingClientRect().top);
    nav.style.top = `${top}px`;
    nav.style.maxHeight = `${Math.max(160, innerHeight - top - 40)}px`;
  }
  addEventListener('scroll', () => { if (!pending) { pending = true; requestAnimationFrame(place); } }, { passive: true });
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        const index = targets.indexOf(entry.target);
        links.forEach((link, n) => link.toggleAttribute('aria-current', n === index));
      });
    }, { rootMargin: '-15% 0px -75% 0px' });
    targets.forEach(target => observer.observe(target));
  }
  links.forEach(link => link.addEventListener('click', () => { if (!nav.classList.contains('is-side') && nav.parentElement !== railSlot) details.open = false; }));
  addEventListener('resize', layout);
  layout();
}

function browsePages() {
  const wide = window.matchMedia('(min-width: 961px)');
  document.querySelectorAll('[data-browser]').forEach(root => {
    if (root.closest('[data-clue-workspace]')) return;
    const mode = root.dataset.browseMode;
    const items = [...root.querySelectorAll('[data-browse-item]')];
    const preview = root.querySelector('[data-browse-preview]');
    const fallback = root.parentElement.querySelector('[data-browser-fallback]');
    const list = root.querySelector('.merch-browser-list');
    let current = null;
    const visible = item => !item.closest('[hidden]') && item.offsetParent !== null;
    function select(item, focus) {
      if (!item) return;
      current = item;
      items.forEach(other => other.setAttribute('aria-current', String(other === item)));
      const id = item.dataset.target;
      if (mode === 'panels') root.querySelectorAll('[data-panel]').forEach(panel => { panel.hidden = panel.dataset.panel !== id; });
      if (mode === 'clone' && preview) {
        const source = document.getElementById(id);
        const copy = document.createElement('div');
        copy.className = 'clue-preview-body';
        copy.append(source.querySelector('.label').cloneNode(true), source.querySelector('h3').cloneNode(true), source.querySelector('[data-detail]').cloneNode(true));
        preview.replaceChildren(copy);
      }
      if (mode === 'move') root.querySelectorAll('[data-merch]').forEach(article => article.classList.toggle('is-selected', article.id === id));
      if (focus) item.focus();
    }
    function first() { return items.find(visible); }
    function refresh() { if (!root.classList.contains('is-browsing')) return; if (!current || !visible(current)) select(first()); }
    function activate() {
      const on = wide.matches;
      root.classList.toggle('is-browsing', on);
      if (mode === 'panels') { root.hidden = !on; if (fallback) fallback.hidden = on; }
      if (list) list.hidden = !on;
      if (mode === 'clone') items.forEach(item => { item.tabIndex = on ? 0 : -1; item.setAttribute('role', on ? 'button' : 'article'); });
      if (on) {
        const target = location.hash && items.find(item => item.dataset.target === location.hash.slice(1));
        select(target && visible(target) ? target : current && visible(current) ? current : first());
      }
    }
    items.forEach(item => {
      if ('browseHover' in root.dataset) item.addEventListener('mouseenter', () => { if (root.classList.contains('is-browsing')) select(item); });
      item.addEventListener('focus', () => { if (root.classList.contains('is-browsing')) select(item); });
      item.addEventListener('click', event => {
        if (!root.classList.contains('is-browsing') || mode === 'panels') return;
        if (event.target.closest('a')) return;
        select(item);
      });
      item.addEventListener('keydown', event => {
        if (!root.classList.contains('is-browsing')) return;
        const shown = items.filter(visible);
        const index = shown.indexOf(item);
        let next = null;
        if (event.key === 'ArrowDown') next = shown[index + 1];
        if (event.key === 'ArrowUp') next = shown[index - 1];
        if (event.key === 'Home') next = shown[0];
        if (event.key === 'End') next = shown[shown.length - 1];
        if ((event.key === 'Enter' || event.key === ' ') && mode === 'clone') { event.preventDefault(); select(item); return; }
        if (next) { event.preventDefault(); select(next, true); }
      });
    });
    root.addEventListener('browse:refresh', refresh);
    wide.addEventListener('change', activate);
    activate();
  });
}

// Shared Conroy feature: animation and game chapters sit in two lanes, switched in place without leaving the page.
function voiceRoutes() {
  const branch = document.querySelector('[data-voice-routes]');
  if (!branch || branch.dataset.routesReady) return;
  branch.dataset.routesReady = 'true';
  const feature = branch.closest('.voices-feature') || document.body;
  const sides = ['tas', 'arkham'];
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const panels = [...feature.querySelectorAll('[data-route-panel]')];
  const tabs = [...feature.querySelectorAll('[data-route-tab]')];
  feature.querySelectorAll('[data-route-ui]').forEach(node => { node.hidden = false; });
  feature.classList.add('has-routes');
  tabs.forEach(tab => tab.setAttribute('role', 'tab'));
  panels.forEach(panel => {
    panel.setAttribute('role', 'tabpanel');
    const tab = tabs.find(item => item.getAttribute('aria-controls') === panel.id);
    if (tab) panel.setAttribute('aria-labelledby', tab.id);
  });
  const laneOf = id => {
    try { return id ? document.getElementById(decodeURIComponent(id))?.closest('[data-route-panel]')?.dataset.routePanel : undefined; }
    catch { return undefined; }
  };
  function reveal(panel, side, origin) {
    if (motion.matches || !panel.animate) return;
    const box = panel.getBoundingClientRect();
    const x = origin ? Math.round(((origin.left + origin.width / 2 - box.left) / box.width) * 100) : 50;
    if (side === 'tas') {
      // Dark Deco: the classic iris opening from the chosen door.
      panel.animate([{clipPath: `circle(0% at ${x}% 0%)`}, {clipPath: `circle(160% at ${x}% 0%)`}], {duration: 760, easing: 'cubic-bezier(.3,0,.2,1)'});
    } else {
      // Protocol Arkham: a scan line sweeps down and brings the lane online.
      panel.animate([{clipPath: 'inset(0 0 100% 0)'}, {clipPath: 'inset(0 0 0% 0)'}], {duration: 900, easing: 'cubic-bezier(.25,.7,.2,1)'});
      panel.classList.add('is-scanning');
      setTimeout(() => panel.classList.remove('is-scanning'), 950);
    }
  }
  function show(side, options = {}) {
    if (!sides.includes(side)) return;
    const changed = feature.dataset.route !== side;
    feature.dataset.route = side;
    tabs.forEach(tab => {
      const on = tab.dataset.routeTab === side;
      tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
    });
    panels.forEach(panel => {
      const on = panel.dataset.routePanel === side;
      panel.hidden = !on;
      if (on && changed && options.animate && panel.classList.contains('xroute-lane')) reveal(panel, side, options.origin);
    });
    try {
      const url = new URL(location.href);
      url.searchParams.set('route', side);
      history.replaceState(history.state, '', url);
    } catch {}
  }
  tabs.forEach(tab => {
    tab.addEventListener('click', () => show(tab.dataset.routeTab, {animate: true, origin: tab.getBoundingClientRect()}));
    tab.addEventListener('keydown', event => {
      const group = [...tab.closest('[role="tablist"]').querySelectorAll('[data-route-tab]')];
      const index = group.indexOf(tab);
      const next = {ArrowRight: index + 1, ArrowLeft: index - 1, Home: 0, End: group.length - 1}[event.key];
      if (next === undefined) return;
      event.preventDefault();
      const target = group[(next + group.length) % group.length];
      show(target.dataset.routeTab, {animate: true, origin: target.getBoundingClientRect()});
      target.focus();
    });
  });
  feature.querySelectorAll('[data-route-switch]').forEach(button => button.addEventListener('click', () => {
    const side = button.dataset.routeSwitch;
    const door = branch.querySelector(`[data-route-tab="${side}"]`);
    show(side, {animate: true, origin: door?.getBoundingClientRect()});
    branch.querySelector('.xroute-tabs')?.scrollIntoView({block: 'start', behavior: motion.matches ? 'auto' : 'smooth'});
    door?.focus({preventScroll: true});
  }));
  // Contents links and shared links can point into the hidden lane: open that lane before the browser jumps.
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href*="#"]');
    if (!link || link.origin !== location.origin || link.pathname !== location.pathname) return;
    const side = laneOf(link.hash.slice(1));
    if (side && side !== feature.dataset.route) show(side);
  });
  window.addEventListener('hashchange', () => {
    const side = laneOf(location.hash.slice(1));
    if (side && side !== feature.dataset.route) { show(side); document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({behavior: 'instant'}); }
  });
  const requested = new URLSearchParams(location.search).get('route');
  const fromHash = laneOf(location.hash.slice(1));
  show(fromHash || (sides.includes(requested) ? requested : 'tas'));
  // Hiding a lane moves the content under it; return to the requested anchor once the lanes are settled.
  const settle = () => {
    if (!location.hash) return;
    try { document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({behavior: 'instant'}); } catch {}
  };
  settle();
  const settledAt = scrollY;
  if (document.readyState !== 'complete') window.addEventListener('load', () => { if (Math.abs(scrollY - settledAt) < 4) settle(); }, {once: true});
}
function initialiseReadingPage() {
  voiceRoutes();
  searchPage();
  characterDirectory();
  characterStudies();
  episodeCatalogPage();
  episodePreview();
  collectiblesPage();
  browsePages();
  pageToc();
  clueZonePage();
  protocolRecordPanel();
  riddlerArchive();
  editorPage();
  archiveSelects();
}
initialiseReadingPage();
document.addEventListener('click', event => {
  if (event.target.closest('.topic-more')) return;
  document.querySelectorAll('.topic-more[open]').forEach(menu => { menu.open = false; });
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  const menu = event.target.closest('.topic-more[open]');
  if (!menu) return;
  menu.open = false;
  menu.querySelector('summary').focus();
  event.preventDefault();
  event.stopImmediatePropagation();
});
if (["localhost", "127.0.0.1"].includes(location.hostname)) {
  fetch("/api/editor", {cache:"no-store"}).then(response => {
    if (response.ok) document.querySelectorAll("[data-local-edit]").forEach(link => {link.hidden = false;});
  }).catch(() => {});
}

// The start screen is a real link: it also works without JavaScript.
const start = document.querySelector('.press-start');
if (start) document.addEventListener('keydown', event => {
  if (event.key === 'Enter' && event.target === document.body) start.click();
});
function selectArkhamMenu(tile) {
  const changed = !tile.classList.contains('selected');
  document.querySelectorAll('.menu-tile').forEach(item => item.classList.toggle('selected', item === tile));
  document.querySelector('#menu-title').textContent = tile.dataset.title;
  document.querySelector('#menu-description').textContent = tile.dataset.description;
  const preview = document.querySelector('.menu-preview');
  if (changed && preview) {
    preview.classList.remove('menu-preview-refresh');
    void preview.offsetWidth;
    preview.classList.add('menu-preview-refresh');
  }
  window.ArkhamMenuBackground?.select({src: tile.dataset.image, caption: tile.dataset.caption});
}
function initialiseArkhamMenu() {
  const tiles = [...document.querySelectorAll('.menu-tile')];
  if (!tiles.length) return;
  selectArkhamMenu(tiles[0]);
  tiles.forEach(tile => {
    tile.addEventListener('mouseenter', () => selectArkhamMenu(tile));
    tile.addEventListener('focus', () => selectArkhamMenu(tile));
  });
}
initialiseArkhamMenu();
document.addEventListener('arkham:page', () => { initialiseReadingPage(); initialiseArkhamMenu(); });
document.addEventListener('keydown', event => {
  const tiles = [...document.querySelectorAll('.menu-tile')];
  if (!tiles.length || tiles[0].closest('[hidden]') || document.body.classList.contains('intro-entering') || window.ArkhamTransition?.busy) return;
  if (event.key === 'Escape') { document.querySelector('.game-controls a').click(); return; }
  const delta = {ArrowRight:1, ArrowLeft:-1, ArrowDown:1, ArrowUp:-1}[event.key];
  if (delta !== undefined) {
    event.preventDefault();
    const current = Math.max(0, tiles.findIndex(tile => tile.classList.contains('selected')));
    tiles[(current + delta + tiles.length) % tiles.length].focus();
  } else if (event.key === 'Enter' && event.target === document.body) {
    tiles.find(tile => tile.classList.contains('selected')).click();
  }
});
