(() => {
  const clock = document.getElementById('clock');
  const date = document.getElementById('date');
  if (!clock || !date) return;

  const timeFormat = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
  });
  const dateFormat = new Intl.DateTimeFormat('en-IN', {
    timeZone: 'Asia/Kolkata', weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
  });

  function tick() {
    const now = new Date();
    clock.textContent = timeFormat.format(now);
    date.textContent = dateFormat.format(now);
  }

  tick();
  window.setInterval(tick, 1000);
  document.addEventListener('visibilitychange', tick);
})();
