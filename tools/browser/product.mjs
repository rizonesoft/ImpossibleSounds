/* What only this website does: every sound loads in both qualities, and every control of design/SPEC.md does its work. */
import {readFileSync} from 'node:fs';
import {createServer} from 'node:http';
import {join} from 'node:path';
import {inflateRawSync} from 'node:zlib';

const ROW = ['startup', 'notify', 'click', 'recycle', 'error', 'shutdown'];
const NAME = {startup: 'startup', notify: 'notification', click: 'click', recycle: 'recycle bin', error: 'error', shutdown: 'shutdown'};

// In the page before its own scripts: what is started is written down, and "short" lets each sound end after 60 ms.
const listen = short => {
  window.heard = {starts: 0, gains: [], said: [], out: [], played: []};
  const {start} = AudioBufferSourceNode.prototype, {createGain, decodeAudioData} = BaseAudioContext.prototype, {arrayBuffer} = Response.prototype, from = new WeakMap;
  // Each sound keeps the address it came from, so that what is played is known and not only what the page says.
  Response.prototype.arrayBuffer = async function () { const bytes = await arrayBuffer.call(this); from.set(bytes, new URL(this.url).pathname); return bytes; };
  BaseAudioContext.prototype.decodeAudioData = async function (bytes) { const path = from.get(bytes), sound = await decodeAudioData.call(this, bytes); from.set(sound, path); return sound; };
  AudioBufferSourceNode.prototype.start = function (at) { heard.starts++; heard.played.push(from.get(this.buffer)); start.call(this, at); if (short) this.stop(at + .06); };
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
  const say = text => tell(`${engine}: ${text}`), read = path => readFileSync(join(folder, path));
  const listed = JSON.parse(read('manifest.json')), TITLE = Object.fromEntries(listed.sets.map(s => [s.id, s.title])), many = listed.sets.length, events = Object.keys(listed.events).length;
  const [release, map] = ['release', 'events'].map(name => JSON.parse(readFileSync(new URL(`../../${name}.json`, import.meta.url))));     // {} before the first one
  const place = (s, e, q = 'master') => listed.sets.find(a => a.id === s).sounds[e][q].path;
  // Each part has a page of its own, two at a time, and one that hangs names itself.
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
      const wanted = {pictures: many * ROW.length, rows: many * (ROW.length - 1), badge: `${TITLE[listed.default]}Default`, sets: TITLE, heard: listed.sets.flatMap(s => ROW.map(e => `${s.id} ${e}`)).sort().join()};
      const flat = value => JSON.stringify(typeof value === 'object' ? Object.entries(value).sort() : value);
      for (const [what, value] of Object.entries(wanted)) if (flat(value) !== flat(seen[what])) say(`${what} of the page: ${JSON.stringify(seen[what])}`);
      // Painted: one canvas for each picture, as large as its button, with dark and light in it.
      const empty = await page.evaluate(() => [...document.querySelectorAll('.pic')].filter(b => {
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
      const wrong = await page.evaluate(async () => {
        const ear = new OfflineAudioContext(1, 8, 48000), out = [], told = await (await fetch('/manifest.json')).json();
        for (const s of told.sets) await Promise.all(Object.entries(s.sounds).flatMap(([e, files]) => Object.values(files).map(async f => {
          const got = await fetch('/' + f.path), bytes = await got.arrayBuffer(), size = bytes.byteLength, sound = got.ok && await ear.decodeAudioData(bytes);
          if (!sound || size !== f.bytes || Math.abs(sound.duration - PICTURES[s.id][e].d) > .02 || !sound.getChannelData(0).some(v => Math.abs(v) > .001)) out.push(f.path);
        })));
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
      await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
      const six = await told(), all = ROW.map((e, i) => `${i + 1} of 6: Silk, ${NAME[e]}`);
      if (six.join() !== all.join()) say(`"Play all six" says ${six.join('; ')}`);
      const heard = async (what, wanted) => { const got = await page.evaluate(() => heard.played.splice(0)); if (got.join() !== wanted.map(p => '/' + p).join()) say(`${what} plays ${got.join('; ')}`); };
      await heard('"Play all six"', ROW.map(e => place('silk', e)));
      const order = await page.evaluate(() => [...document.querySelectorAll('.set')].map(s => s.dataset.s));
      for (const e of ['error', 'startup']) {
        await page.evaluate(() => { document.getElementById('now').textContent = ''; });
        await page.click(`[data-row=${e}]`);
        await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
        const three = await told();
        if (three.join() !== order.map((s, i) => `${i + 1} of ${many}: ${TITLE[s]}, ${NAME[e]}`).join()) say(`"Compare all three" says ${three.join('; ')}`);
        await heard('"Compare all three"', order.map(s => place(s, e)));
      }
      await page.evaluate(() => { document.getElementById('now').textContent = ''; });
      await page.click('#again');
      await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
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
      await page.click('label:has(#q-os)');
      await page.waitForFunction(() => document.getElementById('now').textContent === 'Finished.');
      const got = await page.evaluate(() => heard.played.join('; '));
      if (got !== ROW.map((e, i) => '/' + place('silk', e, i ? 'os' : 'master')).join('; ')) say(`another quality does not count for the sounds that follow: ${got}`);
      if (!dropped) say('the next sound is still loaded in the quality that was left');
    }),
    part('another quality before it arrived', {}, true, async (page, asked) => {
      await page.route('**/' + place('silk', 'startup'), () => {});
      await page.click(pic('silk', 'startup'));
      await page.waitForTimeout(300);
      await page.click('label:has(#q-os)');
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
      await page.click('label:has(#q-os)');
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
      const want = [heard.map(e => `${e.event}|${e.means}|${e.sound}${e.sound in listed.events ? '' : ', not made yet'}`), silent.map(e => `${e.event}: ${e.means}. ${e.silent}`)];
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
