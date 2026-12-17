// SPDX-License-Identifier: GPL-3.0-only
(function () {
  'use strict';
  const get = id => document.getElementById(id);
  const panel = get('panel'), canvas = get('hud');
  const checked = id => get(id).checked;
  const value = id => get(id).value;
  const number = id => get(id + '-range').valueAsNumber;
  const choice = name => panel.querySelector(`input[name="${name}"]:checked`).value;
  const offset = n => (n > 0 ? '+' : '') + n.toFixed(4);
  const clamp = n => Math.min(0.5, Math.max(-0.5, n));
  let state, bounds, drag, timer;
  let x = 0, y = 0;

  for (const range of panel.querySelectorAll('input[type="range"]')) {
    const input = get(range.id.slice(0, -6));
    range.oninput = () => { input.value = range.value; };
    input.oninput = () => { if (input.value !== '') range.value = input.value; };
    input.onchange = () => { input.value = range.value; };
  }
  for (const picker of panel.querySelectorAll('input[type="color"]')) {
    const text = get(picker.id + '-text');
    picker.oninput = () => { text.value = picker.value.toUpperCase(); };
    text.oninput = () => {
      const hex = text.value.trim().replace(/^#/, '');
      if (/^[0-9a-f]{6}$/i.test(hex)) picker.value = '#' + hex;
    };
    text.onchange = picker.oninput;
  }

  function render() {
    clearTimeout(timer);
    if (document.hidden) return;
    const live = checked('live');
    const seconds = live ? Math.max(0, 3 - (Date.now() % 4200) / 1000) : number('seconds');
    const dispersion = live ? 0.235 + seconds * 0.092 : number('dispersion');
    state.x = x;
    state.y = y;
    state.seconds = Number(seconds.toFixed(number('time-decimals')));
    state.time = checked('show-time') ? state.seconds.toFixed(number('time-decimals')) + value('time-suffix') : '';
    state.dispersion = checked('show-dispersion') ? dispersion.toFixed(number('dispersion-decimals')) + value('dispersion-suffix') : '';
    state.progress = 1 / (1 + state.seconds);
    get('progress-out').textContent = state.progress.toFixed(3);
    get('x-out').textContent = offset(x);
    get('y-out').textContent = offset(y);
    bounds = window.CaphHud.present(canvas, state);
    if (live && bounds) timer = setTimeout(render, 100);
  }

  function lock(group, disabled) {
    get(group).classList.toggle('is-locked', disabled);
    for (const input of get(group).querySelectorAll('input')) input.disabled = disabled;
  }

  function update() {
    lock('manual-sample', checked('live'));
    lock('time-style', !checked('split'));
    lock('state-look', !checked('state-colors'));
    state = {
      style: choice('style'), layout: choice('layout'), reverse: checked('reverse'),
      minimalLabels: checked('minimal-labels'),
      labelSize: number('label-size'),
      spacing: number('spacing'), labelGap: number('label-gap'), font: choice('font'),
      size: number('size'), weight: number('weight'), color: value('color'), alpha: number('alpha'),
      shadow: checked('shadow'), shadowAlpha: number('shadow-alpha'),
      outline: value('outline'), outlineWidth: number('outline-width'), outlineAlpha: number('outline-alpha'),
      stateColors: checked('state-colors'), readyColor: value('ready'), movingColor: value('moving'),
      accent: value('accent'), animations: checked('animations'), split: checked('split'),
      timeSize: number('time-size'), timeWeight: number('time-weight'),
      timeColor: value('time-color'), timeAlpha: number('time-alpha')
    };
    render();
  }

  function resize() {
    const {clientWidth: width, clientHeight: height} = get('stage');
    if (!width || !height) return;
    canvas.width = width;
    canvas.height = height;
    update();
  }

  function hit(event) {
    return bounds && event.offsetX >= bounds.left && event.offsetX <= bounds.right &&
      event.offsetY >= bounds.top && event.offsetY <= bounds.bottom;
  }
  canvas.onpointerdown = event => {
    if (event.button !== 0 || !hit(event)) return;
    drag = {id: event.pointerId, x: event.clientX, y: event.clientY};
    canvas.setPointerCapture(event.pointerId);
    canvas.style.cursor = 'grabbing';
  };
  canvas.onpointermove = event => {
    if (!drag) {
      canvas.style.cursor = hit(event) ? 'grab' : 'default';
      return;
    }
    if (drag.id !== event.pointerId) return;
    x = clamp(x + (event.clientX - drag.x) / canvas.width);
    y = clamp(y + (event.clientY - drag.y) / canvas.height);
    drag.x = event.clientX;
    drag.y = event.clientY;
    render();
  };
  canvas.onlostpointercapture = () => { drag = null; canvas.style.cursor = 'default'; };
  get('reset').onclick = () => { x = y = 0; render(); };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    get('live').checked = get('animations').checked = false;
  }
  panel.oninput = update;
  panel.onsubmit = event => event.preventDefault();
  document.addEventListener('visibilitychange', render);
  new ResizeObserver(resize).observe(get('stage'));
  resize();
}());
