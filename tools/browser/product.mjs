/* What only this website does: every sound loads in both qualities, and every control of design/SPEC.md does its work. */
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {inflateRawSync} from 'node:zlib';

const ROW = ['startup', 'notify', 'click', 'recycle', 'error', 'shutdown'];
const NAME = {startup: 'startup', notify: 'notification', click: 'click', recycle: 'recycle bin', error: 'error', shutdown: 'shutdown'};

// In the page before its own scripts: what is started is written down, and "short" lets each sound end after 60 ms.
const listen = short => {
  window.heard = {starts: 0, gains: [], said: []};
  const {start} = AudioBufferSourceNode.prototype, {createGain} = BaseAudioContext.prototype;
  AudioBufferSourceNode.prototype.start = function (at) { heard.starts++; start.call(this, at); if (short) this.stop(at + .06); };
  BaseAudioContext.prototype.createGain = function () { const made = createGain.call(this); heard.gains.push(made); return made; };
  addEventListener('DOMContentLoaded', () => new MutationObserver(() => heard.said.push(document.getElementById('now').textContent)).observe(document.getElementById('now'), {childList: true}));
};

/* {name: content} of a ZIP, read from its directory as every program reads it. */
function unzip(bytes) {
  const out = {}, end = bytes.lastIndexOf(Buffer.from([0x50, 0x4b, 5, 6]));
  for (let at = bytes.readUInt32LE(end + 16), n = bytes.readUInt16LE(end + 10); n--;) {
    const how = bytes.readUInt16LE(at + 10), small = bytes.readUInt32LE(at + 20), long = bytes.readUInt16LE(at + 28), from = bytes.readUInt32LE(at + 42);
    const begin = from + 30 + bytes.readUInt16LE(from + 26) + bytes.readUInt16LE(from + 28), piece = bytes.subarray(begin, begin + small);
    out[bytes.toString('utf8', at + 46, at + 46 + long)] = how ? inflateRawSync(piece) : piece;
    at += 46 + long + bytes.readUInt16LE(at + 30) + bytes.readUInt16LE(at + 32);
  }
  return out;
}

