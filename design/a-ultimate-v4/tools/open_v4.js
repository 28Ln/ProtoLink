(async()=>{
 const list=await (await fetch('http://127.0.0.1:9223/json')).json();
 const t=list.find(x=>x.type==="page"&&x.url.startsWith("file://"))||list.find(x=>x.type==="page");
 if(!t) throw new Error("no");
 const base="file:///"+encodeURI("C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v4/A-全页面-v4.html");
 const ws=new WebSocket(t.webSocketDebuggerUrl); let id=0;const p=new Map();
 ws.addEventListener("message",e=>{const m=JSON.parse(e.data); if(m.id&&p.has(m.id)){p.get(m.id)(m);p.delete(m.id);}});
 const send=(method,params={})=>new Promise(r=>{const i=++id;p.set(i,r);ws.send(JSON.stringify({id:i,method,params}));});
 ws.addEventListener("open",async()=>{
  await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride",{width:1440,height:900,deviceScaleFactor:1,mobile:false});
  await send("Page.navigate",{url:base+"?page=data_insights&theme=dark&_="+Date.now()});
  await new Promise(r=>setTimeout(r,900));
  await send("Page.bringToFront");
  ws.close();
 });
})();
