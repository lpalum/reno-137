import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
const $ = (s) => document.querySelector(s),
  all = (s) => document.querySelectorAll(s);
const target = $('main'),
  canvas = $('canvas'),
  layouts = typeof PUBLIC_REVIEW !== 'undefined' && PUBLIC_REVIEW ? [[], []] : JSON.parse($('#geometry').textContent);
const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setScissorTest(true);
const camera = new T.OrthographicCamera(-10, 10, 10, -10, 0.1, 130);
const controls = new OrbitControls(camera, canvas);
controls.maxPolarAngle = Math.PI / 2 - 0.08;
controls.minZoom = 0.4;
controls.maxZoom = 7;
const wall = '#e2ece9',
  cap = '#34585c',
  wood = '#c69564',
  stone = '#f5f0e6',
  wet = '#b4d6d7';
const materials = new Map();
function material(col) {
  if (!materials.has(col)) materials.set(col, new T.MeshStandardMaterial({ color: col, roughness: 0.87 }));
  return materials.get(col);
}
// Same plan coordinates as EX01: mm, +Y towards lane. GLB world units are metres, Y up.
function cutaway(paths, index) {
  const scene = new T.Scene(),
    root = new T.Group(),
    shell = new T.Group(),
    fit = new T.Group(),
    trace = new T.Group();
  root.name = index ? 'Proposed' : 'Existing';
  root.userData = {
    source: 'S06',
    purpose: 'Layout only; illustrative vertical dimensions. Not for construction.',
  };
  root.rotation.x = -Math.PI / 2;
  root.scale.setScalar(0.001);
  scene.add(root);
  root.add(shell, fit, trace);
  shell.name = 'Cutaway';
  fit.name = 'Indicative fittings';
  trace.name = 'S06 plan';
  const sun = new T.DirectionalLight(0xfff8ee, 1.85);
  sun.position.set(-5, 10, 4);
  scene.add(sun, new T.HemisphereLight(0xffffff, 0xbec5be, 1.8));
  function add(group, geometry, color, x = 0, y = 0, z = 0) {
    const obj = new T.Mesh(geometry, material(color));
    obj.position.set(x, y, z);
    group.add(obj);
    return obj;
  }
  function box(group, color, x, y, u, v, h, z = 0) {
    return add(group, new T.BoxGeometry(u - x, v - y, h), color, (x + u) / 2, (y + v) / 2, z + h / 2);
  }
  function prism(group, color, points, z, depth) {
    const shape = new T.Shape(points.map((p) => new T.Vector2(...p)));
    add(group, new T.ExtrudeGeometry(shape, { depth, bevelEnabled: false }), color, 0, 0, z);
  }
  function walls(...runs) {
    for (const r of runs) {
      box(shell, wall, ...r, 1060);
      box(shell, cap, ...r, 40, 1060);
    }
  }
  function glass(x, y, u, v) {
    box(shell, '#95cdd1', x, y, u, v, 260);
    box(shell, '#347d84', x, y, u, v, 26, 260);
  }
  function joinery(x, y, u, v, h = 900) {
    box(fit, wood, x, y, u, v, h - 40);
    box(fit, stone, x - 8, y - 8, u + 8, v + 8, 40, h - 40);
  }
  function basin(x, y, u, v, z) {
    box(fit, '#fdfdfc', x, y, u, v, 30, z);
    box(fit, '#9fbcbf', x + 60, y + 60, u - 60, v - 60, 8, z + 30);
  }
  function toilet(x, y, angle) {
    const g = new T.Group();
    fit.add(g);
    g.position.set(x, y, 0);
    g.rotation.z = angle;
    box(g, stone, -180, -305, 180, -145, 780);
    const bowl = add(g, new T.CylinderGeometry(182, 145, 430, 32), '#ffffff', 0, 80, 220);
    bowl.rotation.x = Math.PI / 2;
    bowl.scale.z = 1.28;
    const rim = add(g, new T.CylinderGeometry(119, 119, 10, 32), '#a9c5c9', 0, 80, 440);
    rim.rotation.x = Math.PI / 2;
    rim.scale.z = 1.3;
  }
  const floor = (...r) => box(shell, '#ecdac1', ...r, 90, -95);
  const tile = (...r) => box(shell, wet, ...r, 4, -5);
  // Solids between selected S06 wall faces, broken at openings. The CAD layer
  // beneath remains available independently to check the simplified jambs.
  floor(0, 0, 5470.5, index ? 18442 : 15912);
  walls(
    [0, 0, 262.3, 147],
    [1212.3, 0, 2533.5, 147],
    [4433.5, 0, 5470.5, 147],
    [0, 147, 207.5, 11445],
    [5323.5, 147, 5470.5, 7675],
    [1557.5, 147, 1677.5, 2429],
    [1557.5, 3379, 1677.5, 6205],
    [1557.5, 7155, 1677.5, 7555],
    [1677.5, 3771, 5323.5, 3891],
    [207.5, 7555, 377.5, 7675],
    [1347.5, 7555, 5323.5, 7675],
  );
  glass(2533.5, 35, 4433.5, 112);
  for (const p of [
    [
      [4240.5, 3771],
      [5323.5, 2700],
      [5323.5, 3771],
    ],
    [
      [4232.5, 7675],
      [5470.5, 7675],
      [5470.5, 8937],
      [5347.5, 8937],
    ],
  ])
    prism(shell, '#907c6c', p, 0, 1100);
  joinery(1677.5, 147, 2280.5, 2203.2, 1040);
  joinery(3267.3, 6952, 5323.5, 7555, 1040);
  const labels = [
    ['Front bedroom', 3500, 1900],
    ['Second bedroom', 3480, 5410],
    ['Living', 2530, 9470],
  ];
  if (!index) {
    floor(5470.5, 9960, 8341.5, 10409);
    floor(5470.5, 10409, 8953, 18442);
    tile(3571.5, 11445, 5485.5, 15710);
    walls(
      [5347.5, 8937, 5470.5, 10207],
      [5470.5, 9960, 5917.5, 10082],
      [7777.5, 9960, 8341.5, 10082],
      [8121.5, 10082, 8341.5, 10409],
      [8121.5, 10409, 8953, 10629],
      [8697.5, 10629, 8953, 18242],
      [5470.5, 10082, 5587.5, 10207],
      [5347.5, 11130, 5587.5, 11325],
      [207.5, 11325, 2407.5, 11445],
      [3417.5, 11325, 5485.5, 11445],
      [0, 11445, 194.5, 12875],
      [0, 14215, 194.5, 15710],
      [2271.5, 11445, 2364.5, 11635],
      [2271.5, 12640, 2364.5, 15710],
      [3464.5, 11445, 3571.5, 12248],
      [3464.5, 13253, 3571.5, 15710],
      [3571.5, 12128, 5485.5, 12248],
      [3571.5, 14512, 3676.5, 14632],
      [4681.5, 14512, 5485.5, 14632],
      [5485.5, 11325, 5587.5, 15912],
      [0, 15710, 234.5, 15912],
      [2176.5, 15710, 2365, 15912],
      [3370, 15710, 3893.5, 15912],
      [5123.5, 15710, 5485.5, 15912],
      [5460, 15912, 5587.5, 18242],
      [5460, 18242, 6175, 18442],
      [8105, 18242, 8953, 18442],
    );
    glass(60, 12875, 135, 14215);
    glass(234.5, 15770, 2176.5, 15850);
    glass(3893.5, 15770, 5123.5, 15850);
    glass(6175, 18300, 8105, 18380);
    joinery(3571.5, 13425, 3960, 14470);
    basin(4765.5, 13012, 5485.5, 14512, 500);
    box(fit, stone, 4765.5, 13012, 5485.5, 14512, 500);
    toilet(5175, 15171, Math.PI / 2);
    labels.push(
      ['Study', 1200, 13700],
      ['Bath / laundry', 4460, 13580],
      ['Dining', 7010, 12200],
      ['Kitchen', 7100, 16500],
    );
  } else {
    floor(5470.5, 8737, 8953, 18442);
    tile(3571.5, 13047, 5485.5, 16227);
    tile(3557.5, 16319, 5460, 18242);
    walls(
      [5470.5, 8737, 5692.4, 8937],
      [8062.5, 8737, 8953, 8937],
      [8697.5, 8937, 8953, 18242],
      [0, 11445, 194.5, 16177],
      [0, 18142, 194.5, 18242],
      [1382.5, 11325, 5587.5, 11445],
      [2864.5, 11445, 2971.5, 12045],
      [5485.5, 11445, 5587.5, 12045],
      [194.5, 12955, 377.5, 13047],
      [1382.5, 12955, 3571.5, 13047],
      [4576.5, 12955, 5587.5, 13047],
      [3464.5, 13047, 3571.5, 16319],
      [3464.5, 16319, 3557.5, 17332],
      [3571.5, 16227, 5485.5, 16319],
      [5485.5, 13047, 5587.5, 16319],
      [5460, 16319, 5587.5, 18242],
      [0, 18242, 300, 18442],
      [2265, 18242, 3708.6, 18442],
      [4773.6, 18242, 6187.5, 18442],
      [8055, 18242, 8953, 18442],
      [8562.5, 11325, 8697.5, 14477],
    );
    glass(5692.4, 8797, 8062.5, 8877);
    glass(60, 16177, 135, 18142);
    glass(300, 18300, 2265, 18380);
    glass(3708.6, 18300, 4773.6, 18380);
    for (const x of [1382.5, 2864.5]) joinery(x, 13047, x + 600, 14247, 1040);
    joinery(1382.5, 11445, 2864.5, 12045);
    joinery(2971.5, 11445, 5485.5, 12045);
    basin(4885, 11445, 5485, 12045, 900);
    box(fit, wood, 1434.5, 14827, 3464.5, 16657, 300);
    box(fit, '#fff9ec', 1434.5, 14827, 3464.5, 16657, 240, 300);
    box(fit, '#779895', 1434.5, 14827, 2630, 16657, 35, 540);
    for (const y of [14935, 15795]) box(fit, '#ffffff', 2930, y, 3370, y + 735, 115, 540);
    box(fit, stone, 3685.5, 15377, 5385.5, 16127, 500);
    basin(3685.5, 15377, 5385.5, 16127, 500);
    toilet(5180, 14827, Math.PI / 2);
    toilet(4059, 16624, 0);
    prism(
      fit,
      '#779fa1',
      [
        [4560, 16319],
        [5460, 16319],
        [5460, 17219],
        [4960, 17219],
        [4560, 16819],
      ],
      0,
      55,
    );
    for (const [x, y] of [
      [4991.5, 13354],
      [4966, 17219],
    ]) {
      joinery(x, y, x + 494, y + 1023);
      basin(x + 40, y + 200, x + 454, y + 823, 900);
    }
    for (const x of [5587.5, 8062.5]) joinery(x, 14477, x + 600, 18242);
    basin(5650, 16190, 6130, 16960, 900);
    box(fit, cap, 8096, 16106, 8602, 16712, 22, 900);
    for (const x of [8230, 8460])
      for (const y of [16320, 16555]) {
        const disc = add(fit, new T.CylinderGeometry(83, 83, 10, 24), '#87a1a3', x, y, 925);
        disc.rotation.x = Math.PI / 2;
      }
    // Unlabelled A-FIXT rectangle: do not interpret as fitted kitchen joinery.
    box(fit, wood, 7283.9, 11767, 8283.9, 13967, 65, 710);
    for (const x of [7380, 8120]) for (const y of [11867, 13800]) box(fit, cap, x, y, x + 65, y + 65, 710);
    labels.push(
      ['Primary', 1800, 15600],
      ['Ensuite', 4450, 17520],
      ['Bathroom', 4450, 14100],
      ['Laundry', 3970, 11800],
      ['Dining', 6780, 12100],
      ['Kitchen', 7090, 16500],
    );
  }
  const lines = new Map();
  for (const [layer, points] of paths) {
    if (!lines.has(layer)) lines.set(layer, []);
    const list = lines.get(layer);
    for (let i = 1; i < points.length; i++) list.push(...points[i - 1], 3, ...points[i], 3);
  }
  for (const [layer, list] of lines) {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(list, 3));
    const obj = new T.LineSegments(
      g,
      new T.LineBasicMaterial({
        color: layer.startsWith('A-WALL') ? '#1b3b43' : layer === 'A-DOORS' ? '#15746a' : '#876043',
      }),
    );
    obj.name = layer;
    trace.add(obj);
  }
  return {
    scene,
    root,
    fit,
    shell,
    trace,
    labels: labels.map(([name, x, y]) => {
      const el = document.createElement('span');
      el.className = 'tag';
      el.textContent = name;
      target.append(el);
      return [el, new T.Vector3(x / 1000, 1.15, -y / 1000)];
    }),
  };
}
const models = layouts.map(cutaway);
const titles = models.map((_, i) => {
  const el = document.createElement('div');
  el.className = 'title';
  el.innerHTML = i ? 'Proposed<small>FINAL LAYOUT</small>' : 'Existing<small>CURRENT HOUSE</small>';
  target.append(el);
  return el;
});
let mode = 'both',
  preset = 'house';
