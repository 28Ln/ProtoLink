const fs = require('fs');
const path = require('path');

(async () => {
const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v2/screenshots';
const base = 'file:///C:/Users/Administrator/AppData/Local/Temp/protolink-v2-preview.html';
fs.mkdirSync(path.join(root,'states'), {recursive:true});
fs.mkdirSync(path.join(root,'overlays'), {recursive:true});
fs.mkdirSync(path.join(root,'responsive'), {recursive:true});
const list = await (await fetch('http://127.0.0.1:9223/json')).json();
const target = list.find(t => t.type === 'page' && t.url.includes('protolink'))
  || list.find(t => t.type === 'page' && !t.url.startsWith('chrome://') && !t.url.startsWith('devtools://'));
if (!target) throw new Error('CDP target not found');
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0; const pending = new Map();
ws.addEventListener('message', ev => { const m=JSON.parse(ev.data); if(m.id && pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id); } });
function send(method, params={}) { return new Promise(res => { const mid=++id; pending.set(mid,res); ws.send(JSON.stringify({id:mid,method,params})); }); }
const sleep = ms => new Promise(r=>setTimeout(r,ms));
async function shot(file) {
  await sleep(1000);
  const s = await send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});
  fs.writeFileSync(file, Buffer.from(s.result.data,'base64'));
  console.log('captured', path.relative(root,file));
}
async function nav(query, w=1440, h=900, scale=1){
  await send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:scale,mobile:false});
  await send('Page.navigate',{url:base+'?'+query});
  await sleep(700);
}

ws.addEventListener('open', async () => {
  await send('Page.enable');
  for (const theme of ['dark','light']) {
    for (const state of ['empty','waiting','processing','error']) {
      await nav(`page=modbus_tcp_lab&theme=${theme}&state=${state}&dock=collapsed`);
      await shot(path.join(root,'states',`modbus_tcp-${state}-${theme}.png`));
    }
  }
  // one fault on serial for cross-page proof
  await nav('page=serial_studio&theme=light&state=error&dock=collapsed');
  await shot(path.join(root,'states','serial_studio-error-light.png'));

  // overlays / expanded dock / paused data (dark + light)
  for (const theme of ['dark','light']) {
    await nav(`page=modbus_tcp_lab&theme=${theme}&dock=collapsed&overlay=cmdk`);
    await shot(path.join(root,'overlays',`command-palette-${theme}.png`));
    await nav(`page=modbus_tcp_lab&theme=${theme}&dock=collapsed&overlay=help`);
    await shot(path.join(root,'overlays',`help-drawer-${theme}.png`));
    await nav(`page=modbus_tcp_lab&theme=${theme}&dock=collapsed&overlay=temp`);
    await shot(path.join(root,'overlays',`temp-handoff-${theme}.png`));
  }
  await nav('page=packet_inspector&theme=dark&dock=expanded&pause=1');
  await sleep(2200);
  await shot(path.join(root,'overlays','packet-inspector-paused-dark.png'));
  await nav('page=packet_inspector&theme=light&dock=expanded');
  await shot(path.join(root,'overlays','packet-inspector-dock-light.png'));

  // responsive sizes
  await nav('page=dashboard&theme=dark&dock=collapsed', 1280, 800);
  await shot(path.join(root,'responsive','dashboard-1280x800.png'));
  await nav('page=dashboard&theme=dark&dock=collapsed', 1180, 760);
  await shot(path.join(root,'responsive','dashboard-1180x760.png'));
  await nav('page=dashboard&theme=dark&dock=collapsed', 1680, 1050);
  await shot(path.join(root,'responsive','dashboard-1680x1050.png'));
  await nav('page=dashboard&theme=light&dock=collapsed', 1440, 900, 1.25);
  await shot(path.join(root,'responsive','dashboard-dpi125.png'));

  ws.close();
});
})();
