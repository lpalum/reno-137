'use strict';

const tool = document.querySelector('#aisle-tool');
const format = number => number.toLocaleString('en-AU');
function recalculate() {
  const width = tool.querySelector('#width').valueAsNumber;
  const depth = tool.querySelector('#depth').valueAsNumber;
  const door = tool.querySelector('#door').checked ? 600 : 0;
  const gap = width - 2 * depth - door;
  tool.querySelector('#width-value').value = format(width);
  tool.querySelector('#depth-value').value = format(depth);
  tool.querySelector('#gap').value = `${format(gap)} mm`;
  tool.querySelector('#math').textContent = `${format(width)} − ${depth} − ${depth} − ${door} = ${format(gap)} mm`;
  tool.querySelectorAll('.aisle div').forEach((part, i) => {
    part.style.width = `${100 * (i === 1 ? door : depth) / width}%`;
  });
}
tool.addEventListener('input', recalculate);
tool.addEventListener('reset', () => requestAnimationFrame(recalculate));
recalculate();

const options = document.querySelectorAll('[data-option]');
for (const option of options) {
  option.addEventListener('click', () => {
    const choice = option.dataset.option;
    const image = document.querySelector('#option-view');
    image.src = `option-${choice}.jpg`;
    image.alt = choice === 'a' ? 'Bedroom in the middle, family bathroom and laundry at the back' : 'Bedroom at the back, family bathroom and laundry in the middle';
    document.querySelector('#option-caption').textContent = choice === 'a'
      ? 'A · The family bathroom and laundry take the rear addition.'
      : 'B · The main bedroom and its private bathroom take the rear addition.';
    for (const tab of options) tab.setAttribute('aria-pressed', tab === option);
  });
}

for (const [index, request] of document.querySelectorAll('.request').entries()) {
  const button = document.createElement('button');
  button.className = 'copy-request';
  button.textContent = 'Copy request';
  button.setAttribute('aria-label', `Copy request ${index + 1}`);
  const status = document.createElement('span');
  status.setAttribute('role', 'status');
  button.replaceChildren(status);
  status.textContent = 'Copy request';
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(request.textContent.trim());
      status.textContent = 'Copied';
      setTimeout(() => {status.textContent = 'Copy request';}, 1800);
    } catch {
      window.prompt('Copy this request:', request.textContent.trim());
    }
  });
  request.after(button);
}
