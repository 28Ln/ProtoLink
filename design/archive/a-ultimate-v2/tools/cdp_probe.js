const list = await (await fetch('http://127.0.0.1:9223/json')).json();
const target = list.find(t => t.url.includes('protolink-v2-preview')) || list.find(t => t.type === 'page');
console.log('TARGET', target.url);
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
function send(method, params={}) { return new Promise((res, rej) => { const mid=++id; const h=(ev)=>{ const m=JSON.parse(ev.data); if(m.id===mid){ ws.removeEventListener('message',h); res(m); } }; ws.addEventListener('message',h); ws.send(JSON.stringify({id:mid,method,params})); }); }
ws.addEventListener('open', async () => {
  const r = await send('Runtime.evaluate', {expression:`JSON.stringify({bodyClass:document.querySelector('.body').className,dockClass:document.querySelector('.dock').className,page:document.querySelector('#pageTitle').textContent,search:location.search,q:Object.fromEntries(new URLSearchParams(location.search))})`, returnByValue:true});
  console.log(r.result.result.value);
  const errors = await send('Runtime.evaluate', {expression:`window.__errors`, returnByValue:true});
  console.log('ERR', errors.result.result.value);
  ws.close();
});
