/* What only this website does: every sound loads in both qualities, plays, and stops. */
export default async function ({browser, engine, address, say}) {
  const page = await browser.newPage({viewport: {width: 1280, height: 900}});
  page.on('pageerror', e => say(`${engine}: ${e.message}`));
  await page.goto(address, {waitUntil: 'networkidle'});
  const seen = await page.evaluate(() => ({pictures: document.querySelectorAll('.pic').length, rows: document.querySelectorAll('.row').length, badge: document.querySelector('.set h2 i')?.parentElement.textContent}));
  if (seen.pictures !== 18 || seen.rows !== 15 || seen.badge !== 'Four notesDefault') say(`${engine}: the page shows ${JSON.stringify(seen)}`);
  const painted = await page.evaluate(() => [...document.querySelectorAll('.pic canvas')].every(c => c.width > 100 && c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some(v => v)));
  if (!painted) say(`${engine}: a picture is empty`);
  const wrong = await page.evaluate(async () => {
    const heard = new OfflineAudioContext(1, 8, 48000), out = [];
    for (const s of ['endless-rise', 'silk', 'four-notes']) for (const q of ['full', 'os']) for (const e of ['startup', 'shutdown', 'notify', 'error', 'recycle', 'click']) {
      const got = await fetch(`/audio/${s}/${q}/${e}.wav`), sound = await heard.decodeAudioData(await got.arrayBuffer());
      if (Math.abs(sound.duration - PICTURES[s][e].d) > .02 || !sound.getChannelData(0).some(v => Math.abs(v) > .001)) out.push(`${s} ${q} ${e}`);
    }
    return out;
  });
  if (wrong.length) say(`${engine}: does not sound: ${wrong.join(', ')}`);
  if (engine === 'chromium') {
    const pressed = () => page.locator('.row[data-s=four-notes][data-e=notify]').getAttribute('aria-pressed');
    await page.click('.row[data-s=four-notes][data-e=notify]');
    await page.waitForFunction(() => document.querySelector('.row[data-s=four-notes][data-e=notify]').ariaPressed === 'true', null, {timeout: 5000}).catch(() => say('a press plays nothing'));
    await page.waitForFunction(() => document.getElementById('stop').disabled, null, {timeout: 8000}).catch(() => say('a sound never ends'));
    if (await pressed() !== 'false') say('a finished sound still shows as playing');
    await page.click('[data-all=silk]');
    await page.waitForTimeout(300);
    await page.keyboard.press('Escape');
    if (!await page.evaluate(() => document.getElementById('stop').disabled)) say('Escape does not stop the sounds');
    await page.click('label:has(#q-os)');
    const [asked] = await Promise.all([page.waitForRequest(r => r.url().includes('/os/error.wav')), page.click('.row[data-s=silk][data-e=error]')]);
    if (!asked) say('OS format is not played');
  }
  await page.close();
}
