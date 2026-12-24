/* The page the operator approved opens the same as ever: node tools/browser/approved.mjs build/site

   Its commit is built again beside this one, and the first page of both is compared pixel by pixel, from the top down to
   the end of "Startup, side by side", at 390 and 1280 pixels, light and dark. Exit 1 names each picture that differs.
   When the operator approves another look, APPROVED becomes its commit. */
import {execFileSync} from 'node:child_process';
import {mkdtempSync, rmSync} from 'node:fs';
import {createRequire} from 'node:module';
import {tmpdir} from 'node:os';
import {join, resolve} from 'node:path';
import {serve} from '../common/browser/serve.mjs';

const APPROVED = 'bc993f6', ROOT = resolve(import.meta.dirname, '../..'), site = process.argv[2];
if (!site) { console.error('which site? node tools/browser/approved.mjs build/site'); process.exit(2); }
const {chromium} = createRequire(join(ROOT, 'tools/common/browser/check.mjs'))('playwright-core');
const folder = mkdtempSync(join(tmpdir(), 'approved-')), tree = join(folder, 'tree'), git = (...how) => execFileSync('git', ['-C', ROOT, ...how], {stdio: ['ignore', 'pipe', 'inherit']});
let browser, faults = 0;
try {
  git('worktree', 'add', '--detach', '--quiet', tree, APPROVED);
  execFileSync(process.platform === 'win32' ? 'python' : 'python3', [join(tree, 'tools/website.py'), '--out', join(folder, 'site')], {stdio: ['ignore', 'ignore', 'inherit']});
  browser = await chromium.launch();
  const both = [await serve(join(folder, 'site')), await serve(resolve(site))], judge = await browser.newPage();
  for (const width of [390, 1280]) for (const colorScheme of ['light', 'dark']) {
    const taken = [];
    for (const {address} of both) {
      const page = await browser.newPage({viewport: {width, height: 900}, colorScheme, reducedMotion: 'reduce'});
      await page.goto(address + '/');
      await page.evaluate(() => document.fonts.ready);
      // the pictures of the six are painted, whether they came with the page or after it
      await page.waitForFunction(() => { const all = [...document.querySelectorAll('#sets canvas, #events .cell canvas')].filter(c => c.clientWidth && !c.closest('details')); return all.length && all.every(c => c.width !== 300 && c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some(Boolean)); });
      const height = await page.evaluate(() => { const last = [...document.querySelectorAll('.ev')].find(e => e.textContent.includes('side by side')); return Math.floor(last.getBoundingClientRect().bottom + scrollY); });
      taken.push((await page.screenshot({fullPage: true, clip: {x: 0, y: 0, width, height}})).toString('base64'));
      await page.close();
    }
    const said = await judge.evaluate(async shots => {
      const [a, b] = await Promise.all(shots.map(async shot => { const i = new Image; i.src = 'data:image/png;base64,' + shot; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const x = c.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, i.width, i.height); }));
      if (a.height !== b.height) return `is ${b.height} pixels high and not ${a.height}`;
      let n = 0, first = -1;
      for (let i = 0; i < a.data.length; i += 4) if (a.data[i] !== b.data[i] || a.data[i + 1] !== b.data[i + 1] || a.data[i + 2] !== b.data[i + 2]) { n++; if (first < 0) first = i / 4; }
      return n ? `has ${n} other pixels, the first at ${first % a.width}, ${Math.floor(first / a.width)}` : '';
    }, taken);
    console.log(`${width} ${colorScheme}: ${said ? 'the approved page ' + said : 'the approved page'}`);
    if (said) faults++;
  }
} finally {
  await browser?.close();
  try { git('worktree', 'remove', '--force', tree); } catch { git('worktree', 'prune'); }
  rmSync(folder, {recursive: true, force: true});
}
process.exit(faults ? 1 : 0);
