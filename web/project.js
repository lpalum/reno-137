// Pages links to reviewed repository files. An offline checkout uses local siblings.
const $ = id => document.getElementById(id);
const base = document.body.dataset.files || (location.protocol === 'file:'
  ? (location.pathname.endsWith('/build/pages/project.html') ? '../../' : '../')
  : 'https://github.com/lpalum/reno-137/raw/refs/heads/main/');
function download(a, file) {
  a.href = base + file;
  a.download = file.split('/').pop();
}
for (const a of document.querySelectorAll('[data-file]')) download(a, a.dataset.file);
function add(parent, tag, text) {
  const el = document.createElement(tag);
  el.textContent = text;
  parent.append(el);
  return el;
}
function render() {
  const query = $('query').value.trim().toLowerCase();
  const stage = $('stage').value;
  const table = $('register');
  table.replaceChildren();
  for (const row of projectData.drawings) {
    const files = Object.entries(row.files);
    if ($('available').checked && !files.length) continue;
    if (stage && ![stage, 'All'].includes(row.stage)) continue;
    const cells = [row.id, row.title, row.stage, row.target_scale, [row.revision, row.status].filter(Boolean).join(' · ')];
    if (!cells.join(' ').toLowerCase().includes(query)) continue;
    const tr = table.insertRow();
    for (const value of cells) tr.insertCell().textContent = value;
    const cell = tr.insertCell();
    if (!files.length) cell.textContent = '—';
    for (const [name,file] of files) {
      const a = add(cell,'a', name + ' ↓');
      a.setAttribute('aria-label', `${row.id} ${name} DXF`);
      download(a,file);
    }
  }
  $('count').textContent = `${table.rows.length} of ${projectData.drawings.length} sheets`;
}
for (const id of ['query','stage','available']) $(id).oninput = render;
$('reset').onclick = () => {
  $('query').value = $('stage').value = '';
  $('available').checked = false;
  render();
};
render();
for (const row of projectData.selections) {
  const card = add($('choices'),'article','');
  add(card,'div',`${row.id} / ${row.status}`).className = 'eyebrow';
  add(card,'h3',row.area);
  add(card,'strong',row.decision);
  add(card,'p',row.check + '.');
  add(card,'small',`${row.drawing} · ${row.requirement}`);
}
