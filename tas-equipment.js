(() => {
  const root = document.querySelector('#gear-index');
  if (!root) return;
  const tools = root.querySelector('.atlas-tools');
  const buttons = [...tools.querySelectorAll('[data-group]')];
  const field = tools.querySelector('input');
  const cards = [...root.querySelectorAll('.gear-card')];
  const empty = root.querySelector('#gear-empty');
  const normalize = value => value.toLowerCase().replace(/[\s-]/g, '');
  let group = '';

  function filter() {
    const query = normalize(field.value);
    let count = 0;
    for (const card of cards) {
      card.hidden = (group && group !== card.dataset.kind) || !normalize(card.dataset.terms).includes(query);
      if (!card.hidden) count++;
    }
    for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.group === group));
    tools.querySelector('[role=status]').textContent = count + ' 件';
    empty.hidden = count !== 0;
  }

  for (const button of buttons) button.addEventListener('click', () => {
    group = button.dataset.group;
    filter();
  });
  field.addEventListener('input', filter);
  empty.querySelector('button').addEventListener('click', () => {
    group = field.value = '';
    filter();
    field.focus();
  });
  filter();
  tools.hidden = false;
})();
