const controls = document.querySelectorAll('[data-filter]');
const cards = document.querySelectorAll('[data-story-card]');
const empty = document.querySelector('[data-empty]');

if (controls.length && cards.length) {
  let active = 'all';
  controls.forEach((control) => {
    control.addEventListener('click', () => {
      active = control.dataset.filter;
      controls.forEach((item) => item.setAttribute('aria-pressed', String(item === control)));
      let visible = 0;
      cards.forEach((card) => {
        const show = active === 'all' || card.dataset.audience === active || card.dataset.language === active;
        card.hidden = !show;
        if (show) visible += 1;
      });
      if (empty) empty.hidden = visible !== 0;
    });
  });
}