// Both panels share a single orthographic camera, datum, zoom and target.
function panel() {
  const split = mode === 'both',
    stacked = split && canvas.clientWidth <= 760;
  return {
    stacked,
    w: canvas.clientWidth / (split && !stacked ? 2 : 1),
    h: canvas.clientHeight / (stacked ? 2 : 1),
  };
}
function draw() {
  const { w, h, stacked } = panel();
  const split = mode === 'both';
  const divider = $('#divider');
  divider.hidden = !split;
  divider.style.cssText = stacked ? 'top:50%;width:100%;height:1px' : 'left:50%;height:100%;width:1px';
  models.forEach(({ scene, fit, shell, trace, labels }, i) => {
    const show = split || Number(mode) === i,
      x = split && !stacked ? i * w : 0,
      y = stacked ? i * h : 0;
    titles[i].hidden = !show;
    titles[i].style.left = x + 16 + 'px';
    titles[i].style.top = y + 10 + 'px';
    for (const [el] of labels) el.hidden = true;
    if (!show) return;
    shell.visible = !$('#cad')?.checked;
    fit.visible = shell.visible && $('#fit').checked;
    for (const item of trace.children)
      item.visible = $('#fit').checked || !['A-FIXT', 'A-JOINERY'].includes(item.name);
    renderer.setViewport(x, canvas.clientHeight - y - h, w, h);
    renderer.setScissor(x, canvas.clientHeight - y - h, w, h);
    renderer.render(scene, camera);
    const used = [];
    if ($('#labels').checked)
      for (const [el, point] of labels) {
        const p = point.clone();
        if (!shell.visible) p.y = 0;
        p.project(camera);
        const left = (w * (p.x + 1)) / 2,
          top = (h * (1 - p.y)) / 2;
        if (
          left < 40 ||
          left > w - 40 ||
          top < 46 ||
          top > h - 14 ||
          used.some(([a, b]) => Math.abs(a - left) < 78 && Math.abs(b - top) < 23)
        )
          continue;
        el.hidden = false;
        el.style.left = x + left + 'px';
        el.style.top = y + top + 'px';
        used.push([left, top]);
      }
  });
}
const views = {
  house: [4.45, 9.35, 0.53, 1.05, 19, 22],
  rear: [4.45, 13.85, 0.24, 1.06, 13, 13],
  plan: [4.45, 9.35, 0, 1.5707, 10.5, 22.5],
  suite: [2.9, 15, -0.28, 1.1, 9, 10.5],
  kitchen: [6.65, 14, 0.35, 1.04, 10, 13.4],
};
function resize() {
  const { w, h } = panel(),
    [, , , , width, height] = views[preset];
  const span = Math.max((width * h) / w, height) / 2;
  renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
  Object.assign(camera, { left: (-span * w) / h, right: (span * w) / h, top: span, bottom: -span });
  camera.updateProjectionMatrix();
  draw();
}
function pose(name) {
  preset = name;
  const [x, y, a, t] = views[name];
  controls.target.set(x, 0.45, -y);
  camera.position
    .copy(controls.target)
    .add(new T.Vector3(Math.sin(a) * Math.cos(t), Math.sin(t), Math.cos(a) * Math.cos(t)).multiplyScalar(40));
  camera.zoom = 1;
  controls.update();
  resize();
  for (const b of all('[data-view]')) b.setAttribute('aria-pressed', b.dataset.view === name);
}
for (const b of all('[data-mode]'))
  b.onclick = () => {
    mode = b.dataset.mode;
    for (const q of all('[data-mode]')) q.setAttribute('aria-pressed', b === q);
    resize();
  };
