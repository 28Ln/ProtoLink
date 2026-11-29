const fs = require('fs');
const path = require('path');

const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v2';
const base = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate/A-终极版.html';
const out = path.join(root, 'A-全页面-终极版.html');
let html = fs.readFileSync(base, 'utf8');
const pageCss = fs.readFileSync(path.join(root, 'tools/page_styles.css'), 'utf8');
const pageJs = fs.readFileSync(path.join(root, 'tools/page_app.js'), 'utf8');

// 1) page system styles, before the closing style tag
html = html.replace('</style>', '\n' + pageCss + '\n</style>');

// 2) real 15-page navigation
const navPages = [
  ['工作台总览', 'dashboard'],
  ['串口工作台', 'serial_studio'],
  ['TCP 客户端', 'tcp_client'],
  ['TCP 服务端', 'tcp_server'],
  ['UDP 工作台', 'udp_lab'],
  ['MQTT 客户端', 'mqtt_client'],
  ['Modbus RTU 调试台', 'modbus_rtu_lab'],
  ['Modbus TCP 调试台', 'modbus_tcp_lab'],
  ['寄存器监视', 'register_monitor'],
  ['自动化规则', 'automation_rules'],
  ['脚本控制台', 'script_console'],
  ['报文分析台', 'packet_inspector'],
  ['数据工具', 'data_tools'],
  ['网络诊断', 'network_tools']
];
for (const [label, page] of navPages) {
  html = html.replace(`data-nav="${label}"`, `data-nav="${label}" data-page="${page}"`);
}
// add the missing MQTT server module right after MQTT client
const mqttClientAnchor = html.match(/<a class="nav-item" href="#" data-nav="MQTT 客户端" data-page="mqtt_client">[^\n]*?<\/a>/);
if (mqttClientAnchor) {
  const add = '\n        <a class="nav-item" href="#" data-nav="MQTT 服务端" data-page="mqtt_server"><svg class="ico"><use href="#i-server"/></svg><span class="label">MQTT 服务端</span><span class="tag">SRV</span></a>';
  html = html.replace(mqttClientAnchor[0], mqttClientAnchor[0] + add);
}

// 3) hero IDs + dynamic title
html = html.replace(
  '<div class="eyebrow"><b>协议调试</b><span class="dot"></span><span>Modbus TCP</span><span class="dot"></span><span id="sessionEyebrow">会话 TCP-C-01</span></div>',
  '<div class="eyebrow"><b id="heroDomain">协议调试</b><span class="dot"></span><span id="heroArea">协议调试</span><span class="dot"></span><span id="sessionEyebrow">会话 TCP-C-01</span></div>'
);
html = html.replace('<h1>Modbus TCP 调试台</h1>', '<h1 id="pageTitle">Modbus TCP 调试台</h1>');

// 4) replace the old Modbus-only workarea with the dynamic full-page mount
const workStart = html.indexOf('    <div class="workarea">');
const dockStart = html.indexOf('    <section class="dock">');
if (workStart < 0 || dockStart < 0 || dockStart <= workStart) throw new Error('workarea markers not found');
html = html.slice(0, workStart) + '    <div class="workarea" id="pageMount"></div>\n\n' + html.slice(dockStart);

// 5) page-state lab label
html = html.replace('<span class="lab">STATE LAB</span>', '<span class="lab">页面状态</span>');
html = html.replace('<span class="hint">1–5 切换 · 仅原型演示</span>', '<span class="hint">1–5 · 原型可切 · 每页都有真实状态文案</span>');

// 6) final CSS accents/animations, before closing style
const extras = `
/* ===== v2 shell final accents ===== */
.body.dock-hidden{grid-template-rows:auto 38px 28px minmax(0,1fr)!important}
.dock-hidden .dock{display:none!important}
.link-state.warn .dot{background:var(--warn);box-shadow:0 0 0 3px var(--warn-soft)}
.link-state.off .dot{background:var(--dim);box-shadow:none}
.module-row .status.warn{color:var(--warn)}
.module-row .status.ok{color:var(--green)}
.card .card-b.table-wrap{padding:0}
.card .card-b.table-wrap table{width:100%}
.workarea #pageMount{display:contents}
#pageMount .col{min-width:0}
#pageMount .col.context{display:flex;flex-direction:column;gap:10px}
.page-switch{animation:pageSwitch .16s cubic-bezier(.2,.8,.4,1) both}
@keyframes pageSwitch{from{opacity:.72;transform:translateY(2px)}to{opacity:1;transform:translateY(0)}}
.reduced-motion-safe{}
@media (prefers-reduced-motion: reduce){.page-switch{animation:none!important}}
`;
html = html.replace('</style>', extras + '\n</style>');

// 7) replace old Modbus-only script with the full-page app
const scriptStart = html.lastIndexOf('<script>');
const scriptEnd = html.indexOf('</script>', scriptStart);
if (scriptStart < 0 || scriptEnd < 0) throw new Error('script markers not found');
const newScript = `<script>\n${pageJs}\n</script>`;
html = html.slice(0, scriptStart) + newScript + html.slice(scriptEnd + '</script>'.length);

fs.writeFileSync(out, html, 'utf8');
console.log(JSON.stringify({ out, bytes: fs.statSync(out).size, navDataPages: (html.match(/data-page=/g) || []).length }, null, 2));
