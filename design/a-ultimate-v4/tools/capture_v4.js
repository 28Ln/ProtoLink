const fs = require('fs');
const path = require('path');

const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v4';
const base = 'file:///' + encodeURI('C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v4/A-全页面-v4.html');
const outPages = path.join(root, 'screenshots', 'pages');
const outOverlays = path.join(root, 'screenshots', 'overlays');
[outPages, outOverlays].forEach(d => fs.mkdirSync(d, { recursive: true }));

const shots = [
  ['01-dashboard-dark', 'page=dashboard&theme=dark', 'pages', '工作台总览', '工作台总览'],
  ['02-dashboard-light', 'page=dashboard&theme=light', 'pages', '工作台总览', '工作台总览'],
  ['03-insights-dark', 'page=data_insights&theme=dark', 'pages', '数据洞察', '多序列趋势'],
  ['04-insights-light', 'page=data_insights&theme=light', 'pages', '数据洞察', '多序列趋势'],
  ['05-schedules-dark', 'page=scheduled_presets&theme=dark', 'pages', '计划预设', '24 小时时间线'],
  ['06-schedules-light', 'page=scheduled_presets&theme=light', 'pages', '计划预设', '24 小时时间线'],
  ['07-automation-dark', 'page=automation_rules&theme=dark', 'pages', '自动化规则', '规则列表'],
  ['08-settings-dark', 'page=data_insights&theme=dark&overlay=settings', 'overlays', '数据洞察', '工作区设置'],
  ['09-settings-light', 'page=scheduled_presets&theme=light&overlay=settings', 'overlays', '计划预设', '工作区设置'],
  ['10-preset-dark', 'page=scheduled_presets&theme=dark&overlay=preset', 'overlays', '计划预设', '新建计划预设'],
];

(async () => {
  const list = await (await fetch('http://127.0.0.1:9223/json')).json();
  const target = list.find(t => t.type === 'page' && t.url.includes('protolink'))
    || list.find(t => t.type === 'page' && !t.url.startsWith('chrome://') && !t.url.startsWith('devtools://'));
  if (!target) throw new Error('CDP page target not found');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  let id = 0; const pending = new Map();
  const errors = [];
  ws.addEventListener('message', ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    if (m.method === 'Runtime.exceptionThrown') errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 320));
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text);
  });
  function send(method, params = {}) { return new Promise(res => { const mid = ++id; pending.set(mid, res); ws.send(JSON.stringify({ id: mid, method, params })); }); }
  function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

  ws.addEventListener('open', async () => {
    await send('Page.enable');
    await send('Runtime.enable');
    await send('Log.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });

    for (const [name, suffix, group, expected, probeText] of shots) {
      await send('Page.navigate', { url: base + '?' + suffix + '&_=' + Date.now() });
      let ready = false;
      for (let i = 0; i < 28; i++) {
        await sleep(120);
        const probe = await send('Runtime.evaluate', {
          expression: `JSON.stringify({title:document.querySelector('#pageTitle')?.textContent||'', body:(document.body.innerText||'').slice(0,2000)})`,
          returnByValue: true,
        });
        const raw = probe.result?.result?.value || '';
        if (raw.includes(expected) && raw.includes(probeText)) { ready = true; break; }
      }
      if (!ready) errors.push('not ready: ' + name);
      await sleep(260);
      const shot = await send('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
      const filePath = path.join(group === 'pages' ? outPages : outOverlays, name + '.png');
      fs.writeFileSync(filePath, Buffer.from(shot.result.data, 'base64'));
      console.log('captured', path.basename(filePath));
    }

    if (errors.length) {
      console.log('ERRORS:\n' + errors.join('\n'));
      process.exitCode = 1;
    } else {
      console.log('NO CONSOLE ERRORS');
    }
    ws.close();
  });
})();