for (const b of all('[data-view]')) b.onclick = () => pose(b.dataset.view);
for (const el of all('input')) el.onchange = draw;
for (const [id, factor] of [
  ['#plus', 1.25],
  ['#minus', 0.8],
])
  $(id).onclick = () => {
    camera.zoom = T.MathUtils.clamp(camera.zoom * factor, controls.minZoom, controls.maxZoom);
    camera.updateProjectionMatrix();
    draw();
  };
if (typeof PUBLIC_REVIEW === 'undefined' || !PUBLIC_REVIEW) for (const b of all('[data-download]'))
  b.onclick = async () => {
    const group = models[Number(b.dataset.download)].root.clone();
    group.traverse((obj) => (obj.visible = true));
    const bytes = await new GLTFExporter().parseAsync(group, { binary: true });
    const a = document.createElement('a');
    a.download = group.name + '-cutaway.glb';
    a.href = URL.createObjectURL(new Blob([bytes], { type: 'model/gltf-binary' }));
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
controls.addEventListener('change', draw);
new ResizeObserver(resize).observe(target);
function openPreset() {
  const [layout, view] = location.hash.slice(1).split('/');
  const modes = {existing: '0', proposed: '1', compare: 'both'};
  const next = Object.hasOwn(modes, layout) ? modes[layout] : 'both';
  $(`[data-mode="${next}"]`).click();
  pose(Object.hasOwn(views, view) ? view : 'house');
}
openPreset();
window.addEventListener('hashchange', openPreset);
if (typeof PUBLIC_REVIEW !== 'undefined' && PUBLIC_REVIEW) {
  target.classList.add('ready');
  canvas.addEventListener('webglcontextlost', () => target.classList.remove('ready'));
  canvas.addEventListener('webglcontextrestored', () => {target.classList.add('ready');resize()});
}
