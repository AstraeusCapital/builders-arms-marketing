// Browser checks for both builds. Run from the website folder after `python build.py`:
//   node tools/check.js            (needs Node with playwright available)
// Serves dist/ itself. Exits 1 if anything fails. Screenshots go to shots/.
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const root = process.env.DIST || path.join(__dirname, '..', 'dist'), shots = path.join(__dirname, '..', 'shots');
const types = {html: 'text/html', webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png', mp4: 'video/mp4', woff2: 'font/woff2', ico: 'image/x-icon'};
let fails = 0;
const ok = (name, pass, got) => { if (!pass) fails++; console.log((pass ? 'ok    ' : 'FAIL  ') + name + (pass ? '' : '  got: ' + JSON.stringify(got))); };
const srv = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith(path.sep)) f += 'index.html';
  fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, {'content-type': types[f.split('.').pop()] || 'text/plain'}); r.end(b); }); });
(async () => {
  fs.mkdirSync(shots, {recursive: true});
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${srv.address().port}/`, b = await chromium.launch({args: ['--no-proxy-server']});
  const open = async (theme, o = {}) => { const c = await b.newContext({viewport: {width: 390, height: 844}, reducedMotion: 'reduce', ...o}); const p = await c.newPage(); p.setDefaultTimeout(6000); p.errs = [];
    p.on('pageerror', e => p.errs.push(e.message)); p.on('response', r => { if (r.url().startsWith(base) && r.status() >= 400) p.errs.push(r.status() + ' ' + r.url()); });
    if (o.at) await p.clock.setFixedTime(new Date(o.at)); await p.goto(base + theme + '/', {waitUntil: 'load'}); return p; };
  const text = (p, s) => p.$eval(s, e => e.textContent.replace(/\s+/g, ' ').trim());
  const layout = async (theme, w, h) => { const p = await open(theme, {viewport: {width: w, height: h}});
    const H = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < H; y += 700) { await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(60); }
    ok(`${theme} ${w}: no sideways scroll`, await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    ok(`${theme} ${w}: no broken images`, !(await p.evaluate(() => [...document.images].filter(i => i.id !== 'lbImg' && i.offsetParent && i.complete && !i.naturalWidth).length)));
    ok(`${theme} ${w}: no errors`, !p.errs.length, p.errs);
    await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(300); await p.screenshot({path: `${shots}/${theme}-${w}.png`, fullPage: true}); await p.context().close(); };
  // [UTC time, hero tile, label, Friday row in the weekly table]
  const days = [['2026-12-23T18:30Z', '4pm – 10pm', 'Open now'], ['2026-12-24T12:00Z', 'from 3pm', 'Open today'], ['2026-12-24T18:00Z', 'from 3pm', 'Open today'],
    ['2026-12-25T12:00Z', '11:30am – 4pm (drinks only, kitchen closed)', 'Open now', '11:30am – 4pm (drinks only, kitchen closed)'], ['2026-12-25T18:00Z', 'from 12pm', 'Closed now, open tomorrow'],
    ['2026-12-26T14:00Z', 'from 12pm', 'Open today', 'From 2pm'], ['2026-12-27T15:00Z', '2pm – 10pm', 'Open now', 'From 2pm'], ['2026-12-28T16:00Z', 'from 2pm', 'Open today'],
    ['2026-12-31T20:00Z', 'from 3pm', 'Open today', 'From 2pm'], ['2027-01-01T14:30Z', 'from 2pm', 'Open today', 'From 2pm'], ['2027-01-02T15:00Z', '2pm – 10:30pm', 'Open now', '3pm – 10:30pm']];
  const day = async (theme, [at, tile, label, fri]) => { const p = await open(theme, {at});
    const got = [await text(p, '[data-today]'), await text(p, '[data-oplabel]'), await text(p, '.hours [data-dow="5"] span:last-child')];
    ok(`${theme} ${at}: hours`, got[0] === tile && got[1] === label && (!fri || got[2] === fri), got);
    if (theme === 'christmas') { const h = await text(p, '.hero .script'), want = at >= '2026-12-27' ? 'Happy New Year' : 'Merry Christmas'; ok(`christmas ${at}: headline`, h === want, h); }
    await p.context().close(); };
  const interact = async theme => { const p = await open(theme, {hasTouch: true});
    const find = async q => { await p.fill('#find', q); return p.$$eval('#menu .hit', e => e.filter(x => x.offsetParent).map(x => (x.querySelector('.item-name') || x.querySelector('h4')).firstChild.textContent)); };
    let r = await find('panneer'); ok(`${theme}: search copes with spelling`, r.includes('Shahi Paneer') && r.length > 6, r);
    r = await find('lamb'); ok(`${theme}: search finds curries by meat`, r.includes('Madras') && r.includes('Lamb Sharabi'), r);
    r = await find('biriyani'); ok(`${theme}: biryani`, r.length === 6, r);
    r = await find('zzzz'); ok(`${theme}: no match message`, !r.length && (await text(p, '#findN')).startsWith('Nothing'), r);
    await p.click('#findX'); ok(`${theme}: clear restores tabs`, await p.isVisible('.tabs') && await p.isVisible('#m-starters'));
    for (const t of ['grills', 'mains', 'naan', 'kids']) { await p.click('#t-' + t); ok(`${theme}: tab ${t}`, await p.isVisible('#m-' + t)); }
    await p.click('.dish[data-open="recs"]'); ok(`${theme}: new dish opens its section`, await p.isVisible('#m-recs'));
    for (const c of ['food', 'sport', 'events', 'vibe', 'garden', 'all']) { await p.click(`.filter[data-cat=${c}]`); ok(`${theme}: gallery ${c}`, await p.$$eval('.tile', t => t.some(x => !x.hidden))); }
    await p.click('.filter[data-cat=food]'); await p.click('.tile[data-lb]:not([hidden])'); ok(`${theme}: photo viewer opens`, await p.isVisible('#lb'));
    const s = await p.getAttribute('#lbImg', 'src'); await p.keyboard.press('ArrowRight'); ok(`${theme}: next photo`, s !== await p.getAttribute('#lbImg', 'src'));
    await p.keyboard.press('Escape'); ok(`${theme}: viewer closes`, !(await p.isVisible('#lb')));
    await p.evaluate(() => scrollTo({top: 0, behavior: 'instant'})); await p.waitForTimeout(200); await p.click('.burger'); await p.waitForTimeout(100); ok(`${theme}: phone menu opens`, await p.isVisible('.drawer .dl')); await p.screenshot({path: `${shots}/${theme}-drawer.png`});
    ok(`${theme}: no errors while clicking about`, !p.errs.length, p.errs); await p.context().close(); };
  const intro = async () => { const p = await open('christmas', {reducedMotion: 'no-preference'}); ok('intro shows on first visit', !!(await p.$('#intro')));
    await p.waitForTimeout(3800); ok('intro leaves by itself', !(await p.$('#intro'))); await p.screenshot({path: `${shots}/christmas-phone-hero.png`});
    await p.reload(); ok('no intro on reload', !(await p.$('#intro'))); await p.evaluate(() => document.getElementById('snowToggle').click()); ok('snow switches off', (await text(p, '#snowToggle')).endsWith('off'));
    await p.evaluate(() => document.querySelector('.c-b').scrollIntoView({block: 'center'})); await p.waitForTimeout(700); ok('videos start on scroll', await p.$eval('.c-b video', v => !!v.src));
    await p.context().close(); const q = await open('christmas'); ok('reduced motion: no intro, no snow', !(await q.$('#snow')) && !(await q.evaluate(() => document.documentElement.classList.contains('show-intro')))); await q.context().close(); };
  const jobs = [intro]; for (const t of ['christmas', 'everyday']) { for (const [w, h] of [[1440, 900], [820, 1100], [390, 844], [360, 780]]) jobs.push(() => layout(t, w, h)); for (const d of days) jobs.push(() => day(t, d)); jobs.push(() => interact(t)); }
  await Promise.all([0, 1, 2, 3].map(async () => { while (jobs.length) { const j = jobs.shift(); try { await j(); } catch (e) { ok('check crashed', false, e.message.slice(0, 400)); } } }));
  await b.close(); srv.close(); console.log(fails ? `\n${fails} FAILED` : '\nall good'); process.exit(fails ? 1 : 0);
})();
