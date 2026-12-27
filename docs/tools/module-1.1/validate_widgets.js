const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert');

const root = path.resolve(__dirname, '../../source/_static/interactive/module-1.1');

// 1. Validate score-calculator.html
function testScoreCalculator() {
  const html = fs.readFileSync(path.join(root, 'score-calculator.html'), 'utf8');
  const elements = new Map();
  function mkEl(attrs = {}) {
    return {
      value: attrs.value || '',
      checked: 'checked' in attrs,
      disabled: 'disabled' in attrs,
      max: attrs.max || '',
      className: attrs.class || '',
      textContent: '',
      style: {},
      listeners: {},
      addEventListener(t, cb) { this.listeners[t] = cb; },
    };
  }
  for (const m of html.matchAll(/<(input|button|select|output|strong|div|p)\b([^>]*)>/g)) {
    const attrs = {};
    for (const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g)) attrs[a[1]] = a[2] || '';
    if (attrs.id) elements.set(attrs.id, mkEl(attrs));
  }
  const selOpt = html.match(/<select[^>]*id="course"[^>]*>([\s\S]*?)<\/select>/);
  if (selOpt) {
    const selected = selOpt[1].match(/<option[^>]*value="([^"]*)"[^>]*selected/);
    if (selected) elements.get('course').value = selected[1];
  }
  const document = { getElementById: (id) => { assert(elements.has(id), 'missing #' + id); return elements.get(id); } };
  vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], { document, console });
  const get = (id) => elements.get(id);
  const set = (id, v) => { get(id).value = String(v); (get(id).listeners.input || get(id).listeners.change)(); };

  // Default: W12 Normal
  assert.equal(get('base').textContent, '110');
  assert.equal(get('score').textContent, '162.01');
  assert.equal(get('slope').textContent, '0.367');
  assert.equal(get('verdict').className, 'verdict ok');

  // Drop 1 checkpoint preset
  get('miss1').listeners.click();
  assert.equal(get('base').textContent, '70');
  assert.equal(get('score').textContent, '103.10');
  assert.equal(get('verdict').className, 'verdict bad');

  // Reset -> Hard W12
  get('reset').listeners.click();
  assert.equal(get('score').textContent, '162.01');
  set('course', 10);
  set('time', 200.81);
  assert.equal(get('base').textContent, '130');
  assert.equal(get('score').textContent, '172.98');

  // Very hard W12
  set('course', 12);
  set('time', 223.72);
  assert.equal(get('base').textContent, '150');
  assert.equal(get('score').textContent, '188.14');
}

// 2. Validate labs-reveal.html
function testLabsReveal() {
  const html = fs.readFileSync(path.join(root, 'labs-reveal.html'), 'utf8');
  const elements = new Map();
  for (const m of html.matchAll(/<(button|div)\b([^>]*)>/g)) {
    const attrs = {};
    for (const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g)) attrs[a[1]] = a[2] || '';
    if (attrs.id) elements.set(attrs.id, { hidden: 'hidden' in attrs, textContent: '' });
  }
  const document = { getElementById: (id) => { assert(elements.has(id), 'missing #' + id); return elements.get(id); } };
  vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], { document, console });
  for (let i = 0; i < 6; i++) {
    assert.equal(elements.get('answer' + i).hidden, true);
    elements.get('reveal' + i).onclick();
    assert.equal(elements.get('answer' + i).hidden, false);
  }
  elements.get('reset').onclick();
  for (let i = 0; i < 6; i++) assert.equal(elements.get('answer' + i).hidden, true);
}

// 3. Validate checkpoint-quiz.html
function testQuiz() {
  const html = fs.readFileSync(path.join(root, 'checkpoint-quiz.html'), 'utf8');
  let inputs = [];
  function mkNode(tag) {
    return {
      tag, className: '', textContent: '', disabled: false, value: '', name: '', type: '',
      listeners: {}, children: [],
      addEventListener(t, cb) { this.listeners[t] = cb; },
      append(...cs) { this.children.push(...cs); },
      replaceChildren() { this.children = []; if (tag === 'fieldset') inputs = []; },
      querySelectorAll(sel) { return sel === 'input' ? inputs : []; },
    };
  }
  const ids = ['progress', 'questions', 'feedback', 'reset', 'next'];
  const map = new Map(ids.map((id) => [id, mkNode(id === 'questions' ? 'fieldset' : 'div')]));
  const document = {
    getElementById: (id) => map.get(id),
    createElement: (tag) => { const n = mkNode(tag); if (tag === 'input') inputs.push(n); return n; },
  };
  vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], { document, console });
  const answers = [1, 1, 0, 2, 1, 2];
  for (const ans of answers) {
    inputs[ans].listeners.change();
    map.get('next').listeners.click(); // check answer
    assert(map.get('feedback').className.includes('ok'), 'expected correct feedback');
    map.get('next').listeners.click(); // next / show results
  }
  assert(map.get('feedback').textContent.includes('6 / 6'), 'expected 6 / 6 final score');
  map.get('reset').listeners.click();
  assert(map.get('progress').textContent.includes('Question 1 of 6'));
}

testScoreCalculator();
testLabsReveal();
testQuiz();
console.log('PASS: all 3 Module 1.1 widgets verified in Node (score-calculator, labs-reveal, checkpoint-quiz).');
