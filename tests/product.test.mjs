/* Which page a fault of tools/browser/product.mjs is told of: node --test tests/product.test.mjs. The browser is made up, so it needs none. */
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {fileURLToPath} from 'node:url';
import product from '../tools/browser/product.mjs';

/* Every page tells one error of its own while another part is at work. Then what is asked of it is answered by "evaluate" or breaks off. */
const alone = {evaluate: id => { throw new Error(`broke off in ${id}`); }};
let parts;     // how many pages are asked for when each one comes
async function told({evaluate, start = () => {}, close = () => {}, refuse = () => false}) {
  const all = [], open = new Set(), gone = []; let made = 0, most = 0, lost = 0;
  const later = () => new Promise(done => setTimeout(done, 1));
  const newContext = async () => {
    if (refuse()) { lost++; await later(); throw new Error('no context'); }
    const id = ++made, on = {}, context = {id, close: async () => { open.delete(id); gone.push(id); close(id); }};
    open.add(id); most = Math.max(most, open.size);
    const answer = async what => {
      await later();
      if (what === 'addInitScript') start(what, id);
      if (what === 'goto') on.pageerror({message: `error of ${id}`});
      if (what === 'evaluate') return evaluate(id);
      if (what !== 'goto' && what !== 'addInitScript' && what !== 'waitForFunction') throw new Error(`broke off in ${id}`);
    };
    const page = {setDefaultTimeout() {}, on: (event, work) => { on[event] = work; }};
    context.newPage = async () => {
      await later(); start('newPage', id);
      return new Proxy(page, {get: (own, what) => own[what] ?? (what === 'then' ? undefined : () => {
        const said = answer(what); said.catch(() => {}); return said;     // a part that broke off waits for no more of its answers
      })});
    };
    return context;
  };
  await product({browser: {newContext}, engine: 'chromium', address: 'http://x', folder: fileURLToPath(new URL('..', import.meta.url)), say: (text, context) => all.push([text, context?.id])});
  assert.deepEqual([gone.length, open.size, most], [made, 0, 2]);
  parts ??= made + lost;
  assert.equal(made + lost, parts);     // no fault keeps another part from its turn
  return {all, lost, every: Array.from({length: made}, (_, i) => i + 1)};
}
await told(alone);
assert.ok(parts > 10);

/* The contexts that told such a fault, each of its own page. */
const those = (all, what) => [...new Set(all.filter(([text]) => text.includes(what)).map(([text, id]) => { assert.equal(Number(text.match(/(\d+)$/)[1]), id, text); return id; }))].sort((a, b) => a - b);

test('an error of a page and a part that breaks off come with their own context', async () => {
  const {all, every} = await told({evaluate: id => { throw new Error(`broke off in ${id}`); }});
  assert.deepEqual(those(all, 'error of'), every);
  const own = those(all, 'broke off in'), words = all.filter(([text]) => !/error of|broke off in/.test(text)).map(([, id]) => id);     // some parts say it in words of their own
  assert.ok(own.length > words.length);
  assert.deepEqual([...new Set([...own, ...words])].sort((a, b) => a - b), every);
});

test('a page that cannot be opened or prepared is told, and closed', async () => {
  for (const where of ['newPage', 'addInitScript']) {
    const {all, every} = await told({start: (what, id) => { if (what === where) throw new Error(`no ${where} in ${id}`); }});
    assert.deepEqual(those(all, `no ${where} in`), every);
  }
});

test('a fault that a part finds comes with the context of that part', async () => {
  const {all, every} = await told({evaluate: id => ({pictures: `seen by ${id}`})});
  const found = all.filter(([text]) => text.includes('seen by')), rest = all.filter(([text]) => !text.includes('error of'));
  assert.deepEqual(found.map(([text, id]) => [Number(text.match(/seen by (\d+)/)[1]), text.startsWith('chromium: pictures of the page')]), found.map(([, id]) => [id, true]));
  assert.equal(found.length, 1);     // one part looks at the pictures
  assert.deepEqual([...new Set(rest.map(([, id]) => id))].sort((a, b) => a - b), every);     // and every other one finds a fault of its own
});

test('a page that cannot be closed is told, and stops no other part', async () => {
  const {all, every} = await told({close: id => { throw new Error(`no close of ${id}`); }});
  assert.deepEqual(those(all, 'no close of'), every);
});

test('a page that never comes is told by its part, and the others go on', async () => {
  let asked = 0;
  const {all, lost, every} = await told({evaluate: id => { throw new Error(`broke off in ${id}`); }, refuse: () => ++asked % 3 === 0});
  const names = all.filter(([text]) => text.endsWith(': no context'));
  assert.ok(lost > 1 && every.length > lost);
  assert.equal(new Set(names.map(([text]) => text)).size, lost);     // each names its own part
  assert.deepEqual(those(all, 'error of'), every);
});
