// The rendered indexes and fragment links remain usable without JavaScript.
(() => {
  const tools = document.getElementById('orbit-tools');
  if (tools) {
    const select = tools.querySelector('select');
    const panels = [...document.querySelectorAll('.orbit')];
    const pager = tools.querySelector('.orbit-pager');
    const step = 6;
    let group, current;

    function arrange() {
      const nodes = [...current.querySelectorAll('.orbit-node')];
      const first = group * step, end = Math.min(first + step, nodes.length);
      nodes.forEach((node, i) => { node.hidden = i < first || i >= end; });
      current.style.setProperty('--rows', Math.ceil((end - first) / 2));
      pager.querySelector('span').textContent = nodes.length <= step
        ? nodes.length + ' 段关系' : (first + 1) + '–' + end + ' / ' + nodes.length;
      for (const button of pager.querySelectorAll('button')) button.hidden = nodes.length <= step;
    }

    function show() {
      current = panels.find(p => '#' + p.id === location.hash) || panels[0];
      panels.forEach(panel => { panel.hidden = panel !== current; });
      select.value = current.id;
      group = 0;
      arrange();
    }

    function choose(key) {
      if (location.hash !== '#' + key) history.pushState(null, '', '#' + key);
      show();
      current.focus({preventScroll: true});
      tools.scrollIntoView({block: 'nearest'});
    }

    select.addEventListener('change', () => choose(select.value));
    for (const panel of panels) {
      panel.addEventListener('click', event => {
        const link = event.target.closest('.orbit-person');
        if (!link || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        choose(link.hash.slice(1));
      });
    }
    pager.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      const groups = Math.ceil(current.querySelectorAll('.orbit-node').length / step);
      group = (group + Number(button.dataset.step) + groups) % groups;
      arrange();
    });
    window.addEventListener('hashchange', show);
    tools.hidden = false;
    show();
  }

  const chart = document.querySelector('.city-chart');
  if (chart) {
    const pins = [...chart.querySelectorAll('.city-pin')];
    const places = [...document.querySelectorAll('.city-preview')];
    function selectPin() {
      const selected = pins.find(pin => pin.hash === location.hash) || pins[0];
      for (const pin of pins) {
        if (pin === selected) pin.setAttribute('aria-current', 'location');
        else pin.removeAttribute('aria-current');
      }
      places.forEach(place => { place.hidden = '#' + place.id !== selected.hash; });
    }
    chart.addEventListener('click', event => {
      const pin = event.target.closest('.city-pin');
      if (!pin || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (pin.hash !== location.hash) history.pushState(null, '', pin.hash);
      selectPin();
      chart.scrollIntoView({block: matchMedia('(max-width: 960px)').matches ? 'start' : 'nearest'});
    });
    window.addEventListener('hashchange', selectPin);
    selectPin();
  }

  const wall = document.getElementById('plate-tools');
  if (wall) {
    const query = wall.querySelector('input');
    const year = wall.querySelector('select');
    const liked = wall.querySelector('#plate-liked');
    const random = wall.querySelector('#plate-shuffle');
    const normalize = s => s.normalize('NFKC').toLowerCase().replace(/[\s’']/g, '');
    const rows = [...document.querySelectorAll('.plate-wall li')].map(row => ({
      row, text: normalize(row.querySelector('.plate-info').textContent),
      star: row.querySelector('[data-action=favorite]'), link: row.querySelector('.plate')
    }));
    let visible = [], last;
    function filter() {
      const q = normalize(query.value);
      visible = rows.filter(({row, text, star}) => {
        row.hidden = (year.value && row.dataset.year !== year.value) || !text.includes(q) ||
          (liked.getAttribute('aria-pressed') === 'true' && star.getAttribute('aria-pressed') !== 'true');
        return !row.hidden;
      });
      random.disabled = !visible.length;
      wall.querySelector('#plate-count').textContent = visible.length + ' / ' + rows.length + ' 张';
      document.getElementById('plate-empty').hidden = visible.length > 0;
    }
    liked.hidden = !rows[0].star;
    liked.addEventListener('click', () => {
      liked.setAttribute('aria-pressed', String(liked.getAttribute('aria-pressed') !== 'true'));
      filter();
    });
    random.addEventListener('click', () => {
      const pool = visible.length > 1 ? visible.filter(item => item !== last) : visible;
      last = pool[Math.floor(Math.random() * pool.length)];
      random.focus({preventScroll: true});
      last.link.click();
    });
    wall.addEventListener('input', filter);
    wall.addEventListener('submit', event => event.preventDefault());
    wall.addEventListener('reset', () => {
      liked.setAttribute('aria-pressed', 'false');
      setTimeout(filter, 0);
    });
    document.addEventListener('watch:updated', filter);
    window.addEventListener('pageshow', filter);
    wall.hidden = false;
    filter();
  }
})();
