const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const test = require('node:test');

class Element {
  constructor() {
    this.dataset = {};
    this.children = [];
    this.attributes = {};
    this._text = '';
    this.classList = {
      add: (...names) => { this.classes ??= new Set(); names.forEach((name) => this.classes.add(name)); },
      remove: (...names) => { this.classes ??= new Set(); names.forEach((name) => this.classes.delete(name)); },
    };
  }
  get textContent() { return this._text || this.children.map((child) => child.textContent).join(''); }
  set textContent(value) { this._text = String(value); this.children = []; }
  replaceChildren(fragment) { this._text = ''; this.children = fragment.children; }
  setAttribute(name, value) { this.attributes[name] = value; }
}

function makeClock(startTime) {
  const realDate = Date;
  let now = startTime;
  let nextTimerId = 1;
  const timers = new Map();
  const events = new Map();
  const elements = {
    clock: new Element(),
    'menubar-clock': new Element(),
    date: new Element(),
  };
  const document = {
    hidden: false,
    getElementById: (id) => elements[id],
    createDocumentFragment: () => ({ children: [], append(child) { this.children.push(child); } }),
    createElement: () => new Element(),
    addEventListener: (name, callback) => events.set(name, callback),
  };
  class FakeDate extends realDate {
    constructor(...args) { super(...(args.length ? args : [now])); }
    static now() { return now; }
  }
  const window = {
    setTimeout(callback, delay) { const id = nextTimerId++; timers.set(id, { callback, at: now + delay }); return id; },
    clearTimeout(id) { timers.delete(id); },
    addEventListener: (name, callback) => events.set(name, callback),
  };
  function advance(milliseconds) {
    const end = now + milliseconds;
    while (true) {
      const due = [...timers.entries()].filter(([, timer]) => timer.at <= end).sort((a, b) => a[1].at - b[1].at)[0];
      if (!due) break;
      const [id, timer] = due;
      timers.delete(id);
      now = timer.at;
      timer.callback();
    }
    now = end;
  }
  const source = fs.readFileSync(path.join(__dirname, '..', 'docs', 'app.js'), 'utf8');
  vm.runInNewContext(source, { Date: FakeDate, Intl, document, window });
  return { elements, document, events, timers, advance, get now() { return now; } };
}

test('clock aligns to real second boundaries and crosses IST midnight', () => {
  const clock = makeClock(Date.UTC(2026, 10, 30, 18, 29, 59, 700));
  assert.equal(clock.elements.clock.textContent, '23:59:59');
  assert.equal(clock.elements['menubar-clock'].textContent, 'Mon Nov 30 23:59:59');
  assert.equal(clock.timers.values().next().value.at - clock.now, 300);

  clock.advance(300);
  assert.equal(clock.elements.clock.textContent, '00:00:00');
  assert.equal(clock.elements['menubar-clock'].textContent, 'Tue Dec 01 00:00:00');
  assert.equal(clock.elements.date.textContent, 'Tuesday, 1 December 2026');

  clock.advance(60_000);
  assert.equal(clock.elements.clock.textContent, '00:01:00');
});

test('clock stops while hidden and catches up immediately on return', () => {
  const clock = makeClock(Date.UTC(2026, 10, 30, 18, 29, 59, 900));
  clock.document.hidden = true;
  clock.events.get('visibilitychange')();
  assert.equal(clock.timers.size, 0);

  clock.advance(10_000);
  assert.equal(clock.elements.clock.textContent, '23:59:59');
  clock.document.hidden = false;
  clock.events.get('visibilitychange')();
  assert.equal(clock.elements.clock.textContent, '00:00:09');
  assert.ok(clock.events.has('pageshow'));
  assert.ok(clock.events.has('focus'));
  assert.ok(clock.events.has('online'));
});
