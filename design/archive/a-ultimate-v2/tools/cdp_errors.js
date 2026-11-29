const list = await (await fetch('http://127.0.0.1:9223/json')).json();
const target = list.find(t => t.url.includes('protolink-v2-preview')) || list.find(t => t.type === 'page');
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.addEventListener('message', ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') console.log('EXCEPTION', JSON.stringify(m.params.exceptionDetails, null, 2));
  if (m.method === 'Runtime.consoleAPICalled') console.log('CONSOLE', m.params.type, m.params.args?.map(a=>a.value||a.description).join(' '));
  if (m.method === 'Log.entryAdded') console.log('LOG', m.params.entry.level, m.params.entry.text);
});
function send(method, params={}) { return new Promise((res) => { const mid=++id; pending.set(mid,res); ws.send(JSON.stringify({id:mid,method,params})); }); }
ws.addEventListener('open', async () => {
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
  await send('Page.reload', {ignoreCache:true});
  await new Promise(r=>setTimeout(r,2500));
  const r = await send('Runtime.evaluate', {expression:`JSON.stringify({body:document.querySelector('.body').className,dock:document.querySelector('.dock').className,title:document.querySelector('#pageTitle').textContent,hasSet:typeof setDockCollapsed})`, returnByValue:true});
  console.log('STATE', r.result.result.value);
  ws.close();
});
