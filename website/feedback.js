const form = document.querySelector('#player-feedback');
const status = document.querySelector('#feedback-status');

form.addEventListener('submit', event => {
  event.preventDefault();
  const answers = new FormData(form);
  const fields = [...form.querySelectorAll('[name]')];
  const text = [
    '# LitRPG Engine playtest feedback',
    '',
    'Version: ' + form.dataset.version,
    '',
    ...fields.flatMap(field => {
      const value = String(answers.get(field.name) || '').trim();
      return value ? [field.labels[0].textContent.trim(), value, ''] : [];
    }),
  ].join('\n');
  const url = URL.createObjectURL(new Blob([text], { type: 'text/plain;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'LitRPG-Engine-Feedback.txt';
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  status.textContent = 'Feedback downloaded. Share the file privately with your playtest contact.';
});

form.querySelector('button[type="submit"]').disabled = false;
