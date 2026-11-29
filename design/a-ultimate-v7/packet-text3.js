const { chromium } = require('C:/Users/Administrator/Desktop/Feiqiu/node_modules/playwright');
(async()=>{const b=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});const p=await b.newPage({viewport:{width:1440,height:900}});await p.goto('file:///C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v7/ProtoLink-v7-%E7%BB%88%E6%9E%81%E5%8E%9F%E5%9E%8B.html?x=1#page=packet_inspector&state=normal&theme=dark');await p.waitForTimeout(500);console.log((await p.locator('#pageMount').innerText()).slice(-500));await b.close();})();

