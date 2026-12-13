// Keep the original component buttons and PLC handlers intact.
(() => {
  const host = document.getElementById('hmiHost');
  const search = host.querySelector('#hmiFind');
  const normalize = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const groups = [...host.querySelectorAll('.hmi-library-category')].map(title => {
    const grid = title.nextElementSibling;
    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.textContent = title.textContent;
    title.replaceChildren(toggle);
    let collapsed = false;
    const buttons = [...grid.querySelectorAll('[data-hmi-add]')].map(button => ({
      button, name: normalize(title.textContent + ' ' + button.querySelector('span').textContent)
    }));
    function filter(term) {
      let count = 0;
      for (const {button, name} of buttons) {
        button.hidden = !name.includes(term);
        if (!button.hidden) count++;
      }
      title.hidden = !count;
      grid.hidden = !count || collapsed;
      toggle.setAttribute('aria-expanded', String(!grid.hidden));
      toggle.dataset.count = count;
      return count;
    }
    toggle.onclick = () => {
      collapsed = !collapsed;
      filter(normalize(search.value.trim()));
    };
    filter('');
    return term => {
      collapsed = false;
      return filter(term);
    };
  });
  search.addEventListener('input', () => {
    const counts = groups.map(filter => filter(normalize(search.value.trim())));
    host.querySelector('#hmiNoMatches').hidden = counts.some(Boolean);
    host.querySelector('.hmi-library-scroll').scrollTop = 0;
  });

})();
