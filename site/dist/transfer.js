(() => {
  const plot = document.querySelector('.ext-plot');
  const control = plot.querySelector('select');
  const panels = plot.querySelectorAll('.ext-option');
  function showRule() {
    panels.forEach((panel, i) => {
      panel.hidden = i !== control.selectedIndex;
      panel.querySelector('strong').hidden = true;
    });
  }
  control.hidden = false;
  control.addEventListener('change', showRule);
  showRule();
})();
