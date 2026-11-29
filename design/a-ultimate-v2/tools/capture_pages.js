const fs = require('fs');
const path = require('path');

(async () => {
const outDir = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v2/screenshots/pages';
fs.mkdirSync(outDir, { recursive: true });
const base = 'file:///C:/Users/Administrator/AppData/Local/Temp/protolink-v2-preview.html';
const pages = [
  ['01','dashboard'],['02','serial_studio'],['03','modbus_rtu_lab'],['04','modbus_tcp_lab'],['05','mqtt_client'],
  ['06','mqtt_server'],['07','tcp_client'],['08','tcp_server'],['09','udp_lab'],['10','packet_inspector'],
  ['11','register_monitor'],['12','automation_rules'],['13','script_console'],['14','data_tools'],['15','network_tools']
];
const themes = ['dark','light'];

const list = await (await fetch('http://127.0.0.1:9223/json')).json();
const target = list.find(t => t.type === 'page' && t.url.includes('protolink'))
  || list.find(t => t.type === 'page' && !t.url.startsWith('chrome://') && !t.url.startsWith('devtools://'));
if (!target) throw new Error('CDP page target not found');
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0; const pending = new Map();
ws.addEventListener('message', ev => { const m = JSON.parse(ev.data); if(m.id && pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id); } });
function send(method, params={}) { return new Promise(res => { const mid=++id; pending.set(mid,res); ws.send(JSON.stringify({id:mid,method,params})); }); }
function sleep(ms){ return new Promise(r=>setTimeout(r,ms)); }

ws.addEventListener('open', async () => {
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {width:1440,height:900,deviceScaleFactor:1,mobile:false});
  for (const theme of themes) {
    for (const [idx,page] of pages) {
      const url = `${base}?page=${page}&theme=${theme}&state=normal&dock=collapsed`;
      await send('Page.navigate', {url});
      // wait for the page title to match and for one animation frame to settle
      for (let i=0;i<30;i++) { await sleep(120); const r=await send('Runtime.evaluate',{expression:`document.querySelector('#pageTitle')?.textContent||''`,returnByValue:true}); if(r.result?.result?.value && r.result.result.value.length>1) break; }
      await sleep(950);
      const shot = await send('Page.captureScreenshot', {format:'png', fromSurface:true, captureBeyondViewport:false});
      const file = path.join(outDir, `${idx}-${page}-${theme}.png`);
      fs.writeFileSync(file, Buffer.from(shot.result.data, 'base64'));
      console.log('captured', path.basename(file));
    }
  }
  ws.close();
});
})();
