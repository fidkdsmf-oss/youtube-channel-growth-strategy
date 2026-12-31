// Renders each build stage of the focus timer, then really clicks it and lets it run.
const { chromium } = require('playwright');
const { pages, width, height } = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = process.argv[2];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 4 });
  for (let i = 0; i < pages.length; i++) {
    await page.setContent(pages[i]);
    await page.screenshot({ path: `${out}/stage${i + 1}.png` });
  }
  await page.goto('about:blank'); // fresh window for the live run
  await page.clock.install();
  await page.setContent(pages[pages.length - 1]);
  await page.click('#go');
  for (let n = 1; n <= 7; n++) {
    await page.clock.runFor(1000);
    await page.screenshot({ path: `${out}/run${n}.png` });
  }
  const shown = await page.innerText('#time');
  if (shown !== '24:53') throw new Error(`timer shows ${shown}`);
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
