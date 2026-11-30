(() => {
  const clock = document.getElementById('clock');
  const menuClock = document.getElementById('menubar-clock');
  const date = document.getElementById('date');
  if (!clock || !menuClock || !date) return;

  const timeFormat = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
  });
  const menuFormat = new Intl.DateTimeFormat('en-US', {
    timeZone: 'Asia/Kolkata', weekday: 'short', month: 'short', day: '2-digit',
    hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
  });
  const dateFormat = new Intl.DateTimeFormat('en-IN', {
    timeZone: 'Asia/Kolkata', weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
  });

  let timerId = null;

  function setDigits(element, value) {
    if (element.dataset.value === value) return;

    const previous = Array.from(element.children, (child) => child.textContent);
    const fragment = document.createDocumentFragment();
    Array.from(value).forEach((character, index) => {
      const part = document.createElement('span');
      const isDigit = /\d/.test(character);
      part.className = isDigit ? 'clock-digit' : 'clock-mark';
      if (isDigit && previous[index] !== undefined && previous[index] !== character) {
        part.classList.add('digit-change');
      }
      part.textContent = character;
      fragment.append(part);
    });
    element.replaceChildren(fragment);
    element.dataset.value = value;
  }

  function stopTimer() {
    if (timerId !== null) {
      window.clearTimeout(timerId);
      timerId = null;
    }
  }

  function render() {
    stopTimer();
    const now = new Date();
    const timeText = timeFormat.format(now);
    const menuParts = Object.fromEntries(menuFormat.formatToParts(now).map(({ type, value }) => [type, value]));
    const menuText = `${menuParts.weekday} ${menuParts.month} ${menuParts.day} ${menuParts.hour}:${menuParts.minute}:${menuParts.second}`;

    setDigits(clock, timeText);
    setDigits(menuClock, menuText);
    date.textContent = dateFormat.format(now);
    clock.dateTime = now.toISOString();
    menuClock.dateTime = now.toISOString();
    clock.setAttribute('aria-label', `Current time in Bengaluru: ${timeText}`);
    menuClock.setAttribute('aria-label', `Bengaluru time: ${menuText}, India Standard Time`);

    if (!document.hidden) {
      const delay = 1000 - (Date.now() % 1000);
      timerId = window.setTimeout(render, delay);
    }
  }

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stopTimer();
    else render();
  });
  window.addEventListener('pageshow', render);
  window.addEventListener('focus', render);
  window.addEventListener('online', render);

  render();
})();
