const list = await (await fetch('http://127.0.0.1:9223/json')).json();
const target = list.find(t => t.url.includes('protolink-v2-preview')) || list.find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
function send(method, params={}) { return new Promise((res) => { const mid=++id; const h=(ev)=>{ const m=JSON.parse(ev.data); if(m.id===mid){ ws.removeEventListener('message',h); res(m); } }; ws.addEventListener('message',h); ws.send(JSON.stringify({id:mid,method,params})); }); }
ws.addEventListener('open', async () => {
  await send('Runtime.enable');
  const r = await send('Runtime.evaluate', {expression:`(function(){try{setDockCollapsed(true);return JSON.stringify({body:document.querySelector('.body').className,dock:document.querySelector('.dock').className});}catch(e){return 'ERR:'+e.stack}})()`, returnByValue:true});
  console.log(r.result.result.value);
  const r2 = await send('Runtime.evaluate', {expression:`(function(){try{return JSON.stringify({f:typeof setDockCollapsed,d:typeof document, body:document.querySelector('.body').className})}catch(e){return 'ERR:'+e.message}})()`, returnByValue:true});
  console.log(r2.result.result.value);
  ws.close();
});
