'use strict';
const menu = document.querySelector('.menu-toggle');
const nav = document.getElementById('nav-links');
function setMenu(open) {
  nav.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
  menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
}
menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') { setMenu(false); menu.focus(); } });
const copy = document.getElementById('copy-url');
const url = document.getElementById('bundle-url');
const status = document.getElementById('copy-status');
// Resolve the actual deployed path, including capitalization, rather than guessing.
if (location.hostname.toLowerCase() === 'masonstudios.github.io') {
  url.textContent = new URL('kettu-v3.0.0.js', document.baseURI).href;
}
copy.addEventListener('click', async () => {
  try {
    if (!navigator.clipboard) throw new Error('Clipboard unavailable');
    await navigator.clipboard.writeText(url.textContent.trim());
    status.textContent = 'Bundle URL copied to clipboard.';
  } catch (_) {
    const range = document.createRange();
    range.selectNodeContents(url);
    const selection = window.getSelection();
    selection.removeAllRanges(); selection.addRange(range);
    status.textContent = 'URL selected. Use your device’s Copy command.';
  }
});

document.querySelectorAll('[data-copy]').forEach(button => button.addEventListener('click', async () => {
  const target = document.getElementById(button.dataset.copy);
  if (!target) return;
  try { await navigator.clipboard.writeText(target.textContent.trim()); button.textContent = 'Copied'; }
  catch (_) { const range = document.createRange(); range.selectNodeContents(target); const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range); button.textContent = 'Selected'; }
}));
