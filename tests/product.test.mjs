/* Which page a fault of tools/browser/product.mjs is told of: node --test tests/product.test.mjs. The browser is made up, so it needs none. */
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {fileURLToPath} from 'node:url';
import product from '../tools/browser/product.mjs';

/* Every context says who it is: its page tells one error of its own while another part is at work, and then its part breaks off. */
async function told({evaluate}) {
  const all = [], open = new Set(); let made = 0, most = 0;
  const later = () => new Promise(done => setTimeout(done, 1));
  const newContext = async () => {
    const id = ++made, on = {}, context = {id, close: async () => { open.delete(id); }};
    open.add(id); most = Math.max(most, open.size);
    const page = new Proxy({}, {get: (_, what) => what === 'then' ? undefined : () => {
      const said = answer(what); said.catch(() => {}); return said;     // a part that broke off waits for no more of its answers
    }});
    const answer = async what => {
      await later();
      if (what === 'goto') setTimeout(() => on.pageerror({message: `error of ${id}`}), 0);
      if (what === 'evaluate') return evaluate(id);
      if (what !== 'goto' && what !== 'addInitScript' && what !== 'waitForFunction') throw new Error(`broke off in ${id}`);
    };
    context.newPage = async () => new Proxy({setDefaultTimeout() {}, on: (event, work) => { on[event] = work; }}, {get: (own, what) => own[what] ?? page[what]});
    return context;
  };
  await product({browser: {newContext}, engine: 'chromium', address: 'http://x', folder: fileURLToPath(new URL('..', import.meta.url)), say: (text, context) => all.push([text, context?.id])});
  return {all, made, most};
}

test('an error of a page and a part that breaks off come with their own context', async () => {
  const {all, made, most} = await told({evaluate: id => { throw new Error(`broke off in ${id}`); }});
  assert.equal(most, 2);
  for (const what of ['error of', 'broke off in']) {
    const those = all.filter(([text]) => text.includes(what));
    assert.ok(those.length > made / 2, `${those.length} of ${made}`);
    for (const [text, id] of those) assert.equal(Number(text.match(/(\d+)$/)[1]), id, text);
  }
});

test('a fault that a part finds comes with the context of that part', async () => {
  const {all} = await told({evaluate: id => ({pictures: `seen by ${id}`})});
  const found = all.filter(([text]) => text.includes('seen by'));
  assert.ok(found.length);
  for (const [text, id] of found) assert.equal(Number(text.match(/seen by (\d+)/)[1]), id, text);
  for (const [text, id] of all) assert.ok(id, `${text} names no context`);
});
