// Run both reviewed pages' actual inline scripts with an in-memory DOM and clipboard.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

function page(html, system, saved) {
  const elements = {};
  for (const id of ['cmd', 'theme', 'copy']) {
    elements[id] = { addEventListener(name, fn) { this[name] = fn; } };
  }
  elements.cmd.textContent = html.match(/<code id="cmd">([^<]+)<\/code>/)[1];
  const root = new Map();
  const document = {
    documentElement: {
      getAttribute: key => root.get(key) ?? null,
      setAttribute: (key, val) => root.set(key, val),
      removeAttribute: key => root.delete(key),
    },
    getElementById: id => elements[id],
    createRange: () => ({ selectNodeContents: node => { assert.equal(node, elements.cmd); } }),
  };
  const storage = new Map([['st-theme', saved]]);
  const localStorage = {
    getItem: key => storage.get(key), setItem: (key, val) => storage.set(key, val),
    removeItem: key => storage.delete(key),
  };
  const mq = { matches: system === 'dark', addEventListener() {} };
  let copied, selected = false;
  const navigator = { clipboard: { writeText: async text => { copied = text; } } };
  const context = vm.createContext({
    document, localStorage, window: { matchMedia: () => mq }, navigator,
    getSelection: () => ({ removeAllRanges() {}, addRange() { selected = true; } }),
    setTimeout() {},
  });
  for (const [, code] of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) {
    vm.runInContext(code, context, { timeout: 1000 });
  }
  return {
    mode: () => root.get('data-theme'),
    click: () => elements.theme.click(),
    preference: () => storage.get('st-theme'),
    async checkCopy() {
      const btn = elements.copy;
      await btn.click({ currentTarget: btn });
      assert.equal(copied, 'npx skills add flashfrogluo/second-take');
      assert.equal(selected, false);
      navigator.clipboard = undefined;
      await btn.click({ currentTarget: btn });
      assert.equal(selected, true);
    },
  };
}

for (const filename of ['index.html', 'index-en.html']) {
  const html = readFileSync(new URL('../docs/' + filename, import.meta.url), 'utf8');
  for (const system of ['dark', 'light']) {
    const ui = page(html, system);
    assert.equal(ui.mode(), undefined);
    for (const target of [system === 'dark' ? 'light' : 'dark', system, undefined]) {
      ui.click();
      assert.equal(ui.mode(), target, filename + ' on ' + system + ' system');
      assert.equal(ui.preference(), target);
      assert.equal(page(html, system, target).mode(), target);
    }
    await ui.checkCopy();
  }
}
