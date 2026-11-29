const { chromium } = require('C:/Users/Administrator/Desktop/Feiqiu/node_modules/playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v7';
  const shots = path.join(root, 'shots');
  fs.mkdirSync(shots, { recursive: true });
  const file = path.join(root, 'ProtoLink-v7-缁堟瀬鍘熷瀷.html');
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1.5 });
  const errors = [];
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  page.on('pageerror', err => errors.push(err.message));
  const url = 'file:///' + file.replace(/\\/g, '/') + '#page=serial_studio&state=normal&theme=dark';
  await page.goto(url, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(shots, 'v7-serial-dark.png'), fullPage: false });
  console.log(JSON.stringify({ errors, title: await page.title(), text: (await page.locator('#pageMount').innerText()).slice(0, 200) }, null, 2));
  await browser.close();
})();

