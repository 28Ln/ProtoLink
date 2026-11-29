(async()=>{
  const fs=require('fs'); const path=require('path');
  const root='C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v4';
  const base='file:///' + encodeURI('C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v4/A-全页面-v4.html');
  const out=path.join(root,'screenshots','responsive'); fs.mkdirSync(out,{recursive:true});
  const list=await (await fetch('http://127.0.0.1:9223/json')).json();
  const t=list.find(x=>x.type==='page'&&x.url.startsWith('file://'))||list.find(x=>x.type==='page');
  if(!t) throw new Error('no target');
  const ws=new WebSocket(t.webSocketDebuggerUrl); let id=0; const p=new Map();
  ws.addEventListener('message',e=>{const m=JSON.parse(e.data); if(m.id&&p.has(m.id)){p.get(m.id)(m);p.delete(m.id);}});
  const send=(method,params={})=>new Promise(r=>{const i=++id;p.set(i,r);ws.send(JSON.stringify({id:i,method,params}));});
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  ws.addEventListener('open',async()=>{
    await send('Page.enable'); await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride',{width:1280,height:800,deviceScaleFactor:1,mobile:false});
    for(const [name,suffix] of [['01-insights-1280','page=data_insights&theme=dark'],['02-schedules-1280','page=scheduled_presets&theme=dark'],['03-settings-1280','page=data_insights&theme=dark&overlay=settings']]){
      await send('Page.navigate',{url:base+'?'+suffix+'&_='+Date.now()}); await sleep(1000);
      const s=await send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});
      fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(s.result.data,'base64'));
      console.log('captured',name);
    }
    await send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
    ws.close();
  });
})();
