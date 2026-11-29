const { chromium } = require('C:/Users/Administrator/Desktop/Feiqiu/node_modules/playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v7';
  const shots = path.join(root, 'shots');
  fs.mkdirSync(shots, { recursive: true });
  const file = path.join(root, 'ProtoLink-v7-终极原型.html');
  const base = 'file:///' + file.replace(/\\/g, '/');
  const pages = [
    ['01','dashboard','工作台总览'],
    ['02','serial_studio','串口工作台'],
    ['03','modbus_rtu_lab','Modbus RTU'],
    ['04','modbus_tcp_lab','Modbus TCP'],
    ['05','mqtt_client','MQTT 客户端'],
    ['06','mqtt_server','MQTT 服务端'],
    ['07','tcp_client','TCP 客户端'],
    ['08','tcp_server','TCP 服务端'],
    ['09','udp_lab','UDP 工作台'],
    ['10','packet_inspector','报文分析台'],
    ['11','register_monitor','寄存器监视'],
    ['12','automation_rules','自动化规则'],
    ['13','script_console','脚本控制台'],
    ['14','data_tools','数据工具'],
    ['15','network_tools','网络诊断']
  ];
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1.5 });
  const errors = [];
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  page.on('pageerror', err => errors.push(err.message));
  const manifest = [];
  for (const theme of ['dark','light']) {
    for (const [no,key,label] of pages) {
      const url = `${base}?shot=${theme}-${key}#page=${key}&state=normal&theme=${theme}`;
      await page.goto(url, { waitUntil: 'load' });
      await page.reload({ waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(420);
      const filename = `${no}-${key}-${theme}.png`;
      await page.screenshot({ path: path.join(shots, filename), fullPage: false });
      manifest.push({ file: filename, page: key, label, theme });
    }
  }
  // overlays
  for (const theme of ['dark','light']) {
    await page.goto(`${base}?shot=modal-${theme}#page=serial_studio&state=normal&theme=${theme}`, { waitUntil: 'load' });
    await page.waitForTimeout(300);
    await page.locator('#settingsBtn').click();
    await page.waitForTimeout(260);
    await page.screenshot({ path: path.join(shots, `20-settings-${theme}.png`), fullPage: false });
    await page.keyboard.press('Escape');
    await page.waitForTimeout(120);
    await page.locator('#linkBtn').click();
    await page.waitForTimeout(260);
    await page.screenshot({ path: path.join(shots, `21-session-${theme}.png`), fullPage: false });
    await page.keyboard.press('Escape');
  }
  // wide dashboard 1280
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto(`${base}?shot=1280#page=dashboard&state=normal&theme=dark`, { waitUntil: 'load' });
  await page.waitForTimeout(320);
  await page.screenshot({ path: path.join(shots, '30-dashboard-1280.png'), fullPage: false });
  fs.writeFileSync(path.join(shots, 'manifest.json'), JSON.stringify({ generatedAt: new Date().toISOString(), viewport: '1440x900@1.5x', screenshots: manifest }, null, 2));
  console.log(JSON.stringify({ errors, count: manifest.length + 5, sample: manifest.slice(0,2) }, null, 2));
  await browser.close();
})();
