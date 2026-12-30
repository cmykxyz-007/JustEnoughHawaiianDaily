'use strict';
(() => {
  const byId = id => document.getElementById(id);
  const copy = byId('copy'), open = byId('open'), instructions = byId('instructions');
  const address = byId('address'), result = byId('result');
  const feeds = {daily: '@@BASE@@subscribe/daily.ics', weekly: '@@BASE@@subscribe/weekly.ics'};
  const pace = () => byId('weekly').checked ? 'weekly' : 'daily';
  function select() {
    const chosen = pace();
    address.value = feeds[chosen];
    byId('address-label').textContent = (chosen === 'daily' ? 'Daily' : 'Weekly') + ' calendar link';
    open.href = feeds[chosen].replace('https:', 'webcal:');
    byId('action').textContent = `Subscribe ${chosen} in Calendar`;
    byId('explain').textContent = `Confirm the ${chosen} subscription in your calendar app. No email address needed.`;
    result.textContent = '';
  }
  document.querySelectorAll('input[name="pace"]').forEach(el => el.addEventListener('change', select));
  window.addEventListener('pageshow', select);
  copy.addEventListener('click', async () => {
    const chosen = pace();
    instructions.open = true;
    try {
      await navigator.clipboard.writeText(feeds[chosen]);
      if (pace() !== chosen) return;
      result.textContent = `Copied the ${chosen} link. Paste it into your calendar to finish.`;
    } catch {
      if (pace() !== chosen) return;
      address.focus();
      address.select();
      result.textContent = 'Select and copy the link below, then paste it into your calendar.';
    }
  });
  address.addEventListener('click', () => address.select());
  copy.hidden = false;
  select();
  byId('chooser').hidden = false;
})();
