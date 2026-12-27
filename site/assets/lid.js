// Opens and closes the lid about the hinge axis of the CAD model, and lifts the parts out.
// Units: cm and degrees. 0 is open flat, 180 is closed.
const L = window.landmark, calm = matchMedia('(prefers-reduced-motion: reduce)'), D = Math.PI / 180, HINGE = 2.35;
const now = { angle: 60, apart: 0 }; let from = { ...now }, to = { ...now }, t0 = 0, span = 1, running = false, wide = false, wired = false, n = 0;
const lidParts = { lid: 0, lid_inserts: 3.4, panel: 5, panel_screws: 7, display: 2, lid_cables: 1, w_lid: 0, w_panel: 4, w_display: 2 }, low = { board: 2.4, caps: 3.8, middle: 6.6, screws: 8.4, inserts: 5.4, chassis: 0, inside: 1, cables: 1, w_chassis: 0 };
const slider = document.getElementById('lid'), shown = document.getElementById('lid-deg');

// turn by `deg` about the hinge (a line along X), after a lift of `z` in the part's own frame
function put(name, deg, z) {
  const g = L.layers[name]?.group; if (!g) return;
  const c = Math.cos(deg * D), s = Math.sin(deg * D), k = .001, h = z - HINGE;
  g.matrixAutoUpdate = false; g.matrix.set(k, 0, 0, 0, 0, c * k, -s * k, -s * h, 0, s * k, c * k, c * h + HINGE, 0, 0, 0, 1); g.matrixWorldNeedsUpdate = true;
}
function apply() {
  for (const [k, z] of Object.entries(lidParts)) put(k, now.angle, z * now.apart);
  for (const [k, z] of Object.entries(low)) put(k, 0, z * now.apart);
  // a closed cut plane that changes every frame asks the engine for fresh shadows
  for (const s of [L.layers.chassis, L.layers.w_chassis]) if (s.cutGoal >= 1e5) s.cutGoal = s.planes[1].constant = 1e5 + (n++ % 1000);
  if (slider) { slider.value = Math.round(now.angle); shown.textContent = Math.round(now.angle) + '°'; slider.setAttribute('aria-valuetext', shown.textContent + (now.angle > 179 ? ', closed' : now.angle < 1 ? ', flat' : ', open')); }
  L.wake();
}
const ease = t => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
function frame(t) {
  running = false; const k = calm.matches ? 1 : Math.max(0, Math.min((t - t0) / span, 1)), e = ease(k);
  now.angle = from.angle + (to.angle - from.angle) * e; now.apart = from.apart + (to.apart - from.apart) * e; apply(); if (k < 1) run();
}
const run = () => { if (!running) { running = true; requestAnimationFrame(frame); } };
function aim(goal, ms = 1300) { from = { ...now }; to = { ...to, ...goal }; t0 = performance.now(); span = ms; run(); }

// swap the case for the one that fits a wider display, and back; checked layers stay checked
const pairs = [['chassis middle screws inserts', 'w_chassis'], ['lid lid_inserts', 'w_lid'], ['panel panel_screws', 'w_panel'], ['display', 'w_display']];
function size(w) {
  if (w === wide) return; wide = w;
  // the cables follow the sockets of the original display: none in the wide case
  const wires = document.querySelector('[data-layer~="cables"]');
  if (wires) { if (w) { wired = wires.checked; wires.checked = false; } else if (wired) wires.checked = true; wires.disabled = w; wires.dispatchEvent(new Event('change')); }
  document.querySelectorAll('[data-size]').forEach(b => b.setAttribute('aria-pressed', String((b.dataset.size === 'wide') === w)));
  for (const [a, b] of pairs) {
    const old = w ? a : b, next = w ? b : a, box = document.querySelector(`[data-layer="${old}"]`); if (!box) continue;
    const on = box.checked; if (on) { box.checked = false; box.dispatchEvent(new Event('change')); }
    box.dataset.layer = next; if (on) { box.checked = true; box.dispatchEvent(new Event('change')); }
  }
}
if (L) {
  addEventListener('chapter', e => {
    const v = e.detail.view; size(false); document.querySelectorAll('[data-layer]').forEach(b => { b.checked = b.dataset.layer.split(' ').every(k => v.show.includes(k)); });
    aim({ angle: v.angle ?? 60, apart: v.apart ?? 0 });
  });
  slider?.addEventListener('input', () => { now.angle = to.angle = from.angle = +slider.value; to.apart = 0; if (now.apart) aim({ apart: 0 }, 500); else apply(); });
  document.querySelectorAll('[data-size]').forEach(b => b.addEventListener('click', () => size(b.dataset.size === 'wide')));
  // layers arrive one by one: place each as soon as it is there; ask again for one that failed
  let seen = 0, tries = 0, again = 0; const all = Object.values(L.layers);
  setInterval(() => {
    for (const k in lidParts) if (L.layers[k].group) L.layers[k].hi = 14; // the raised lid is higher than the flat one it loads as
    const ready = all.filter(l => l.group).length; if (ready !== seen) { seen = ready; apply(); }
    const lost = all.filter(l => l.state === 'failed'); if (!lost.length || tries >= 4 || performance.now() < again) return;
    tries++; again = performance.now() + 700 * tries; for (const l of lost) l.state = 'idle';
    L.enter(Math.max([...document.querySelectorAll('[data-view]')].findIndex(x => x.classList.contains('on')), 0));
  }, 60);
  const v = JSON.parse((document.querySelector('[data-view].on') ?? document.querySelector('[data-view]')).dataset.view);
  now.angle = v.angle ?? 60; now.apart = v.apart ?? 0; Object.assign(from, now); Object.assign(to, now); apply();
  window.penkesu = { now, aim, size, apply };
}
