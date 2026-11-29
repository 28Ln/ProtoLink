const fs = require('fs');
const path = require('path');

const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v3';
const base = 'file:///' + encodeURI('C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v3/A-能力优先-重构.html');
const outPages = path.join(root, 'screenshots', 'pages');
const outOverlays = path.join(root, 'screenshots', 'overlays');
const outResponsive = path.join(root, 'screenshots', 'responsive');
[outPages, outOverlays, outResponsive].forEach(d => fs.mkdirSync(d, { recursive: true }));

const shots = [
  ['01-overview-dark', '?theme=dark#/overview', 'pages', '运行总览'],
  ['02-overview-light', '?theme=light#/overview', 'pages', '运行总览'],
  ['03-insights-dark', '?theme=dark#/insights', 'pages', '数据洞察'],
  ['04-insights-light', '?theme=light#/insights', 'pages', '数据洞察'],
  ['05-schedules-dark', '?theme=dark#/schedules', 'pages', '计划与预设'],
  ['06-schedules-light', '?theme=light#/schedules', 'pages', '计划与预设'],
  ['07-debug-dark', '?theme=dark#/debug', 'pages', '调试工作台'],
  ['08-debug-light', '?theme=light#/debug', 'pages', '调试工作台'],
  ['09-debug-dock-dark', '?theme=dark&dock=1#/debug', 'pages', '调试工作台'],
  ['10-settings-dark', '?theme=dark&modal=settings#/insights', 'overlays', '数据洞察'],
  ['11-settings-light', '?theme=light&modal=settings#/overview', 'overlays', '运行总览'],
  ['12-preset-dark', '?theme=dark&modal=preset#/schedules', 'overlays', '计划与预设'],
  ['13-command-dark', '?theme=dark&modal=command#/overview', 'overlays', '运行总览'],
  ['14-help-dark', '?theme=dark&modal=help#/overview', 'overlays', '运行总览'],
  ['15-tools-dark', '?theme=dark&modal=tools#/debug', 'overlays', '调试工作台'],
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
    if (m.method === 'Runtime.exceptionThrown') errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 280));
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text);
  });
  function send(method, params = {}) { return new Promise(res => { const mid = ++id; pending.set(mid, res); ws.send(JSON.stringify({ id: mid, method, params })); }); }
  function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

  ws.addEventListener('open', async () => {
    await send('Page.enable');
    await send('Runtime.enable');
    await send('Log.enable');
    await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });

    for (const [name, suffix, group, expected] of shots) {
      await send('Page.navigate', { url: base + suffix.replace('#', '&_=' + Date.now() + '#') });
      let ready = false;
      for (let i = 0; i < 22; i++) {
        await sleep(120);
        const probe = await send('Runtime.evaluate', {
          expression: `JSON.stringify({title:document.title,chars:(document.querySelector('#view-root')?.innerText||'').length})`,
          returnByValue: true,
        });
        const raw = probe.result?.result?.value || '';
        if (raw.includes(expected) && raw.includes('chars')) { ready = true; break; }
      }
      if (!ready) errors.push('not ready: ' + name);
      await sleep(220);
      const probe = await send('Runtime.evaluate', {
        expression: `document.title + ' / ' + ((document.querySelector('#view-root')?.innerText||'').length)`,
        returnByValue: true,
      });
      const p = probe.result?.result?.value || '';
      const shot = await send('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
      const dir = group === 'pages' ? outPages : group === 'responsive' ? outResponsive : outOverlays;
      const filePath = path.join(dir, name + '.png');
      fs.writeFileSync(filePath, Buffer.from(shot.result.data, 'base64'));
      console.log('captured', path.basename(filePath), p);
    }

    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url: base + '?theme=dark&_=' + Date.now() + '#/insights' });
    await sleep(900);
    const shot = await send('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false });
    fs.writeFileSync(path.join(outResponsive, '15-insights-1280.png'), Buffer.from(shot.result.data, 'base64'));
    console.log('captured 15-insights-1280.png');

    await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
    if (errors.length) {
      console.log('ERRORS:\n' + errors.join('\n'));
      process.exitCode = 1;
    } else {
      console.log('NO CONSOLE ERRORS');
    }
    ws.close();
  });
})();
