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
