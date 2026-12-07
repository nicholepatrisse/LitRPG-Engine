const status = document.querySelector('#copy-status');
let notice;

function report(message) {
  status.textContent = message;
  clearTimeout(notice);
  notice = setTimeout(() => { status.textContent = ''; }, 4500);
}

async function copy(button) {
  const source = document.getElementById(button.dataset.copy);
  if (!source) return;
  const text = source.textContent.trim();
  try {
    if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
    await navigator.clipboard.writeText(text);
    report('Copied to clipboard.');
  } catch {
    if (source.closest('details')) source.closest('details').open = true;
    source.focus({ preventScroll: true });
    const range = document.createRange();
    range.selectNodeContents(source);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    report('Text selected. Use your device’s Copy command.');
  }
}

for (const button of document.querySelectorAll('[data-copy]')) {
  button.addEventListener('click', () => copy(button));
}
