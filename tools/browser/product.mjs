/* What only this website does: every sound loads in both qualities, and every control of design/SPEC.md does its work. */
import {createHash} from 'node:crypto';
import {AsyncLocalStorage} from 'node:async_hooks';
import {readFileSync} from 'node:fs';
import {createServer} from 'node:http';
import {join} from 'node:path';
import {createRequire} from 'node:module';
import {inflateRawSync} from 'node:zlib';

const axe = readFileSync(createRequire(new URL('../common/browser/check.mjs', import.meta.url)).resolve('axe-core/axe.min.js'), 'utf8');
const NAME = {startup: 'startup', notify: 'notification', click: 'click', recycle: 'recycle bin', error: 'error', shutdown: 'shutdown'};

// In the page before its own scripts: what is started is written down, "short" lets each sound end after 60 ms, and "endless" lets none end by itself.
const listen = short => {
  window.heard = {starts: 0, on: 0, gains: [], said: [], out: [], played: [], round: 0};
  const {start} = AudioBufferSourceNode.prototype, {createGain, decodeAudioData} = BaseAudioContext.prototype, {arrayBuffer} = Response.prototype, from = new WeakMap;
  // Each sound keeps the address it came from, so that what is played is known and not only what the page says.
  Response.prototype.arrayBuffer = async function () { const bytes = await arrayBuffer.call(this); from.set(bytes, new URL(this.url).pathname); return bytes; };
  BaseAudioContext.prototype.decodeAudioData = async function (bytes) { const path = from.get(bytes), sound = await decodeAudioData.call(this, bytes); from.set(sound, path); return sound; };
  AudioBufferSourceNode.prototype.start = function (at) { heard.starts++; heard.on++; this.addEventListener('ended', () => heard.on--); heard.played.push(from.get(this.buffer)); if (this.loop) heard.round++; if (short === 'endless') this.loop = true; start.call(this, at); if (short === true) this.stop(at + .06); };
  BaseAudioContext.prototype.createGain = function () { const made = createGain.call(this); heard.gains.push(made); return made; };
  addEventListener('DOMContentLoaded', () => { const now = document.getElementById('now'); if (now) new MutationObserver(() => heard.said.push(now.textContent)).observe(now, {childList: true}); });     // the guides have no player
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
  // Two parts run at once, and each fault is told with the context of its own part: its page and its trace are the ones that are kept.
  const within = new AsyncLocalStorage(), say = text => tell(`${engine}: ${text}`, within.getStore()), read = path => readFileSync(join(folder, path));
  const listed = JSON.parse(read('manifest.json')), TITLE = Object.fromEntries(listed.sets.map(s => [s.id, s.title])), many = listed.sets.length, events = Object.keys(listed.events).length;
  const [release, map] = ['release', 'events'].map(name => JSON.parse(readFileSync(new URL(`../../${name}.json`, import.meta.url))));     // {} before the first one
  const words = JSON.parse(readFileSync(new URL('../../site/words.json', import.meta.url))), GROUPS = words.groups.slice(1).map(g => [g.id, Object.keys(g.events)]), ALL = words.groups.flatMap(g => Object.keys(g.events)), SETS = words.sets.map(s => s.id), ROW = words.all, WORDS = Object.assign({}, ...words.groups.map(g => g.events));
  const drawn = JSON.parse(readFileSync(new URL('../../site/pictures.js', import.meta.url), 'utf8').match(/window\.PICTURES=(.*);/s)[1]);
  const place = (s, e, q = 'master') => listed.sets.find(a => a.id === s).sounds[e][q].path;
  // Each part has a page of its own, two at a time, and one that hangs names itself.
  const part = (name, {at = '/', ...options}, short, work) => async () => {
    const lost = e => { say(`${name}: ${e.message.split('\n')[0]}`); }, context = await browser.newContext({viewport: {width: 1280, height: 900}, ...options}).catch(lost);
    if (context) await within.run(context, async () => { await run(context, name, at, short, work); await context.close().catch(lost); });
  };
  const run = async (context, name, at, short, work) => {
    const mine = text => tell(`${engine}: ${name}: ${text}`, context), asked = [];
    try {
      const page = await context.newPage();
      page.setDefaultTimeout(20000);
      page.on('pageerror', e => mine(e.message));
      await page.addInitScript(listen, short);
      page.on('request', r => r.url().endsWith('.wav') && asked.push(new URL(r.url()).pathname));
      await page.goto(address + at, {waitUntil: 'load'});
      await work(page, asked, mine);
    } catch (e) { mine(e.message.split('\n')[0]); }
  };
  // "Take this WAV" is pressed, and what the browser has saved is the file of the manifest under its own name
  const given = async (page, say, s, e, q) => {
    const [file] = await Promise.all([page.waitForEvent('download'), page.click('#wav')]), sha = createHash('sha256').update(readFileSync(await file.path())).digest('hex');
    if (sha !== listed.sets.find(x => x.id === s).sounds[e][q].sha256 || file.suggestedFilename() !== `${s}-${e}${q === 'os' ? '-os' : ''}.wav`) say(`"Take this WAV" of ${s} ${e} ${q} gives ${file.suggestedFilename()} with ${sha.slice(0, 8)}`);
    await file.delete();
  };
  const row = (s, e) => `.row[data-s=${s}][data-e=${e}]`, pic = (s, e) => `.pic[data-s=${s}][data-e=${e}]`;
  // A press scrolls the page, also by the address that it writes. The next one comes when the page is at rest, and says where it went: Firefox lost one in hundreds that came earlier.
  const press = async (page, at) => {
    await page.locator(at).scrollIntoViewIfNeeded();
    await page.evaluate(() => new Promise(done => {
      let y = -1, still = 0; const look = () => { still = scrollY === y ? still + 1 : 0; y = scrollY; still > 5 ? done() : requestAnimationFrame(look); }; look();
      window.pressed = 'nothing'; addEventListener('mousedown', e => { window.pressed = e.target.outerHTML.slice(0, 90); }, {capture: true, once: true});
    }));
    await page.click(at); return page.evaluate(() => window.pressed);
  };
  const choose = async (page, q) => {
    const hit = await press(page, `label:has(#q-${q})`);
    if (!await page.evaluate(q => document.getElementById(`q-${q}`).checked, q)) say(`the press on the quality ${q} went to ${hit}`);
  };
  const now = page => page.textContent('#now'), stopped = page => page.waitForFunction(() => document.getElementById('stop').disabled);
  const playing = (page, at) => page.waitForFunction(at => document.querySelector(at).getAttribute('aria-pressed') === 'true', at);

  const says = (page, text) => page.waitForFunction(text => document.getElementById('now').textContent.includes(text), text), quiet = page => page.waitForFunction(() => !heard.on, null, {timeout: 5000}).then(() => true, () => false);
  const open = (page, ...ids) => page.evaluate(ids => ids.forEach(id => { document.getElementById(id).open = true; }), ids), shut = page => page.evaluate(() => document.querySelectorAll('[data-e][aria-pressed=true]').length === 0 && document.getElementById('stop').disabled);
  const painted = page => page.waitForFunction(() => [...document.querySelectorAll('.pic')].filter(b => b.checkVisibility()).every(({firstChild: c}) => c.width !== 300 || c.height !== 150));     // a canvas keeps this size until it is drawn on
  const parts = [
    part('the page', {}, true, async (page, asked) => {
      const seen = await page.evaluate(() => ({pictures: document.querySelectorAll('.pic').length, rows: document.querySelectorAll('.row').length, badge: [...document.querySelectorAll('.set h2 i')].map(i => i.parentElement.textContent).join(),
        sets: Object.fromEntries([...document.querySelectorAll('.set')].map(s => [s.dataset.s, s.querySelector('h2').firstChild.textContent])), heard: [...new Set([...document.querySelectorAll('[data-e]')].map(b => `${b.dataset.s} ${b.dataset.e}`))].sort().join()}));
      const wanted = {pictures: many * events, rows: many * (ROW.length - 1), badge: `${TITLE[listed.default]}Default`, sets: TITLE, heard: listed.sets.flatMap(s => Object.keys(listed.events).map(e => `${s.id} ${e}`)).sort().join()};
      const flat = value => JSON.stringify(typeof value === 'object' ? Object.entries(value).sort() : value);
      for (const [what, value] of Object.entries(wanted)) if (flat(value) !== flat(seen[what])) say(`${what} of the page: ${JSON.stringify(seen[what])}`);
      // Painted: one canvas for each picture, as large as its button, with dark and light in it.
      await painted(page);
      const empty = await page.evaluate(() => [...document.querySelectorAll('.pic')].filter(b => b.checkVisibility()).filter(b => {
        const [c, more] = b.querySelectorAll('canvas');
        if (!c || more || Math.abs(c.width - b.clientWidth * devicePixelRatio) > 1 || Math.abs(c.height - b.clientHeight * devicePixelRatio) > 1) return true;
        const data = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, steps = new Set;
        for (let i = 3; i < data.length; i += 4) steps.add(data[i]);
        return steps.size < 32;
      }).map(b => b.getAttribute('aria-label')));
      if (empty.length) say(`not painted: ${empty.join('; ')}`);
      const names = await page.evaluate(() => [...document.querySelectorAll('.sound button:not(.pic)')].map(b => b.getAttribute('aria-label') ?? b.textContent.trim())), twice = names.filter((n, i) => names.indexOf(n) !== i);
      if (twice.length) say(`two buttons are both called ${twice.join('; ')}`);
      await page.waitForTimeout(300);
      if (asked.length || await page.evaluate(() => heard.starts)) say('something plays or loads before a press');
      const wrong = await page.evaluate(async long => {
        const ear = new OfflineAudioContext(1, 8, 48000), out = [], told = await (await fetch('/manifest.json')).json();
        for (const s of told.sets) await Promise.all(Object.entries(s.sounds).flatMap(([e, files]) => Object.values(files).map(async f => {
          const got = await fetch('/' + f.path), bytes = await got.arrayBuffer(), size = bytes.byteLength, sound = got.ok && await ear.decodeAudioData(bytes);
          if (!sound || size !== f.bytes || Math.abs(sound.duration - long[s.id][e]) > .02 || !sound.getChannelData(0).some(v => Math.abs(v) > .001)) out.push(f.path);
        })));
        return out;
      }, Object.fromEntries(Object.entries(drawn).map(([s, all]) => [s, Object.fromEntries(Object.entries(all).map(([e, x]) => [e, x.d]))])));
      if (wrong.length) say(`does not sound: ${wrong.join(', ')}`);
    }),
    part('the groups', {viewport: {width: 390, height: 844}}, 'endless', async (page, asked) => {
      const seen = () => page.evaluate(() => [...document.querySelectorAll('details.group')].map(d => `${d.id} ${d.open ? 'open' : 'closed'}: ${[...new Set([...d.querySelectorAll('[data-e]')].map(b => b.dataset.e))]}`).join('; '));
      if (await seen() !== GROUPS.map(([g, es]) => `${g} closed: ${es}`).join('; ')) say(`the groups of the page: ${await seen()}`);
      for (const [[g, es], how] of GROUPS.map((x, i) => [x, ['click', 'Enter', 'Space', 'click'][i]])) {
        const line = page.locator(`#${g} > summary`), press = () => how === 'click' ? line.click() : line.press(how), inside = `${g} [data-e=${es.at(-1) === 'volume' ? 'question' : es.at(-1)}]`;
        const reach = () => page.evaluate(at => { const b = document.querySelector('#' + at), was = document.activeElement; b.focus(); const got = document.activeElement === b; was.focus(); return got; }, inside);
        for (const name of es.map(e => WORDS[e].name)) if (!(await line.textContent()).includes(name)) say(`the line of ${g} does not name ${name}`);
        if (await reach()) say(`the keyboard reaches into ${g} while it is closed`);
        await press();
        if (!await page.evaluate(g => document.getElementById(g).open, g) || !await reach()) say(`${how} does not open ${g}`);
        await painted(page).catch(() => say(`the pictures of ${g} are not painted`));
        if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(`with ${g} open the page is wider than the window`);
        await page.click(`#${inside}`);
        await page.waitForFunction(at => document.querySelector('#' + at).getAttribute('aria-pressed') === 'true', inside);
        await line.focus(); await press();
        const ended = await page.waitForFunction(() => document.getElementById('now').textContent.endsWith('. Stopped.'), null, {timeout: 5000}).then(() => true, () => false);
        if (!ended || !await quiet(page) || !await shut(page)) say(`what plays in ${g} goes on when it is closed`);
        if (await page.evaluate(g => document.getElementById(g).open || document.activeElement !== document.querySelector(`#${g} > summary`), g)) say(`${how} does not close ${g}, or takes the focus away`);
      }
      await page.route('**/' + place('silk', 'message'), async r => { await page.waitForTimeout(600); await r.continue().catch(() => {}); });
      await open(page, 'people'); await page.click(pic('silk', 'message')); await page.click('#people > summary');
      const before = await page.evaluate(() => heard.starts); await page.waitForTimeout(1200);
      if (await page.evaluate(() => heard.starts) !== before || !await shut(page)) say('a sound on its way begins after its group was closed');
    }),
    // A row of sounds is one press: it ends as a whole, also between two sounds, where nothing is heard.
    ...[['while it sounds', false], ['between two sounds', true]].map(([when, between]) => part(`a comparison that is ended ${when}`, {}, between || 'endless', async page => {
      await open(page, 'people'); const at = '[data-row=message]', all = `[data-all=silk]`;
      for (const [what, press, end] of [['closing its group', at, '#people > summary'], ['a second press on "Compare all three"', at, at], ['a second press on "Play all six"', all, all], ['Escape', at, '']]) {
        await open(page, 'people'); await page.waitForTimeout(100); await page.evaluate(() => { heard.played.length = 0; }); await page.click(press);
        if (!between) { await page.waitForFunction(() => heard.played.length === 1 && heard.on); await (end ? page.click(end) : page.keyboard.press('Escape')); }
        else await page.evaluate(end => new Promise(done => {     // the pause is short, so the page itself presses the moment it begins
          const look = () => { if (heard.played.length !== 1 || heard.on || document.querySelector('[aria-pressed=true]')) return setTimeout(look, 5); if (end) document.querySelector(end).click(); else document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); done(); }; look(); }), end);
        await page.waitForTimeout(1400); await quiet(page);     // on a busy computer the clock of the sound runs late
        const got = await page.evaluate(() => `${heard.played.length} ${heard.on} ${document.getElementById('now').textContent.split('. ').at(-1)}`);
        if (got !== '1 0 Stopped.') say(`${what} ${when} does not end it: ${got}`);
      }
    })),
    part('a second press on "Hear it"', {}, false, async page => {
      await page.click('#again'); await page.waitForFunction(() => heard.on === 5); await page.click('#again');
      if (!await quiet(page) || !await shut(page) || await page.evaluate(() => heard.starts) !== 5) say('the endless rise is not ended by a second press');
    }),
    part('the pictures', {}, true, async page => {
      const weight = await page.evaluate(() => performance.getEntriesByType('resource').map(r => [new URL(r.name).pathname, r.decodedBodySize]).filter(([p]) => /^\/(pictures\/|sounds\.js)/.test(p)));
      if (weight.length !== many + 1 || weight.some(([p]) => p.startsWith('/pictures/') && !p.endsWith('-first.json'))) say(`the page opens with ${weight.map(([p]) => p).join(', ')}`);
      if (weight.reduce((a, [, n]) => a + n, 0) > 6e5) say(`the scripts and pictures of the page weigh ${weight.reduce((a, [, n]) => a + n, 0)} bytes`);
      await open(page, ...GROUPS.map(([g]) => g)); await painted(page);
      // Each picture on the page is nearer to its own drawing than to any other one.
      const wrong = await page.evaluate(drawn => {
        const grid = c => { const s = document.createElement('canvas'); s.width = 48; s.height = 12; const x = s.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, 48, 12); const a = [...x.getImageData(0, 0, 48, 12).data].filter((_, i) => i % 4 === 3), m = a.reduce((p, v) => p + v, 0) / a.length, d = Math.hypot(...a.map(v => v - m)); return a.map(v => (v - m) / d); };
        const all = Object.entries(drawn).flatMap(([s, es]) => Object.entries(es).map(([e, P]) => { const c = document.createElement('canvas'), x = (c.width = P.w, c.height = P.h, c.getContext('2d')), im = x.createImageData(P.w, P.h), raw = atob(P.p); for (let i = 0; i < raw.length; i++) im.data[4 * i + 3] = Math.min(255, 1.35 * raw.charCodeAt(i)); x.putImageData(im, 0, 0); return [`${s} ${e}`, grid(c)]; }));
        return [...document.querySelectorAll('.pic')].flatMap(b => { const mine = grid(b.firstChild), best = all.map(([n, g]) => [g.reduce((p, v, i) => p + v * mine[i], 0), n]).sort((a, b) => b[0] - a[0])[0], want = `${b.dataset.s} ${b.dataset.e}`; return best[1] === want && best[0] > .9 ? [] : [`${want} looks like ${best[1]} (${best[0].toFixed(2)})`]; });
      }, drawn);
      if (wrong.length) say(`pictures: ${wrong.slice(0, 5).join('; ')}`);
    }),
    ...[['is not there', r => r.fulfill({status: 404, body: ''})], ['is broken', r => r.fulfill({contentType: 'application/json', body: '{"startup":{"w":9,"h":9,"p":"AAAA"}}'})], ['is no list', r => r.fulfill({body: '<html>'})], ['does not come', () => {}]].map(([what, how]) => part(`a picture file that ${what}`, {}, true, async page => {
      let answer = how, asks = 0;
      await page.route(/\/pictures\/silk-/, r => { asks++; return answer(r); });
      if (what === 'does not come') await page.clock.install();
      await page.reload({waitUntil: 'load'}); await open(page, 'people');
      const bare = at => page.waitForFunction(at => document.querySelector(at).classList.contains('bare'), at, {timeout: 5000}).then(() => true, () => false);
      if (what !== 'does not come') for (const at of [pic('silk', 'startup'), pic('silk', 'alarm')]) {
        if (!await bare(at) || !await page.evaluate(at => getComputedStyle(document.querySelector(at), '::before').content.includes('picture'), at)) say(`a picture file that ${what} says nothing at its place`);
      }
      for (const e of ['startup', 'message']) { await page.click(pic('silk', e)); await page.waitForFunction(p => heard.played.at(-1) === p, '/' + place('silk', e)).catch(() => say(`with a picture file that ${what} no sound of it plays`)); }
      if (what === 'does not come') {     // twenty seconds later the page gives up and says so
        await page.clock.fastForward(21000);
        for (const at of [pic('silk', 'startup'), pic('silk', 'alarm')]) if (!await bare(at)) say('a picture file that never comes says nothing at its place after 20 seconds');
      }
      await stopped(page); answer = r => r.continue();
      await page.click('#people > summary'); await page.waitForFunction(() => !document.getElementById('people').open);
      const before = asks; await page.click('#people > summary');
      await painted(page).catch(() => {});
      await page.click(pic('silk', 'startup'));
      await page.waitForFunction(() => !document.querySelector('.pic.bare'), null, {timeout: 5000}).catch(() => say(`a picture file that ${what} is not asked for again`));
      if (asks === before) say(`opening a group again does not ask for a picture file that ${what}`);
    })),
    part('a picture file that comes after a newer one', {}, true, async page => {
      const held = [], file = read('pictures/silk-people.json').toString(), other = JSON.stringify(Object.fromEntries(Object.entries(JSON.parse(file)).reverse().map(([, x], i) => [Object.keys(JSON.parse(file))[i], x])));
      await page.addInitScript(() => { const real = window.fetch; window.fetch = (u, o) => real(u, /silk-people/.test(u) ? {} : o); });     // a browser that brings the answer although it was given up
      await page.reload({waitUntil: 'load'});
      await page.route(/\/pictures\/silk-people/, r => new Promise(done => held.push(body => done(r.fulfill({contentType: 'application/json', body})))));
      const line = '#people > summary', asked = n => { const until = Date.now() + 10000; return (async () => { while (held.length < n && Date.now() < until) await page.waitForTimeout(50); return held.length >= n; })(); };
      await page.click(line); if (!await asked(1)) return say('the pictures of a group are not asked for');
      await page.click(line); await page.waitForFunction(() => !document.getElementById('people').open); await page.click(line);
      if (!await asked(2)) return say('a group that opens again still waits for the old picture file');
      const look = () => page.evaluate(at => document.querySelector(at).firstChild.toDataURL(), pic('silk', 'message'));
      held[1](file); await painted(page); const right = await look();
      held[0](other); await page.waitForTimeout(500);
      if (await look() !== right) say('the older picture file takes the place of the newer one');
    }),
    ...SETS.map(s => part(`every sound of ${s}`, {}, true, async page => {
      await open(page, ...GROUPS.map(([g]) => g));
      for (const q of ['full', 'os']) {
        await choose(page, q);
        for (const e of ALL) {
          const want = '/' + place(s, e, q === 'os' ? 'os' : 'master'), n = await page.evaluate(() => heard.starts);
          const hit = await press(page, pic(s, e));
          await page.waitForFunction(n => heard.starts > n, n).catch(() => say(`${s} ${e} does not play, and the press went to ${hit}`));
          const got = await page.evaluate(() => heard.played.at(-1));
          if (got !== want) say(`${s} ${e} plays ${got}`);
          await stopped(page);
          const after = await page.evaluate(() => { const a = document.getElementById('wav'); return `${new URL(a.href).pathname} ${a.download} ${a.getAttribute('aria-label')}; ${document.getElementById('now').textContent}; ${[...document.querySelectorAll('.pic .off, .row .off')].filter(x => x.getClientRects().length).length}`; });
          const told = `${TITLE[s]}, ${WORDS[e].name.toLowerCase()}`;
          if (after !== `${want} ${s}-${e}${q === 'os' ? '-os' : ''}.wav Take this WAV: ${TITLE[s]}, ${WORDS[e].name}; ${told}${e === 'alarm' ? '. It goes on until you stop it.' : ''}; 0`) say(`after ${s} ${e} ${q} the page offers and says ${after}`);
          await given(page, say, s, e, q === 'os' ? 'os' : 'master');
        }
      }
    })),
    part('compare every sound', {}, true, async page => {
      await open(page, ...GROUPS.map(([g]) => g));
      for (const e of ALL) {
        await page.evaluate(() => { heard.played.length = 0; document.getElementById('now').textContent = ''; });
        await page.click(`[data-row=${e}]`); await says(page, 'Finished.').catch(() => {});
        const got = await page.evaluate(() => heard.played.join('; '));
        if (got !== SETS.map(s => '/' + place(s, e)).join('; ')) say(`"Compare all three" of ${e} plays ${got}`);
        if (await page.evaluate(() => heard.round)) say(`"Compare all three" of ${e} goes round`);
        const after = await page.evaluate(() => `${new URL(document.getElementById('wav').href).pathname} ${document.getElementById('now').textContent}`), s = SETS.at(-1);
        if (after !== `/${place(s, e)} ${TITLE[s]}, ${WORDS[e].name.toLowerCase()}. Finished.`) say(`after "Compare all three" of ${e} the page offers and says ${after}`);
        await given(page, say, s, e, 'master');
      }
    }),
    ...['', ...SETS].flatMap(own => {
      const at = own ? `/sets/${own}/` : '/', where = own ? `the page of ${own}` : 'the first page', mine = own || 'silk', ready = async page => at === '/' && await open(page, 'people');
      return [
        part(`pressed again on ${where}`, {at}, false, async (page, asked, say) => {
          await ready(page);
          let go; const late = r => new Promise(done => { go = done; }).then(() => r.continue()).catch(() => {});
          await page.route('**/' + place(mine, 'alarm'), late);
          const wanted = page.waitForRequest('**/' + place(mine, 'alarm'));
          await page.click(pic(mine, 'alarm')); await wanted; await page.click(pic(mine, 'alarm')); go(); await page.waitForTimeout(600);
          if (await page.evaluate(() => heard.starts) || !await shut(page)) say('an alarm that was pressed twice while it loads begins');
          await page.unroute('**/' + place(mine, 'alarm'), late);
          for (const [what, end] of [['Stop', () => page.click('#stop')], ['Escape', () => page.keyboard.press('Escape')], ['a second press', () => page.click(pic(mine, 'alarm'))]]) {
            await page.click(pic(mine, 'alarm')); await playing(page, pic(mine, 'alarm')); await says(page, 'goes on until you stop it');
            await end(); if (!await quiet(page) || !await shut(page)) say(`${what} does not end the alarm`);
          }
          await page.click(pic(mine, 'alarm')); await playing(page, pic(mine, 'alarm')); await page.click(pic(mine, 'message'));
          await playing(page, pic(mine, 'message')); await page.waitForTimeout(600);
          if (await page.evaluate(() => heard.on) > 1 || await page.getAttribute(pic(mine, 'alarm'), 'aria-pressed') === 'true') say('the alarm goes on beside another sound');
        }),
        part(`no way to play on ${where}`, {at}, true, async (page, asked, say) => {
          await ready(page);
          await page.evaluate(() => { const Real = window.AudioContext; window.AudioContext = function (how) { if (!window.able) throw Error('no audio'); return new Real(how); }; });
          await page.click(pic(mine, 'message'));
          await says(page, "can't play the sound").catch(() => say('a browser that cannot play says nothing'));
          if (!await shut(page) || !await page.isVisible('#wav') || !(await page.getAttribute('#wav', 'href')).endsWith(place(mine, 'message')) || !(await now(page)).startsWith(`${TITLE[mine]}, message. `)) say('a browser that cannot play leaves the page playing, or gives no WAV of the sound that it names');
          await page.evaluate(() => { window.able = true; }); await page.click(pic(mine, 'message'));
          await page.waitForFunction(() => heard.starts).catch(() => say('after a browser could not play, the next press does not either'));
        }),
        part(`a sound that does not load on ${where}`, {at}, true, async (page, asked, say) => {
          await ready(page); let fail = true;
          await page.route('**/' + place(mine, 'message'), r => fail ? r.abort() : r.continue());
          await page.click(pic(mine, 'message')); await says(page, "didn't load").catch(() => say('says nothing'));
          fail = false; await page.click(pic(mine, 'message')); await page.waitForFunction(() => heard.starts).catch(() => say('is not asked for again'));
        }),
        ...['nothing', 'half of it'].map(comes => part(`${comes} comes of a sound on ${where}`, {at}, true, async (page, asked, say) => {
          await ready(page);
          // The minute that the page waits is a second and a half once "hurry" is said.
          await page.evaluate(([path, half]) => {
            const later = window.setTimeout, real = window.fetch; let stalled = true; window.done = () => { stalled = false; };
            window.setTimeout = (f, ms, ...more) => later(f, ms === 60000 && window.hurry ? 1500 : ms, ...more);
            window.fetch = async (u, how) => {
              if (!stalled || !String(u).endsWith(path)) return real(u, how);
              const whole = await (await real(u)).arrayBuffer(), gone = new Promise((_, no) => how.signal.addEventListener('abort', () => no(new DOMException('given up', 'AbortError'))));
              if (!half) return gone;
              return new Response(new ReadableStream({start(c) { c.enqueue(new Uint8Array(whole.slice(0, whole.byteLength / 2))); gone.catch(e => c.error(e)); }}), {status: 200});
            };
          }, [place(mine, 'message'), comes !== 'nothing']);
          const at = pic(mine, 'message'), rest = async what => { if (!await shut(page) || await page.evaluate(() => heard.starts || document.querySelector('[aria-pressed=true]'))) say(`${what}, and the page is not at rest`); };
          await page.click(at); await says(page, 'message. Loading.').catch(() => say('a sound that is slow does not say so'));
          await page.click(at); await says(page, 'Stopped.').catch(() => say('a press does not end the loading')); await rest('the loading was ended');
          await page.evaluate(() => { window.hurry = true; }); await page.click(at); await says(page, "message. That sound didn't load").catch(() => say('the page waits for ever')); await rest('the sound did not load');
          await page.waitForTimeout(300); await rest('some time has passed');
          await page.evaluate(() => { window.hurry = false; done(); }); await page.click(at); await page.waitForFunction(() => heard.starts === 1).catch(() => say('the next press does not play it'));
        })),
        part(`the WAV on ${where}`, {at}, true, async (page, asked, say) => {
          await ready(page);
          if (await page.isVisible('#wav')) say('a WAV is offered before the first press');
          for (const s of own ? [own] : SETS) {
            await choose(page, 'full'); await page.click(pic(s, 'reminder')); await given(page, say, s, 'reminder', 'master');
            await choose(page, 'os'); await given(page, say, s, 'reminder', 'os');
            await page.click(pic(s, 'startup')); await given(page, say, s, 'startup', 'os');
          }
        }),
        part(`the alarm goes round on ${where}`, {at}, false, async page => {
          await ready(page);
          for (const s of own ? [own] : SETS) for (const q of ['full', 'os']) {
            await choose(page, q);
            // The page plays into a context that computes three turns at once.
            const far = await page.evaluate(async ([s, path]) => {
              const Real = window.AudioContext, rate = 48000, whole = 3.6 * rate, from = Math.round(.02 * rate); let made;
              window.AudioContext = class extends OfflineAudioContext { constructor() { super(2, from + 3 * whole, rate); made = this; } get state() { return 'running'; } resume() { return Promise.resolve(); } };
              const frame = document.createElement('iframe'); frame.src = location.pathname; document.body.append(frame); await new Promise(r => { frame.onload = r; });
              const w = frame.contentWindow; w.AudioContext = window.AudioContext; window.AudioContext = Real;
              if (path.includes('os-format')) w.document.getElementById('q-os').checked = true;
              w.document.querySelector(`.pic[data-s=${s}][data-e=alarm]`).click();
              for (let i = 0; i < 200 && !w.document.querySelector('.pic[aria-pressed=true]'); i++) await new Promise(r => setTimeout(r, 50));
              const out = await made.startRendering(), file = await new OfflineAudioContext(2, 8, rate).decodeAudioData(await (await fetch(path)).arrayBuffer());
              frame.remove();
              const turn = file.length; let most = 0, peak = 0;     // WebKit makes 172798 frames of the 79380 at 22 kHz: a turn is the file as this browser reads it
              for (const side of [0, 1]) { const x = out.getChannelData(side), y = file.getChannelData(Math.min(side, file.numberOfChannels - 1)); for (let i = 0; i < Math.min(3 * turn, x.length - from); i++) { most = Math.max(most, Math.abs(x[from + i] - y[i % turn])); peak = Math.max(peak, Math.abs(x[from + i])); } }
              return {most, peak, off: turn - whole};
            }, [s, '/' + place(s, 'alarm', q === 'os' ? 'os' : 'master')]);
            if (Math.abs(far.off) > 3 || far.peak < .05 || !(far.most <= 1e-4)) say(`three turns of the ${q} alarm of ${s} are not its file three times: ${JSON.stringify(far)}`);
          }
        }),
      ];
    }),
    ...['no-preference', 'reduce'].map(reducedMotion => part(`the line of the alarm, ${reducedMotion}`, {reducedMotion}, false, async page => {
      await open(page, 'people'); await painted(page); await page.click(pic('silk', 'alarm')); await playing(page, pic('silk', 'alarm'));
      const at = await page.evaluate(async at => { const c = document.querySelector(at).firstChild, out = []; for (let i = 0; i < 50; i++) { const d = c.getContext('2d').getImageData(0, 1, c.width, 1).data; let k = 0; while (k < c.width && !(d[4 * k] === 255 && d[4 * k + 1] === 255 && d[4 * k + 2] === 255 && d[4 * k + 3] > 250)) k++; out.push(k / c.width); await new Promise(r => setTimeout(r, 100)); } return out; }, pic('silk', 'alarm'));
      const last = i => at[i - 1] < 1 ? at[i - 1] : at[i - 2] ?? 1,     // one sample may fall on the edge, where no line is
        back = at.filter((v, i) => i && last(i) < 1 && v < last(i) - .5).length, stands = new Set(at).size === 1;
      if (reducedMotion === 'reduce' ? !stands : !back) say(`the line stands at ${at.filter((_, i) => i % 5 === 0).map(v => v.toFixed(2)).join(' ')}`);
    })),
    part('the same key again', {}, 'endless', async page => {
      for (const e of ['startup', 'alarm']) {
        if (e === 'alarm') await open(page, 'people');
        await page.focus(pic('silk', e)); await page.keyboard.press('2'); await playing(page, pic('silk', e)); await page.keyboard.press('2');
        if (!(await now(page)).endsWith(' Stopped.') || !await quiet(page) || !await shut(page)) say(`the same key again does not end ${e}`);
      }
    }),
    part('the keys 1, 2 and 3', {}, true, async page => {
      await open(page, 'people');
      if (!/keys 1, 2 and 3/.test(await page.textContent('#people .keys'))) say('an open group does not say that there are keys');
      const last = () => page.evaluate(() => `${heard.played.at(-1)} ${document.activeElement.className} ${document.activeElement.dataset.s}`);
      for (const [from, kind, e] of [[row('silk', 'error'), 'row', 'error'], [`#events ${pic('silk', 'error')}`, 'pic', 'error'], [pic('silk', 'startup'), 'pic', 'startup'], [pic('silk', 'alarm'), 'pic', 'alarm']]) {
        await page.focus(from);
        for (const [i, s] of SETS.entries()) {
          const n = await page.evaluate(() => heard.starts); await page.keyboard.press(String(i + 1));
          await page.waitForFunction(n => heard.starts > n, n).catch(() => {});
          if (await last() !== `/${place(s, e)} ${kind} ${s}`) say(`the key ${i + 1} on ${e} gives ${await last()}`);
        }
      }
      await stopped(page);
      // a second press of the same key ends a sound that is still on its way, as a second press on the picture does
      let go; const held = new Promise(done => { go = done; }), late = r => held.then(() => r.continue()).catch(() => {});
      await page.route('**/' + place('four-notes', 'reminder'), late); await page.focus(pic('silk', 'reminder'));
      const before = await page.evaluate(() => heard.starts); await page.keyboard.press('3'); await page.keyboard.press('3'); go(); await page.waitForTimeout(500);
      if (await page.evaluate(() => heard.starts) !== before || !await shut(page)) say('the same key again does not end a sound that loads');
      const n = await page.evaluate(() => heard.starts);
      for (const key of ['Control+1', 'Alt+1', 'Meta+1', '4', '0']) { await page.focus(pic('silk', 'alarm')); await page.keyboard.press(key).catch(() => {}); }
      for (const at of ['[data-row=error]', '#vol', '#people > summary']) { await page.focus(at); await page.keyboard.press('1'); }
      await page.waitForTimeout(300);
      if (await page.evaluate(() => heard.starts) !== n) say('a key plays where it has no business');
      await page.goto(address + '/sets/silk/'); await page.focus(pic('silk', 'error')); await page.keyboard.press('1'); await page.waitForTimeout(300);
      if (await page.evaluate(() => heard.starts) || await page.locator('.keys').count()) say('the page of one set has the keys of three');
    }),
    ...[390, 1280].map(width => part(`the addresses, ${width}`, {viewport: {width, height: 844}}, false, async (page, asked) => {
      const where = () => page.evaluate(() => { const b = document.activeElement, {top, bottom} = b.getBoundingClientRect(), bar = document.querySelector('.bar').getBoundingClientRect(); return {on: `${b.dataset.s} ${b.dataset.e}`, sight: top >= 0 && bottom <= innerHeight && (bar.bottom <= top + 1 || bar.top >= bottom - 1), said: document.getElementById('now').textContent}; });
      const there = async (s, e, how) => {
        await page.waitForFunction(([s, e]) => document.activeElement.dataset.e === e && document.activeElement.dataset.s === s, [s, e], {timeout: 5000}).catch(() => {});
        await page.waitForTimeout(200); const got = await where();
        if (got.on !== `${s} ${e}` || !got.sight || !/Press it to hear it/.test(got.said)) say(`${how} shows ${JSON.stringify(got)}`);
      };
      const go = async to => { await page.goto('about:blank'); await page.goto(address + to, {waitUntil: 'load'}); };
      for (const [s, e] of [['silk', 'alarm'], ['four-notes', 'volume'], ['endless-rise', 'error'], ['silk', 'startup']]) { await go(`/#${s}/${e}`); await there(s, e, `/#${s}/${e}`); }
      await go('/sets/silk/#alarm'); await there('silk', 'alarm', '/sets/silk/#alarm');
      await go('/#silk/alarm'); await there('silk', 'alarm', 'an address');
      await page.evaluate(() => { location.hash = '#four-notes/charging'; }); await there('four-notes', 'charging', 'a changed address');
      const opened = () => page.evaluate(() => [...document.querySelectorAll('details[open]')].map(d => d.id).join());
      if (await opened() !== 'power') say(`a changed address leaves ${await opened()} open`);
      await page.goBack(); await there('silk', 'alarm', 'Back'); await page.goForward(); await there('four-notes', 'charging', 'Forward');
      if (asked.length || await page.evaluate(() => heard.starts)) say('an address plays or loads a sound');
      const long = await page.evaluate(() => history.length); await page.click(pic('silk', 'charging')); await playing(page, pic('silk', 'charging'));
      if (await page.evaluate(() => location.hash) !== '#silk/charging' || await page.evaluate(() => history.length) !== long) say(`after a press the address is ${page.url()}, with ${await page.evaluate(() => history.length) - long} new entries`);
      // the sound that the page names and the one that it gives are the same: with an address the WAV of the one before goes
      await page.click('#stop'); await page.evaluate(() => { location.hash = '#silk/alarm'; }); await there('silk', 'alarm', 'an address after a sound');
      if (await page.isVisible('#wav')) say('beside the sound of an address stands the WAV of another one');
      await choose(page, 'os'); if (await page.isVisible('#wav')) say('another quality brings back the WAV of a sound that the page does not name');
      await page.click(pic('silk', 'alarm')); await playing(page, pic('silk', 'alarm')); await page.evaluate(() => { location.hash = '#four-notes/charging'; }); await there('four-notes', 'charging', 'an address while a sound plays');
      if (!await quiet(page) || !await shut(page) || await opened() !== 'power') say('an address that closes the group of a sound that plays does not end it');
      for (const no of ['silk', 'silk/nothing', 'nobody/alarm', '%', '%3Cimg%20src=x%20onerror=alert(1)%3E', 'constructor/alarm', 'groups', 'people', '']) {
        await go(`/#${no}`); await page.waitForTimeout(150);
        if (await page.evaluate(() => document.querySelector('details[open]') || document.activeElement.dataset?.e || !/^Tap any picture/.test(document.getElementById('now').textContent))) say(`the address /#${no} changes the page`);
      }
      await go('/'); const first = await page.evaluate(() => document.getElementById('now').textContent);     // the same on the open page, after addresses that opened two groups
      for (const no of ['nobody/alarm', 'silk/nothing', '%', 'groups', 'main', 'people', 'devices', '']) {
        for (const [s, e] of [['silk', 'volume'], ['silk', 'alarm']]) { await page.evaluate(to => { location.hash = to; }, `#${s}/${e}`); await there(s, e, 'a changed address'); }
        await page.evaluate(to => { location.hash = to; }, `#${no}`); await page.waitForTimeout(300);
        if (await page.evaluate(first => document.querySelector('details[open]') || document.activeElement.dataset?.e || document.getElementById('now').textContent !== first, first)) say(`the address /#${no} on the open page leaves what the one before it opened`);
      }
      await page.click('#devices > summary'); await page.evaluate(() => { location.hash = '#silk/alarm'; }); await there('silk', 'alarm', 'a changed address'); await page.evaluate(() => { location.hash = '#nobody'; }); await page.waitForTimeout(300);
      if (await page.evaluate(() => [...document.querySelectorAll('details[open]')].map(d => d.id).join()) !== 'devices') say('an address that names nothing closes a group that the person opened');
      await go('/sets/silk/'); await page.click('a[href="/#silk/alarm"]'); await there('silk', 'alarm', 'the link of a set'); await page.goBack({waitUntil: 'load'});
      if (new URL(page.url()).pathname !== '/sets/silk/') say(`Back from the first page leads to ${page.url()}`);
    })),
    ...SETS.map(s => part(`the page of ${s}`, {at: `/sets/${s}/`}, true, async (page, asked, say) => {
      await painted(page).catch(() => say('its pictures are not painted'));
      const other = await page.evaluate(() => performance.getEntriesByType('resource').map(r => new URL(r.name).pathname).filter(p => p.startsWith('/pictures/')));
      if (other.length !== GROUPS.length + 1 || other.some(p => !p.startsWith(`/pictures/${s}-`))) say(`it loads ${other.join(', ')}`);
      for (const q of ['os', 'full']) {
        await choose(page, q);
        for (const e of ALL) {
          const n = await page.evaluate(() => heard.starts); const hit = await press(page, `.cell ${pic(s, e)}`); await page.waitForFunction(n => heard.starts > n, n).catch(() => say(`${e} does not play, and the press went to ${hit}`));
          const got = await page.evaluate(() => `${heard.played.at(-1)} ${location.pathname}${location.hash}`);
          if (got !== `/${place(s, e, q === 'os' ? 'os' : 'master')} /sets/${s}/#${e}`) say(`${e} gives ${got}`); await stopped(page);
        }
      }
      await page.evaluate(() => { heard.played.length = 0; }); await page.click(`[data-all=${s}]`); await says(page, 'Finished.');
      if (await page.evaluate(() => heard.played.join()) !== ROW.map(e => '/' + place(s, e)).join()) say('"Play all six" plays others');
      if (!read('sitemap.xml').toString().includes(`/sets/${s}/</loc>`)) say('the sitemap does not name it');
      const [home, about] = [read('index.html').toString(), read(`sets/${s}/index.html`).toString()], of = t => [t.match(/<title>(.*?)<\/title>/)[1], t.match(/name="description" content="(.*?)"/)[1]];
      if (!home.includes(`href="/sets/${s}/"`)) say('the first page does not lead to it');
      if (of(home).some((v, i) => v === of(about)[i]) || of(about).some(v => !v.includes(TITLE[s]))) say(`it is called ${of(about).join(' | ')}`);
    })),
    ...SETS.map(s => part(`the page of ${s} without a script`, {at: `/sets/${s}/`, javaScriptEnabled: false}, true, async (page, asked, say) => {
      const text = await page.innerText('main'), missing = ALL.flatMap(e => [WORDS[e].name, WORDS[e].use, WORDS[e].says[s]]).filter(t => !text.includes(t));
      if (missing.length) say(`it does not say ${missing.slice(0, 3).join('; ')}`);
      const links = await page.locator('#take a[download]').evaluateAll(all => all.map(a => a.getAttribute('href'))).catch(() => (read(`sets/${s}/index.html`).toString().match(/href="\/download\/[^"]+"/g) ?? []).map(h => h.slice(6, -1)));
      if (links.join() !== `/download/${s}-full.zip,/download/${s}-os.zip`) say(`it offers ${links}`);
      for (const other of SETS.filter(o => o !== s)) if (!await page.locator(`.others a[href="/sets/${other}/"]`).count()) say(`it does not lead to ${other}`);
    })),
    ...[390, 1280].flatMap(width => ['/', ...SETS.map(s => `/sets/${s}/`)].map(at => part(`what a picture says on ${at}, ${width}`, {at, viewport: {width, height: 844}}, 'endless', async (page, asked, say) => {
      const lasts = (s, e) => `${(Math.floor((Math.round(drawn[s][e].d * 100) + 5) / 10) / 10).toFixed(1)} s`;     // from the first tone on, as the picture shows it
      const own = at === '/' ? null : at.split('/')[2], one = pic(own || 'silk', 'reminder');
      if (!own) await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
      for (const what of await page.evaluate(([own, long, names]) => {
        const seen = x => !!x && x.getClientRects().length > 0 && x.getBoundingClientRect().width > 8, bad = [];
        for (const c of document.querySelectorAll(own ? '.ones .cell, .front .set' : '#groups .cell')) {
          const i = c.querySelector('.pic i'), {s, e} = c.querySelector('.pic').dataset, front = c.matches('.front .set'), name = c.querySelector(own ? 'h3' : 'b'), alpha = Number(getComputedStyle(i).backgroundColor.match(/[\d.]+/g)[3] ?? 1);
          if (!seen(i) || i.textContent !== (front ? `${names.events[e]}, ` : '') + long[s][e]) bad.push(`${c.id} does not show that it lasts ${long[s][e]}`);
          if (alpha < .8 || !/^rgba?\(6, 16, 46/.test(getComputedStyle(i).backgroundColor)) bad.push(`the length of ${c.id} has no dark ground`);
          if (!front && (!seen(name) || name.textContent !== (own ? names.events[e] : names.sets[s]))) bad.push(`${c.id} does not show ${own ? 'its name' : 'its set'}`);
        }
        if (!own && (!seen(document.querySelector('#groups h2')) || document.querySelector('#groups h2').textContent !== `${document.querySelectorAll('#groups .ev').length} more sounds in every set`)) bad.push('the line above the groups does not say how many more sounds there are');
        if (own && !seen(document.querySelector('.vol span'))) bad.push('the loudness has no word');
        const head = document.querySelector('.sound-head').getBoundingClientRect(), beside = document.querySelector('.front>div:last-child')?.getBoundingClientRect();
        if (own && beside.top < head.bottom) bad.push('the words beside the picture stand on the wallpaper');
        return bad;
      }, [own, Object.fromEntries(SETS.map(s => [s, Object.fromEntries(ALL.map(e => [e, lasts(s, e)]))])), {events: Object.fromEntries(ALL.map(e => [e, WORDS[e].name])), sets: TITLE}])) say(what);
      const icons = () => page.$eval(one, b => [...b.querySelectorAll('svg')].filter(x => x.getClientRects().length).map(x => ({'M3 1l10 6-10 6z': 'on', 'M2 2h10v10H2z': 'off'})[x.querySelector('path').getAttribute('d')]).join());
      if (await icons() !== 'on') say('a sound that waits does not show the triangle');
      await page.click(one); await playing(page, one);
      if (await icons() !== 'off') say('a sound that plays does not show that a press stops it');
      await page.click('#stop'); if (await icons() !== 'on') say('a sound that was stopped does not show the triangle again');
      if (own) { await page.click('a[href="#take"]'); if (!await page.evaluate(() => { const r = document.getElementById('take').getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; })) say('"Download the set" does not lead to the downloads'); }
    }))),
    ...['', ...SETS].flatMap(own => {
      const at = own ? `/sets/${own}/` : '/', where = own ? `the page of ${own}` : 'the first page', groups = words.groups.filter((_, i) => own || i).map(g => [g.id, Object.keys(g.events)]);
      const every = act => async (page, asked, say) => {
        for (const [i, [g, es]] of groups.entries()) {
          const s = own || SETS[i % many], e = es[i % es.length], n = await page.evaluate(() => heard.starts);
          if (!own) await act(page, `#${g} > summary`);
          await act(page, pic(s, e));
          await page.waitForFunction(([n, p]) => heard.starts > n && heard.played.at(-1) === p, [n, '/' + place(s, e)]).catch(() => say(`${s} ${e} in ${g} does not play`));
        }
      };
      return [
        part(`touch in every group on ${where}`, {at, viewport: {width: 390, height: 844}, hasTouch: true}, true, every((page, what) => page.tap(what))),
        part(`the keyboard in every group on ${where}`, {at}, true, every((page, what) => page.press(what, 'Enter'))),
      ];
    }),
    ...['/', ...SETS.map(s => `/sets/${s}/`)].flatMap(at => ['light', 'dark'].flatMap(colorScheme => [390, 1280].map(width => part(`what helps a reader on ${at}, ${colorScheme}, ${width}`, {at, colorScheme, viewport: {width, height: 844}, reducedMotion: 'reduce'}, true, async (page, asked, say) => {
      await page.evaluate(axe);
      const look = async state => {
        const {violations} = await page.evaluate(() => window.axe.run(document, {runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']}));
        for (const v of violations) say(`${state}: ${v.id}: ${v.nodes[0].target}`);
      };
      await look('as it opens'); if (at === '/') await open(page, ...GROUPS.map(([g]) => g));
      await page.click(pic(at === '/' ? 'silk' : at.split('/')[2], 'message')); await stopped(page); await look('after a press');
    })))),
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
      await choose(page, 'os');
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
    // WebKit of Playwright gives this ear no sample; the other parts prove the player there.
    ...(engine === 'webkit' ? [] : [part('what reaches the speaker', {}, false, async page => {
      // Everything that goes to the speaker is written down, sample by sample, left and right in turn.
      await page.evaluate(async late => {
        const Context = window.AudioContext, {connect} = AudioNode.prototype;
        const code = URL.createObjectURL(new Blob([`registerProcessor('ear', class extends AudioWorkletProcessor { process([[left, right = left]]) { const both = new Float32Array(256); left?.forEach((v, i) => { both[2 * i] = v; both[2 * i + 1] = right[i]; }); this.port.postMessage(both); return true; } })`], {type: 'text/javascript'}));
        // The page sees the clock of the sound late, as it does on a busy computer.
        const {get} = Object.getOwnPropertyDescriptor(BaseAudioContext.prototype, 'currentTime');
        window.AudioContext = function (how) { heard.how = how; heard.ctx = new Context(how); Object.defineProperty(heard.ctx, 'currentTime', {get: () => Math.max(0, get.call(heard.ctx) - late)}); heard.ready = heard.ctx.audioWorklet.addModule(code); return heard.ctx; };
        AudioNode.prototype.connect = function (to, ...more) {
          if (to === heard.ctx.destination) heard.ready.then(() => { const ear = new AudioWorkletNode(heard.ctx, 'ear', {numberOfOutputs: 0}); ear.port.onmessage = m => heard.out.push(...m.data); connect.call(this, ear); });
          return connect.call(this, to, ...more);
        };
      }, engine === 'firefox' ? .05 : .07);     // the clock of Firefox is late by itself too
      // How far the sound falls from 10 ms to the next before the silence: 1 when nothing falls, some 3 in a glide, very far in a cut.
      const end = () => page.evaluate(async () => {
        const x = heard.out, loud = part => Math.max(...part.map(Math.abs)), ms = 2 * heard.ctx.sampleRate / 1000;
        let last = x.length;
        for (let i = 0; i < 40 && x.length - last < 50 * ms + 1; i++) {     // until 50 ms of silence have come
          await new Promise(r => setTimeout(r, 100));
          last = x.length - 1;
          while (last > 0 && Math.abs(x[last]) < 1e-5) last--;
        }
        const before = loud(x.slice(Math.max(0, last - 150 * ms), last));
        heard.out = [];
        // Left and right each for itself: a cut on one side hides behind the other.
        const falls = [0, 1].map(side => {
          const mine = x.filter((_, i) => i % 2 === side), steps = [];
          for (let at = (last - 150 * ms) / 2; at < (last + 20 * ms) / 2; at += 5 * ms) steps.push(loud(mine.slice(Math.max(0, at), at + 5 * ms)));
          return Math.max(...steps.slice(1).map((v, i) => steps[i] > before / 50 ? steps[i] / (v + 1e-9) : 1));
        });
        const fall = Math.max(...falls);
        return {before, fall, silent: x.length - last > 50 * ms};
      });
      // Once more when it fails: a computer that stalls for a moment cuts a sound too, but a fault of the player is there every time.
      const clean = async (what, act) => {
        let got;
        for (let i = 0; i < 2; i++) {
          await act();
          got = await end();
          if (got.before > .001 && got.fall < 10 && got.silent) return;
        }
        say(`${what} is cut off with a pop: ${JSON.stringify(got)}`);
      };
      const begin = async () => {
        await page.click(pic('silk', 'startup'));
        await playing(page, pic('silk', 'startup'));
        await page.waitForTimeout(1500);
      };
      await clean('a stopped sound', async () => { await begin(); await page.click('#stop'); });
      if (await page.evaluate(() => heard.how?.latencyHint) !== 'playback') say('the sound has the smallest buffer, which crackles on a busy computer');
      await clean('a stopped alert', async () => {
        const before = await page.evaluate(() => heard.starts);
        await page.click('#again');
        await page.waitForFunction(n => heard.starts >= n + 5, before);
        await page.waitForTimeout(900);
        await page.click('#stop');
      });
      await clean('a sound that is turned down', async () => { await page.keyboard.press('Escape'); await page.fill('#vol', '80'); await begin(); await page.fill('#vol', '0'); });
    })]),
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
      await page.waitForFunction(() => document.getElementById('now').textContent.endsWith('. Finished.'));
      const six = await told(), all = ROW.map((e, i) => `${i + 1} of 6: Silk, ${NAME[e]}`);
      if (six.join() !== all.join()) say(`"Play all six" says ${six.join('; ')}`);
      const heard = async (what, wanted) => { const got = await page.evaluate(() => heard.played.splice(0)); if (got.join() !== wanted.map(p => '/' + p).join()) say(`${what} plays ${got.join('; ')}`); };
      await heard('"Play all six"', ROW.map(e => place('silk', e)));
      const order = await page.evaluate(() => [...document.querySelectorAll('.set')].map(s => s.dataset.s));
      for (const e of ['error', 'startup']) {
        await page.evaluate(() => { document.getElementById('now').textContent = ''; });
        await page.click(`[data-row=${e}]`);
        await page.waitForFunction(() => document.getElementById('now').textContent.endsWith('. Finished.'));
        const three = await told();
        if (three.join() !== order.map((s, i) => `${i + 1} of ${many}: ${TITLE[s]}, ${NAME[e]}`).join()) say(`"Compare all three" says ${three.join('; ')}`);
        await heard('"Compare all three"', order.map(s => place(s, e)));
      }
      await page.evaluate(() => { document.getElementById('now').textContent = ''; });
      await page.click('#again');
      await page.waitForFunction(() => document.getElementById('now').textContent.endsWith('. Finished.'));
      await heard('the alert five times', Array(5).fill(place('endless-rise', 'notify')));
    }),
    part('loudness', {}, false, async page => {
      await page.click(pic('silk', 'startup'));
      await playing(page, pic('silk', 'startup'));
      const level = () => page.evaluate(() => heard.gains[0].gain.value), loud = await level();
      await page.fill('#vol', '40');
      const under = most => page.waitForFunction(most => heard.gains[0].gain.value < most, most, {timeout: 3000});
      await under(loud * .5).catch(() => say('the loudness does not follow its control'));
      await page.fill('#vol', '0');
      await under(.001).catch(() => say('the lowest loudness is not silent'));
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
    part('an answer that says no', {}, true, async page => {
      let asked = 0;     // a refusal is no sound, whatever comes with it
      await page.route('**/' + place('silk', 'error'), r => asked++ ? r.continue() : r.fulfill({status: 500, contentType: 'audio/wav', body: read(place('silk', 'error'))}));
      await page.click(row('silk', 'error'));
      await page.waitForFunction(() => /didn't load/.test(document.getElementById('now').textContent)).catch(() => say('a refused sound plays'));
      await page.click(row('silk', 'error'));
      await page.waitForFunction(() => heard.starts).catch(() => say('a refused sound is not asked for again'));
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
      let dropped = false;
      await page.route('**/' + place('silk', 'notify'), () => {});     // the next one does not arrive in full quality
      page.on('requestfailed', r => { dropped ||= r.url().endsWith(place('silk', 'notify')); });
      await page.click('[data-all=silk]');
      await page.waitForFunction(() => heard.starts === 1);
      if (new Set(asked).size > 2) say(`${new Set(asked).size} sounds are loaded for the first one`);
      await choose(page, 'os');
      await page.waitForFunction(() => document.getElementById('now').textContent.endsWith('. Finished.'));
      const got = await page.evaluate(() => heard.played.join('; '));
      if (got !== ROW.map((e, i) => '/' + place('silk', e, i ? 'os' : 'master')).join('; ')) say(`another quality does not count for the sounds that follow: ${got}`);
      if (!dropped) say('the next sound is still loaded in the quality that was left');
    }),
    part('another quality before it arrived', {}, true, async (page, asked) => {
      await page.route('**/' + place('silk', 'startup'), () => {});
      await page.click(pic('silk', 'startup'));
      await page.waitForTimeout(300);
      await choose(page, 'os');
      await page.waitForFunction(() => heard.starts).catch(() => {});
      const got = await page.evaluate(() => heard.played.join());
      if (got !== '/' + place('silk', 'startup', 'os')) say(`another quality before the sound arrived plays ${got || 'nothing'}`);
    }),
    part('another quality while the page wakes up', {}, true, async page => {
      await page.evaluate(() => {
        const Context = AudioContext;
        window.AudioContext = function (how) {
          const made = heard.ctx = new Context(how);
          let awake = false;
          Object.defineProperty(made, 'state', {get: () => awake ? 'running' : 'suspended'});
          made.resume = () => new Promise(done => { (heard.wake ??= []).push(() => { awake = true; done(); }); });
          return made;
        };
      });
      const come = page.waitForResponse(r => r.url().endsWith(place('silk', 'error')));
      await page.click(row('silk', 'error'));
      await (await come).finished();
      await page.waitForFunction(() => heard.wake.length > 1);     // the press asked once, and the sound that arrived asked again
      await choose(page, 'os');
      await page.evaluate(() => heard.wake.forEach(up => up()));
      await page.waitForFunction(() => heard.starts).catch(() => {});
      const got = await page.evaluate(() => heard.played.join());
      if (got !== '/' + place('silk', 'error', 'os')) say(`another quality while the page wakes up plays ${got || 'nothing'}`);
    }),
    part('a page that falls asleep while it loads', {}, true, async page => {
      let go;
      await page.route('**/' + place('silk', 'error'), async r => { await new Promise(done => { go = done; }); await r.continue(); });
      await page.evaluate(() => { const Context = AudioContext; window.AudioContext = function (how) { return heard.ctx = new Context(how); }; });
      await page.click(row('silk', 'error'));
      await page.waitForFunction(() => heard.ctx.state === 'running');
      await page.evaluate(() => { heard.ctx.resume = () => new Promise(() => {}); return heard.ctx.suspend(); });
      go();
      await page.waitForFunction(() => /holds the sound back/.test(document.getElementById('now').textContent)).catch(() => say('a sound that arrives in a sleeping page shows as playing'));
      if (await page.evaluate(() => heard.starts)) say('a sound begins in a sleeping page');
    }),
    part('a page that falls asleep while it plays', {}, false, async page => {
      await page.evaluate(() => { const Context = AudioContext; window.AudioContext = function (how) { return heard.ctx = new Context(how); }; });
      await page.click(pic('silk', 'startup'));
      await playing(page, pic('silk', 'startup'));
      await page.evaluate(() => heard.ctx.suspend());
      await page.waitForFunction(() => /holds the sound back/.test(document.getElementById('now').textContent)).catch(() => say('a sound that falls asleep shows as playing'));
      if (!await page.isDisabled('#stop') || await page.$('[data-e][aria-pressed=true]')) say('a sound that falls asleep leaves the page playing');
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
      await page.click('#again');
      await page.waitForFunction(() => !document.getElementById('stop').disabled);
      if (!await seen()) say('Stop is out of reach while the alert plays five times');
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
      await page.tap(row('four-notes', 'error'));
      await playing(page, row('four-notes', 'error'));
      if (await page.evaluate(() => heard.played.at(-1)) !== '/' + place('four-notes', 'error')) say('a tap on a row does not play its sound');
    })]),
    ...['light', 'dark'].flatMap(colorScheme => [390, 1280].map(width => part(`the release, ${colorScheme}, ${width}`, {colorScheme, viewport: {width, height: 844}}, true, async page => {
      const shown = await page.locator('#release').count();
      if (!release.version) { if (shown) say('the page names a release, and there is none'); return; }
      if (!shown) return say('the page does not name the release');
      const text = await page.textContent('#release'), link = page.locator('#release a');
      if (!text.includes(release.version) || !text.includes(release.date) || await link.getAttribute('href') !== release.address) say(`the page says of the release: ${text}`);
      if (await link.getAttribute('href') && !(await link.textContent()).includes('version')) say('the link to the release has no name of its own');
      let reached = false;
      for (const key of engine === 'webkit' ? ['Tab', 'Alt+Tab'] : ['Tab']) {     // Safari has a setting for which of the two goes to links
        await page.focus('#take p a[download]');
        for (let i = 0; i < 2; i++) await page.keyboard.press(key);
        reached ||= await link.evaluate(a => a === document.activeElement);
      }
      if (!reached) say('the link to the release is not reached by keyboard after the ZIPs');
      if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say('the page is wider than the window');
      const [own, above] = await page.evaluate(() => ['#release', '#take .take'].map(s => { const {left, right} = document.querySelector(s).getBoundingClientRect(); return [left, right]; }));
      if (own.join() !== above.join()) say(`the sentence of the release goes from ${own.join(' to ')}, and the ZIPs from ${above.join(' to ')}`);
    }))),
    ...['/docs/', '/docs/use/'].map(from => part(`the map of the events from ${from}`, {viewport: {width: 390, height: 844}}, true, async page => {
      await page.goto(new URL(from, address).href);
      const link = page.locator('main a[href$="/docs/events/"]:not(nav a)');     // the links of the text, not the list beside it
      if (await link.count() !== (from === '/docs/' ? 1 : 2)) say(`${from} has ${await link.count()} links to the map of the events`);
      await link.first().click();
      await page.waitForURL('**/docs/events/');
      const heard = map.events.filter(e => 'sound' in e), silent = map.events.filter(e => 'silent' in e);
      const shown = await page.evaluate(() => {
        const after = (title, tag) => { let at = [...document.querySelectorAll('h2')].find(h => h.textContent === title); while (at && at.tagName !== tag && !at.querySelector?.(tag)) at = at.nextElementSibling; return at?.tagName === tag ? at : at?.querySelector(tag); };
        return [[...after('Which events have a sound?', 'TABLE').tBodies[0].rows].map(r => [...r.cells].map(c => c.textContent.trim()).join('|')),
          ...['Which events are silent, and why?', 'What do other systems call these events?'].map(title => [...after(title, 'UL').children].map(l => l.textContent.trim()))];
      });
      const want = [heard.map(e => `${e.event}|${e.means}|${e.sound}${e.sound in listed.events ? '' : ', not made yet'}`), silent.map(e => `${e.event}: ${e.means}. ${e.silent}${e.left ? ' Left to the system.' : ''}`)];
      for (const [k, what] of ['events with a sound', 'silent events'].entries()) if (shown[k].join('\n') !== want[k].join('\n')) say(`the ${what} on the page are not those of events.json`);
      if (shown[2].map(l => l.split(':')[0]).join() !== map.events.map(e => e.event).join()) say('the names of other systems do not have a line for each event');
    })),
    part('the alarm of the guide', {}, false, async page => {
      await page.goto(`${address}/docs/use/`, {waitUntil: 'load'});
      const code = await page.evaluate(() => [...document.querySelectorAll('pre')].map(p => p.textContent).filter(t => t.includes('fetch("alarm.wav"')));
      if (code.length !== 1) return say(`the guide has ${code.length} examples for the alarm`);
      const wav = {contentType: 'audio/wav', body: read(place('four-notes', 'alarm', 'os'))};
      let answer = r => r.fulfill(wav);
      const page_of = text => r => r.fulfill({contentType: 'text/html', body: `<!doctype html><title>Alarm</title>${text}`});
      await page.route('**/example/', page_of(code[0]));
      await page.route('**/example/alarm.wav', r => answer(r));
      // Every context is kept, with an ear at its end; "deaf" lets the browser refuse, "none" gives it no way to play, and "whole" computes 8 seconds at once.
      await page.addInitScript(() => {
        window.made = []; window.told = [];
        addEventListener('DOMContentLoaded', () => { const at = document.getElementById('alarm'); if (at) new MutationObserver(() => told.push(at.textContent)).observe(at, {childList: true}); });
        const later = window.setTimeout;
        window.setTimeout = (what, ms, ...more) => later(what, window.hurry && ms === 10000 ? 1000 : ms, ...more);     // nobody waits ten seconds here
        const Real = AudioContext, {connect} = AudioNode.prototype;
        AudioNode.prototype.connect = function (to, ...more) { if (this.context.ear && to === this.context.destination) connect.call(this, this.context.ear); return connect.call(this, to, ...more); };
        window.AudioContext = class extends Real { constructor() { if (window.none) throw Error('no audio'); super(); this.ear = this.createAnalyser(); made.push(this); } resume() { return window.deaf ? new Promise(() => {}) : super.resume(); } };
        window.loud = c => { const x = new Float32Array(c.ear.fftSize); c.ear.getFloatTimeDomainData(x); return Math.max(...x.map(Math.abs)); };
      });
      await page.goto(`${address}/example/`);
      const press = name => page.getByRole('button', {name}).click(), state = () => page.evaluate(() => made.map(c => c.state).join()), text = () => page.textContent('#alarm');
      const says = want => page.waitForFunction(want => document.getElementById('alarm').textContent === want, want), ON = 'The alarm goes on until you press Stop.', NOT = 'The alarm cannot be played.';
      const sounds = after => page.waitForFunction(after => { const c = made.at(-1); return c.state === 'running' && c.currentTime > after && loud(c) > .01; }, after);
      // Firefox needs a moment until a context that was closed says so.
      const over = many => page.waitForFunction(many => made.length === many && made.every(c => c.state === 'closed') && !document.getElementById('alarm').textContent, many, {timeout: 5000}).then(() => true, () => false);
      await press('Set off'); await says(ON); await press('Set off');
      if (await state() !== 'running') say(`a second start makes another alarm: ${await state()}`);
      await sounds(4.2);     // the second turn
      await press('Stop');
      if (!await over(1)) say(`after Stop the alarm is ${await state()} and the page says "${await text()}"`);
      let go; answer = async r => { await new Promise(done => { go = done; }); await r.fulfill(wav); };
      const asked = page.waitForRequest('**/example/alarm.wav');
      await press('Set off'); await asked; await press('Stop'); go(); await page.waitForTimeout(500);
      if (!await over(2)) say(`stopped while loading, the alarm is ${await state()} and the page says "${await text()}"`);
      let begun = 2, requests = 0;     // each start below is a new alarm that asks for the file, and after each failure the next start plays
      page.on('request', r => { if (r.url().endsWith('/example/alarm.wav')) requests++; });
      const good = r => r.fulfill(wav), flag = (name, on) => page.evaluate(([name, on]) => { window[name] = on; }, [name, on]);
      for (const [what, how, name] of [['is not there', r => r.fulfill({status: 404, body: ''})], ['is no sound', r => r.fulfill({contentType: 'audio/wav', body: 'no'})], ['does not come', r => r.abort()], ['the browser refuses to play', good, 'deaf'], ['the browser has no way to play', good, 'none']]) {
        const before = requests, asks = name !== 'none';
        answer = how; if (name) await flag(name, true);
        await press('Set off'); await says(NOT).catch(() => say(`an alarm that ${what} says nothing`));
        if (asks) begun++;
        const shut = await page.waitForFunction(many => made.length === many && made.every(c => c.state === 'closed'), begun, {timeout: 5000}).then(() => true, () => false);
        if (!shut || requests !== before + asks) say(`after an alarm that ${what} there are ${await state()} and ${requests - before} requests`);
        answer = good; if (name) await flag(name, false);
        await press('Set off'); begun++;
        await says(ON).then(() => sounds(.1)).catch(() => say(`after an alarm that ${what} no other can be set off`));
        await press('Stop');
        if (!await over(begun)) say(`after an alarm that ${what} the next one does not stop`);
      }
      // A server of its own takes the request and sends nothing, or half of the file: the page says that it loads and gives up in time, and Stop ends the download.
      const seen = [];     // each request for the sound: how much was sent, and how long the connection stayed
      let way = 'good';
      const slow = createServer((q, a) => {
        if (!q.url.endsWith('.wav')) { a.setHeader('Content-Type', 'text/html'); a.end(`<!doctype html><title>Alarm</title><link rel="icon" href="data:,">${code[0]}`); return; }
        const own = {way, from: Date.now(), sent: 0}; seen.push(own); a.on('close', () => { own.held = Date.now() - own.from; });
        if (way !== 'head') { a.writeHead(200, {'Content-Type': 'audio/wav', 'Content-Length': wav.body.length}); own.sent = way === 'body' ? 9000 : wav.body.length; a.write(wav.body.subarray(0, own.sent)); }
        if (way === 'good') a.end();
      });
      await new Promise(done => slow.listen(0, '127.0.0.1', done));
      const until = async what => { for (let i = 0; i < 100 && !what(); i++) await page.waitForTimeout(50); return what(); };
      await page.goto(`http://127.0.0.1:${slow.address().port}/slow/`); begun = 0;
      for (const where of ['head', 'body']) {
        way = where; seen.length = 0; await flag('hurry', true); await page.evaluate(() => { told.length = 0; });
        await press('Set off'); begun++;
        await says(NOT).catch(() => say(`an alarm whose ${where} hangs waits for ever`));
        if (!await page.waitForFunction(many => made.length === many && made.every(c => c.state === 'closed'), begun, {timeout: 5000}).then(() => true, () => false)) say(`an alarm whose ${where} hangs leaves ${await state()}`);
        if (await page.evaluate(() => told[0]) !== 'The alarm is loading.') say(`an alarm whose ${where} hangs says ${await page.evaluate(() => told.join(' | '))}`);
        if (!await until(() => seen[0]?.held) || seen.length !== 1 || seen[0].sent !== (where === 'body' ? 9000 : 0) || seen[0].held < 700) say(`the ${where} did not hang: ${JSON.stringify(seen)}`);
        await flag('hurry', false);     // now only Stop can end the download
        await press('Set off'); begun++; await until(() => seen.length === 2); await press('Stop');
        if (!await until(() => seen[1]?.held)) say(`Stop leaves the download running while its ${where} hangs`);
        way = 'good'; await press('Set off'); begun++;
        await says(ON).then(() => sounds(.1)).catch(() => say(`after Stop on an alarm whose ${where} hangs no other can be set off`));
        await press('Stop'); if (!await over(begun)) say(`the alarm after one whose ${where} hung does not stop`);
      }
      slow.closeAllConnections(); slow.close();
      await page.goto(`${address}/example/`); answer = good; begun = 0;
      // The beat as it leaves the browser: the loudness of each 256 frames over two turns. The second turn has to follow the first one in 3.6 s, to 20 ms.
      const beat = () => page.evaluate(async () => {
        const c = made.at(-1), rate = c.sampleRate, code = `registerProcessor('beat', class extends AudioWorkletProcessor { constructor() { super(); this.n = 0; this.v = 0; } process([[x]]) { for (const v of x ?? []) this.v = Math.max(this.v, Math.abs(v)); if (++this.n % 2 === 0) { this.port.postMessage(this.v); this.v = 0; } return true; } })`;
        await c.audioWorklet.addModule(URL.createObjectURL(new Blob([code], {type: 'text/javascript'})));
        const out = [], node = new AudioWorkletNode(c, 'beat', {numberOfOutputs: 0}), turn = 3.6 * rate / 256, need = Math.ceil(2 * turn + 30);
        node.port.onmessage = m => out.push(m.data); c.ear.connect(node);
        for (let i = 0; i < 300 && out.length < need; i++) await new Promise(r => setTimeout(r, 100));
        if (out.length < need) return {off: NaN, loud: 0};     // a browser that stopped computing
        // Where the loudness jumps, the second turn is laid over the first one, and the shift that fits best is the time between them.
        const rise = out.map((v, i) => Math.max(0, v - (out[i - 3] ?? v))), fits = lag => { let sum = 0; for (let i = 3; i < turn; i++) { const at = i + lag, k = Math.floor(at), f = at - k; sum += rise[i] * (rise[k] * (1 - f) + rise[k + 1] * f); } return sum; };
        let best = [0, 0]; for (let d = -25; d <= 25; d += .25) { const f = fits(turn + d); if (f > best[0]) best = [f, d]; }
        return {off: Math.round(best[1] * 256000 / rate), loud: Math.max(...out)};
      });
      if (engine !== 'webkit') {
        await press('Set off'); begun++; await says(ON); await sounds(.1);
        const own = await beat(); if (!(Math.abs(own.off) <= 20) || own.loud < .01) say(`the second turn of the alarm comes ${own.off} ms beside the beat, at a loudness of ${own.loud}`);
        await press('Stop'); await over(begun);
        await page.route('**/example/late/', page_of(code[0].replace('"alarm.wav"', '"../alarm.wav"').replace('loop: true', 'loop: false').replace('source.start();', 'source.start(); const late = new AudioBufferSourceNode(mine.sound, {buffer}); late.connect(mine.sound.destination); late.start(mine.sound.currentTime + buffer.duration + .06);')));
        await page.goto(`${address}/example/late/`); await press('Set off'); await says(ON); await sounds(.05);
        const late = await beat(); if (!(Math.abs(late.off - 60) <= 20)) say(`a second turn that is 60 ms late is heard as ${late.off} ms`);
        await page.goto(`${address}/example/`);
      }
      const apart = await page.evaluate(async () => {
        window.AudioContext = class extends OfflineAudioContext { constructor() { super(1, 8 * 22050, 22050); window.whole = this; } resume() { return Promise.resolve(); } close() {} };
        await begin();
        const x = (await whole.startRendering()).getChannelData(0), turn = 79380;
        let most = 0, peak = 0;
        for (let i = 0; i < turn; i++) { most = Math.max(most, Math.abs(x[i] - x[i + turn])); peak = Math.max(peak, Math.abs(x[i])); }
        end();
        return peak > .1 ? most : 1;
      });
      if (apart > 1e-4) say(`the second turn of the alarm is not the first one again: ${apart}`);
    }),
    ...(engine !== 'chromium' ? [] : [part('the downloads', {}, true, async page => {
      const links = await page.evaluate(() => [...document.querySelectorAll('#take a[download]')].map(a => [a.getAttribute('href'), a.textContent + (a.closest('p')?.textContent ?? '')]));
      const offered = [...listed.sets.flatMap(s => ['full', 'os'].map(q => `/download/${s.id}-${q}.zip`)), '/download/impossible-sounds.zip'];
      if (links.map(([href]) => href).join() !== offered.join()) say(`the page offers ${links.map(([href]) => href).join('; ')}`);
      const said = await page.evaluate(() => document.querySelector('#take .soft').textContent);
      if (!said.startsWith(`${events === 6 ? 'Six' : events} WAV files in each ZIP.`)) say(`the page says "${said}", and a ZIP holds ${events} sounds`);
      for (const [href, text] of links) {
        const bytes = read(href.slice(1)), inside = unzip(bytes), [, s, q] = href.match(/\/([a-z-]+)-(full|os)\.zip$/) ?? [];
        const want = s ? Object.fromEntries(Object.keys(listed.events).map(e => [`${e}.wav`, read(place(s, e, q === 'os' ? 'os' : 'master'))]))
          : Object.fromEntries([...listed.sets.flatMap(a => Object.values(a.sounds).flatMap(f => Object.values(f).map(({path}) => [path, read(path)]))), ['manifest.json', read('manifest.json')]]);
        want['LICENSE.txt'] = read('LICENSE.txt');
        if (Object.keys(inside).sort().join() !== Object.keys(want).sort().join() || Object.keys(want).some(n => !want[n].equals(inside[n]))) say(`${href} does not hold its sounds`);
        const size = Number(text.match(/([\d.]+) MB/)?.[1]);
        if (!(Math.abs(size - bytes.length / 1e6) <= (s ? .051 : .51))) say(`${href} has ${bytes.length} bytes, and the page says ${size} MB`);
      }
    })]),
  ];
  await Promise.all([1, 2].map(async () => { while (parts.length) await parts.shift()(); }));
}
