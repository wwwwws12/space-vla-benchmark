(() => {
  const tabs = [...document.querySelectorAll('[data-lit]')];
  function select(light) {
    for (const button of tabs) button.setAttribute('aria-pressed', String(button.dataset.lit === light));
    for (const panel of document.querySelectorAll('[data-panel]')) panel.hidden = panel.dataset.panel !== light;
    for (const link of document.querySelectorAll('.sv-links a[href*="index"], .sv-board nav a, a[data-language]')) {
      const url = new URL(link.href);
      if (light === 'second') url.searchParams.set('light', light);
      else url.searchParams.delete('light');
      link.href = url.href;
    }
  }
  for (const button of tabs) button.addEventListener('click', () => select(button.dataset.lit));
  select(new URLSearchParams(location.search).get('light') === 'second' ? 'second' : 'baseline');
})();