export default async function ({browser, engine, address, say: tell, folder}) {
  const say = text => tell(`${engine}: ${text}`), read = path => readFileSync(join(folder, path));
  const listed = JSON.parse(read('manifest.json')), TITLE = Object.fromEntries(listed.sets.map(s => [s.id, s.title])), many = listed.sets.length, events = Object.keys(listed.events).length;
  const place = (s, e, q = 'master') => listed.sets.find(a => a.id === s).sounds[e][q].path;
  // Each part has a page of its own: three at a time, for more would only wait for each other, and one that hangs names itself.
  const part = (name, options, short, work) => async () => {
    const context = await browser.newContext({viewport: {width: 1280, height: 900}, ...options}), page = await context.newPage();
    page.setDefaultTimeout(20000);
    page.on('pageerror', e => say(`${name}: ${e.message}`));
    await page.addInitScript(listen, short);
    const asked = [];
    page.on('request', r => r.url().endsWith('.wav') && asked.push(new URL(r.url()).pathname));
    try {
      await page.goto(address, {waitUntil: 'load'});
      await work(page, asked);
    } catch (e) { say(`${name}: ${e.message.split('\n')[0]}`); }
    await context.close();
  };
  const row = (s, e) => `.row[data-s=${s}][data-e=${e}]`, pic = (s, e) => `.pic[data-s=${s}][data-e=${e}]`;
  const now = page => page.textContent('#now'), stopped = page => page.waitForFunction(() => document.getElementById('stop').disabled);
  const playing = (page, at) => page.waitForFunction(at => document.querySelector(at).getAttribute('aria-pressed') === 'true', at);

  const parts = [
    part('the page', {}, true, async (page, asked) => {
      const seen = await page.evaluate(() => ({pictures: document.querySelectorAll('.pic').length, rows: document.querySelectorAll('.row').length, badge: [...document.querySelectorAll('.set h2 i')].map(i => i.parentElement.textContent).join(),
        sets: Object.fromEntries([...document.querySelectorAll('.set')].map(s => [s.dataset.s, s.querySelector('h2').firstChild.textContent])), heard: [...new Set([...document.querySelectorAll('[data-e]')].map(b => `${b.dataset.s} ${b.dataset.e}`))].sort().join()}));
      const wanted = {pictures: many * events, rows: many * (events - 1), badge: `${TITLE[listed.default]}Default`, sets: TITLE, heard: listed.sets.flatMap(s => Object.keys(s.sounds).map(e => `${s.id} ${e}`)).sort().join()};
      for (const [what, value] of Object.entries(wanted)) if (JSON.stringify(Object.entries(value).sort()) !== JSON.stringify(Object.entries(seen[what]).sort())) say(`${what} of the page: ${JSON.stringify(seen[what])}`);
      // Painted: one canvas for each picture, as large as its button, with dark and light in it.
      const empty = await page.evaluate(() => [...document.querySelectorAll('.pic')].filter(b => {
        const [c, more] = b.querySelectorAll('canvas');
        if (!c || more || c.width < b.clientWidth) return true;
        const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, steps = new Set;
        for (let i = 3; i < data.length; i += 4) steps.add(data[i]);
        return steps.size < 32;
      }).map(b => b.getAttribute('aria-label')));
      if (empty.length) say(`not painted: ${empty.join('; ')}`);
      await page.waitForTimeout(300);
      if (asked.length || await page.evaluate(() => heard.starts)) say('something plays or loads before a press');
      const wrong = await page.evaluate(async () => {
        const ear = new OfflineAudioContext(1, 8, 48000), out = [], told = await (await fetch('/manifest.json')).json();
        await Promise.all(told.sets.flatMap(s => Object.entries(s.sounds).flatMap(([e, files]) => Object.values(files).map(async f => {
          const got = await fetch('/' + f.path), bytes = await got.arrayBuffer(), size = bytes.byteLength, sound = got.ok && await ear.decodeAudioData(bytes);
          if (!sound || size !== f.bytes || Math.abs(sound.duration - PICTURES[s.id][e].d) > .02 || !sound.getChannelData(0).some(v => Math.abs(v) > .001)) out.push(f.path);
        }))));
        return out;
      });
      if (wrong.length) say(`does not sound: ${wrong.join(', ')}`);
    }),
    part('a press', {}, false, async (page, asked) => {
      const at = row('four-notes', 'notify');
      await page.click(at);
      await playing(page, at);
      if (!asked.includes('/' + place('four-notes', 'notify'))) say('full quality is not played');
      await stopped(page);
      if (await page.getAttribute(at, 'aria-pressed') !== 'false') say('a finished sound still shows as playing');
      await page.click(pic('silk', 'startup'));
      await playing(page, pic('silk', 'startup'));
      const drawn = () => page.evaluate(at => document.querySelector(at).firstChild.toDataURL(), pic('silk', 'startup'));
      await page.waitForTimeout(150);
      const first = await drawn();
      await page.waitForTimeout(300);
      if (await drawn() === first) say('no line follows the sound');
      await page.click('#stop');
      if (await page.getAttribute(pic('silk', 'startup'), 'aria-pressed') !== 'false' || !await page.isDisabled('#stop')) say('Stop does not stop');
      await page.click(pic('silk', 'startup'));
      await playing(page, pic('silk', 'startup'));
      await page.click(pic('silk', 'startup'));
      if (await page.getAttribute(pic('silk', 'startup'), 'aria-pressed') !== 'false') say('a second press does not stop the sound');
      await page.click('label:has(#q-os)');
      await page.click(row('silk', 'error'));
      await playing(page, row('silk', 'error'));
      if (!asked.includes('/' + place('silk', 'error', 'os'))) say('OS format is not played');
    }),
    part('reduced motion', {reducedMotion: 'reduce'}, false, async page => {
      const at = pic('silk', 'startup'), drawn = () => page.evaluate(at => document.querySelector(at).firstChild.toDataURL(), at);
      await page.click(at);
      await playing(page, at);
      await page.waitForTimeout(150);
      const first = await drawn();
      await page.waitForTimeout(300);
      if (await drawn() !== first) say('with reduced motion a picture still moves');
    }),
    part('the keyboard', {}, false, async page => {
      for (const [at, key] of [[row('silk', 'startup').replace('.row', '.pic'), 'Enter'], [row('four-notes', 'shutdown'), 'Space']]) {
        await page.focus(at);
        await page.keyboard.press(key);
        await playing(page, at);
        await page.keyboard.press('Escape');
        if (await page.getAttribute(at, 'aria-pressed') !== 'false' || !await page.isDisabled('#stop')) say(`Escape does not stop what ${key} began`);
      }
      await page.focus('#q-full');
      await page.keyboard.press('ArrowRight');
      if (!await page.isChecked('#q-os')) say('the keyboard does not choose the quality');
    }),
    part('in a row', {}, true, async page => {
      const told = () => page.evaluate(() => heard.said.splice(0).filter(t => / of /.test(t)));
      await page.click('[data-all=silk]');
      await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
      const six = await told(), all = ROW.map((e, i) => `${i + 1} of 6: Silk, ${NAME[e]}`);
      if (six.join() !== all.join()) say(`"Play all six" says ${six.join('; ')}`);
      const order = await page.evaluate(() => [...document.querySelectorAll('.set')].map(s => s.dataset.s));
      for (const e of ['error', 'startup']) {
        await page.evaluate(() => { document.getElementById('now').textContent = ''; });
        await page.click(`[data-row=${e}]`);
        await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
        const three = await told();
        if (three.join() !== order.map((s, i) => `${i + 1} of ${many}: ${TITLE[s]}, ${NAME[e]}`).join()) say(`"Compare all three" says ${three.join('; ')}`);
      }
      const before = await page.evaluate(() => { document.getElementById('now').textContent = ''; return heard.starts; });
      await page.click('#again');
      await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
      if (await page.evaluate(() => heard.starts) - before !== 5) say('the alert is not played five times');
    }),
    part('loudness', {}, false, async page => {
      await page.click(pic('silk', 'startup'));
      await playing(page, pic('silk', 'startup'));
      const level = () => page.evaluate(() => heard.gains[0].gain.value), loud = await level();
      await page.fill('#vol', '40');
      await page.waitForTimeout(100);
      if (!(await level() < loud * .5)) say('the loudness does not follow its control');
      await page.fill('#vol', '0');
      await page.waitForTimeout(100);
      if (await level() > .001) say('the lowest loudness is not silent');
    }),
    part('a sound that does not load', {}, true, async page => {
      let fail = true;
      await page.route('**/' + place('silk', 'error'), r => fail ? r.abort() : r.continue());
      await page.click(row('silk', 'error'));
      await page.waitForFunction(() => /didn't load/.test(document.getElementById('now').textContent));
      if (!await page.isDisabled('#stop')) say('Stop stays on after a sound that did not load');
      fail = false;
      const before = await page.evaluate(() => heard.starts);
      await page.click(row('silk', 'error'));
      await page.waitForFunction(n => heard.starts > n, before).catch(() => say('a sound that did not load is not asked for again'));
    }),
    part('a sound that never arrives', {}, true, async page => {
      let asked = 0;
      await page.route('**/' + place('silk', 'error'), r => { if (asked++) r.continue(); });
      await page.click(row('silk', 'error'));
      await page.waitForTimeout(300);
      await page.click('#stop');
      await page.click(row('silk', 'error'));
      await page.waitForFunction(() => heard.starts).catch(() => say('a sound that was stopped before it arrived is not asked for again'));
    }),
    part('another quality on the way', {}, true, async (page, asked) => {
      await page.click('[data-all=silk]');
      await page.waitForFunction(() => heard.starts === 1);
      if (new Set(asked).size > 2) say(`${new Set(asked).size} sounds are loaded for the first one`);
      await page.click('label:has(#q-os)');
      await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
      if (!ROW.slice(2).every(e => asked.includes('/' + place('silk', e, 'os')))) say('another quality does not count for the sounds that follow');
    }),
    part('a browser that holds the sound back', {}, true, async page => {
      await page.evaluate(() => {
        Object.defineProperty(BaseAudioContext.prototype, 'state', {get: () => 'suspended'});
        AudioContext.prototype.resume = () => new Promise(() => {});
      });
      await page.click(row('silk', 'click'));
      await page.waitForFunction(() => /holds the sound back/.test(document.getElementById('now').textContent)).catch(() => say('a sound that is held back shows as playing'));
      if (!await page.isDisabled('#stop') || await page.$('[data-e][aria-pressed=true]')) say('a sound that is held back leaves the page playing');
    }),
    part('Stop in reach', {viewport: {width: 390, height: 844}}, false, async page => {
      const seen = () => page.evaluate(() => { const {top, bottom} = document.getElementById('stop').getBoundingClientRect(); return top >= 0 && bottom <= innerHeight; });
      if (await seen()) say('the row of Stop is in sight before anything plays');
      await page.click(pic(await page.getAttribute('.set', 'data-s'), 'startup'));
      await page.waitForFunction(() => !document.getElementById('stop').disabled);
      if (!await seen()) say('Stop is out of reach while the first set plays');
      await page.click('#stop');
      if (await seen()) say('the row of Stop stays when nothing plays');
    }),
    part('light and dark', {colorScheme: 'light'}, true, async page => {
      const ground = () => page.evaluate(() => getComputedStyle(document.body).backgroundColor), day = await ground();
      await page.click('#theme');
      const night = await ground();
      if (night === day) say('the switch does not change light and dark');
      await page.reload();
      if (await ground() !== night) say('the choice of light or dark is not kept');
    }),
    ...(engine === 'firefox' ? [] : [part('touch', {viewport: {width: 390, height: 844}, hasTouch: true}, false, async page => {
      await page.tap(pic('four-notes', 'startup'));
      await playing(page, pic('four-notes', 'startup'));
      await page.tap('#stop');
      if (!await page.isDisabled('#stop')) say('a tap on Stop does not stop');
    })]),
    ...(engine !== 'chromium' ? [] : [part('the downloads', {}, true, async page => {
      const links = await page.evaluate(() => [...document.querySelectorAll('#take a[download]')].map(a => [a.getAttribute('href'), a.textContent + (a.closest('p')?.textContent ?? '')]));
      if (links.length !== 2 * many + 1) say(`the page offers ${links.length} downloads`);
      for (const [href, text] of links) {
        const bytes = read(href.slice(1)), inside = unzip(bytes), [, s, q] = href.match(/\/([a-z-]+)-(full|os)\.zip$/) ?? [];
        const want = s ? Object.fromEntries(ROW.map(e => [`${e}.wav`, read(place(s, e, q === 'os' ? 'os' : 'master'))]))
          : Object.fromEntries([...listed.sets.flatMap(a => Object.values(a.sounds).flatMap(f => Object.values(f).map(({path}) => [path, read(path)]))), ['manifest.json', read('manifest.json')]]);
        want['LICENSE.txt'] = read('LICENSE.txt');
        if (Object.keys(inside).sort().join() !== Object.keys(want).sort().join() || Object.keys(want).some(n => !want[n].equals(inside[n]))) say(`${href} does not hold its sounds`);
        const size = Number(text.match(/([\d.]+) MB/)?.[1]);
        if (Math.abs(size - bytes.length / 1e6) > (s ? .051 : .51)) say(`${href} has ${bytes.length} bytes, and the page says ${size} MB`);
      }
    })]),
  ];
  await Promise.all([1, 2, 3].map(async () => { while (parts.length) await parts.shift()(); }));
}
