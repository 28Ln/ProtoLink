(async()=>{
  const list = await (await fetch('http://127.0.0.1:9223/json')).json();
  const target = list.find(t=>t.type==='page' && t.url.includes('protolink')) || list.find(t=>t.type==='page');
  if(!target) throw new Error('no target');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  let id=0; const pending=new Map(); const errors=[];
  ws.addEventListener('message',ev=>{
    const m=JSON.parse(ev.data);
    if(m.id&&pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}
    if(m.method==='Runtime.exceptionThrown') errors.push(JSON.stringify(m.params.exceptionDetails).slice(0,320));
    if(m.method==='Log.entryAdded' && m.params.entry.level==='error') errors.push(m.params.entry.text);
  });
  const send=(method,params={})=>new Promise(res=>{const mid=++id;pending.set(mid,res);ws.send(JSON.stringify({id:mid,method,params}));});
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  async function evalJs(expression){
    const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(r.exceptionDetails) errors.push(JSON.stringify(r.exceptionDetails).slice(0,320));
    return r.result?.result?.value;
  }
  const base='file:///' + encodeURI('C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v4/A-全页面-v4.html');
  ws.addEventListener('open',async()=>{
    await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable');
    await send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
    await send('Page.navigate',{url:base+'?page=dashboard&theme=dark&_='+Date.now()});
    await sleep(1000);
    const title0=await evalJs(`document.querySelector('#pageTitle')?.textContent`);
    await evalJs(`document.querySelector('[data-page="data_insights"]').click()`); await sleep(400);
    const title1=await evalJs(`document.querySelector('#pageTitle')?.textContent`);
    await evalJs(`document.querySelector('#settingsBtn').click()`); await sleep(300);
    const settingsOpen=await evalJs(`!document.querySelector('#settingsModal').hidden`);
    await evalJs(`document.querySelector('[data-set-tab="retention"]').click()`); await sleep(200);
    const pane=await evalJs(`!document.querySelector('[data-set-pane="retention"]').hidden`);
    await evalJs(`document.querySelector('[data-set-theme="light"]').click()`); await sleep(300);
    const theme=await evalJs(`document.documentElement.dataset.theme`);
    await evalJs(`document.querySelector('#settingsCancel').click()`); await sleep(200);
    await evalJs(`document.querySelector('[data-page="scheduled_presets"]').click()`); await sleep(400);
    const title2=await evalJs(`document.querySelector('#pageTitle')?.textContent`);
    await evalJs(`document.querySelector('#sendBtn').click()`); await sleep(300);
    const presetOpen=await evalJs(`!document.querySelector('#presetModal').hidden`);
    await evalJs(`document.querySelector('#presetSave').click()`); await sleep(200);
    const toast=await evalJs(`document.querySelector('#toast')?.textContent||''`);
    const summary={title0,title1,settingsOpen,pane,theme,title2,presetOpen,toast,errors};
    console.log(JSON.stringify(summary,null,2));
    ws.close();
  });
})();
