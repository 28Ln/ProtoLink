const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

(async () => {
  const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v2';
  const outDir = path.join(root, 'screenshots/design-doc');
  fs.mkdirSync(outDir, { recursive: true });
  const pageUrl = pathToFileURL(path.join(root, 'A-设计系统-v2.html')).href;

  const list = await (await fetch('http://127.0.0.1:9223/json')).json();
  const target = list.find(t => t.type === 'page' && t.url.includes('protolink'))
    || list.find(t => t.type === 'page' && !t.url.startsWith('chrome://') && !t.url.startsWith('devtools://'));
  if (!target) throw new Error('CDP page target not found');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  let id = 0; const pending = new Map();
  ws.addEventListener('message', ev => { const m = JSON.parse(ev.data); if(m.id && pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id); } });
  function send(method, params={}) { return new Promise(res => { const mid=++id; pending.set(mid,res); ws.send(JSON.stringify({id:mid,method,params})); }); }
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  ws.addEventListener('open', async () => {
    await send('Page.enable');
    await send('Emulation.setDeviceMetricsOverride', { width:1440, height:900, deviceScaleFactor:1, mobile:false });
    await send('Page.navigate', { url: pageUrl });
    await sleep(900);
    const shots = [
      ['design-01-top', 0],
      ['design-02-status', '#status'],
      ['design-03-compare', '.compare'],
      ['design-04-system', '#system'],
      ['design-05-pages', '#pages'],
      ['design-06-pages-mid', '#pages', 2400],
      ['design-07-states', '#states'],
      ['design-08-data', '#data'],
      ['design-09-motion', '#motion'],
      ['design-10-assets', '#assets'],
      ['design-11-workflow', '#workflow'],
      ['design-12-decisions', '#decisions']
    ];
    for (const [name, sel, extra=0] of shots) {
      if (typeof sel === 'number') {
        await send('Runtime.evaluate', { expression: `window.scrollTo(0, ${sel});`, returnByValue:true });
      } else {
        await send('Runtime.evaluate', { expression: `(()=>{const e=document.querySelector('${sel}'); if(!e) return; window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 62 + ${extra});})()`, returnByValue:true });
      }
      await sleep(350);
      const shot = await send('Page.captureScreenshot', { format:'png', fromSurface:true, captureBeyondViewport:false });
      const file = path.join(outDir, `${name}.png`);
      fs.writeFileSync(file, Buffer.from(shot.result.data, 'base64'));
      console.log('captured', path.basename(file));
    }
    ws.close();
  });
})();
