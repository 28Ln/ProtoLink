const fs = require('fs');
const path = require('path');

const root = 'C:/Users/Administrator/Desktop/ProtoLink/design/a-ultimate-v2';
const pages = [
  {n:'01', id:'dashboard', title:'工作台总览', group:'工作台', arch:'overview', primary:'新建会话', ctx:'工作区 / 保留 / 快捷开始', note:'15 模块地图、活跃会话、最近事件；Blank 较大但可滚动。', actual:'有', current:'总览可用；当前信息密度偏低', design:'已重排', impl:'未接'},
  {n:'02', id:'serial_studio', title:'串口工作台', group:'传输链路', arch:'terminal', primary:'打开串口', ctx:'端口 / 帧统计 / 事件', note:'终端 + composer + 端口状态；长跑只增长计数。', actual:'有', current:'旧表单 + 终端', design:'已重排', impl:'未接'},
  {n:'03', id:'modbus_rtu_lab', title:'Modbus RTU 调试台', group:'协议调试', arch:'request', primary:'发送请求', ctx:'串口 / 时序 / 事件', note:'CRC 分色、事务时序、寄存器快照。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'04', id:'modbus_tcp_lab', title:'Modbus TCP 调试台', group:'协议调试', arch:'request', primary:'发送请求', ctx:'链路 / RTT / 事件', note:'此前唯一详细原型；实机并未按原型重排。', actual:'有', current:'旧表单；非 A 页面稿', design:'已重排', impl:'未接'},
  {n:'05', id:'mqtt_client', title:'MQTT 客户端', group:'传输链路', arch:'terminal', primary:'连接 Broker', ctx:'连接指标 / 发布 / 事件', note:'订阅表、消息流、TLS 错误。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'06', id:'mqtt_server', title:'MQTT 服务端', group:'传输链路', arch:'terminal', primary:'启动监听', ctx:'服务端指标 / 保留 / 事件', note:'侧栏旧原型缺此项；v2 已补，实际代码有面板。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'07', id:'tcp_client', title:'TCP 客户端', group:'传输链路', arch:'terminal', primary:'连接', ctx:'会话 / 快速动作 / 事件', note:'接收流只保留视口；断开不删证据。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'08', id:'tcp_server', title:'TCP 服务端', group:'传输链路', arch:'terminal', primary:'启动监听', ctx:'监听指标 / 客户端 / 事件', note:'客户端表 + 广播；拒绝计数可见。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'09', id:'udp_lab', title:'UDP 工作台', group:'传输链路', arch:'terminal', primary:'绑定端口', ctx:'绑定状态 / 端点 / 事件', note:'UDP 无连接；丢包/乱序必须可见。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'10', id:'packet_inspector', title:'报文分析台', group:'共享能力', arch:'inspector', primary:'暂停视图', ctx:'选中帧 / 缓冲与保留 / 视图事件', note:'此前无独立页，导航回落 dashboard；v2 已做全页稿 + Dock 双入口。', actual:'缺独立页', current:'导航错落 dashboard', design:'已画全页', impl:'需新增'},
  {n:'11', id:'register_monitor', title:'寄存器监视', group:'协议调试', arch:'matrix', primary:'开始轮询', ctx:'选中点位 / 阈值 / 事件', note:'高频刷新只更新可见行；异常保留上次快照。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'12', id:'automation_rules', title:'自动化规则', group:'自动化', arch:'matrix', primary:'启用规则', ctx:'运行记录 / 安全边界 / 事件', note:'规则/触发/动作/证据；循环保护。', actual:'有', current:'双页签高密度旧布局', design:'已重排', impl:'未接'},
  {n:'13', id:'script_console', title:'脚本控制台', group:'自动化', arch:'terminal', primary:'运行脚本', ctx:'输出 / 运行时 / 事件', note:'编辑器 + 输出 + 超时证据。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'14', id:'data_tools', title:'数据工具', group:'共享能力', arch:'matrix', primary:'转换', ctx:'输入来源 / 历史 / 事件', note:'6 个工具；输入不被修改。', actual:'有', current:'旧表单布局', design:'已重排', impl:'未接'},
  {n:'15', id:'network_tools', title:'网络诊断', group:'共享能力', arch:'matrix', primary:'开始诊断', ctx:'目标 / 结果详情 / 事件', note:'DNS/TCP/UDP 结果；本机留存。', actual:'有', current:'旧表单 + 空白输出区', design:'已重排', impl:'未接'}
];

const phaseCounts = [
  ['P0','基线与决策冻结',3,'388 tests / 15 入口 / 决策签字'],
  ['P1','Tokens 与主题接入',3,'双主题 + QSS + 对比度'],
  ['P2','全页壳层',6,'15 页可切 + 响应式 + 浮层'],
  ['P3','页面与状态',7,'5 原型 + 15 页状态 + 报文独立页'],
  ['P4','长数据与长运行',6,'50k / 暂停 / 更早 / 导出 / 8h soak'],
  ['P5','验收与交付',6,'30 页截图 + DPI + 打包 + 回滚']
];

const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');

function pageCard(p) {
  return `<article class="page-card" id="p-${p.id}">
    <div class="page-card-h">
      <div><div class="eyebrow">${p.n} · ${esc(p.group)} · ${esc(p.arch)}</div><h3>${esc(p.title)}</h3></div>
      <span class="tag ${p.actual === '有' ? 'ok' : 'bad'}">${esc(p.actual)}</span>
    </div>
    <div class="shots">
      <figure><img src="screenshots/pages/${p.n}-${p.id}-dark.png" alt="${esc(p.title)} 暗色"><figcaption><span class="dot"></span>DARK · 1440×900</figcaption></figure>
      <figure><img src="screenshots/pages/${p.n}-${p.id}-light.png" alt="${esc(p.title)} 亮色"><figcaption><span class="dot light"></span>LIGHT · 1440×900</figcaption></figure>
    </div>
    <div class="page-meta">
      <div><span>主操作</span><b>${esc(p.primary)}</b></div>
      <div><span>右侧上下文</span><b>${esc(p.ctx)}</b></div>
      <div><span>实际 UI</span><b class="${p.actual === '有' ? '' : 'bad'}">${esc(p.current)}</b></div>
    </div>
    <p class="page-note">${esc(p.note)}</p>
    <a class="open" href="A-全页面-终极版.html?page=${p.id}&theme=dark&dock=collapsed" target="_blank">打开交互原型 →</a>
  </article>`;
}

const html = `<!doctype html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ProtoLink A v2 · 全工作面设计系统</title>
<style>
:root{
  --bg:#090C0F;--top:#0C1014;--side:#0B0F13;--surface:#10151A;--surface2:#0E1318;--surface3:#161D24;
  --line:#1D252D;--line-strong:#2A343E;--text:#E7EDF3;--muted:#8D9AA7;--dim:#6E7C89;
  --accent:#D7A05C;--accent-hi:#E4B274;--accent-ink:#1A1207;--accent-soft:#3A2A18;--accent-line:#4A3A24;
  --blue:#6FA7C7;--green:#57A982;--red:#D06D6D;--warn:#D7A05C;
  --ok-soft:#0E1512;--ok-line:#26332C;--warn-soft:#241A0F;--warn-line:#3A2F20;--bad-soft:#151011;--bad-line:#4A2A2C;
  --ui:"Microsoft YaHei UI","Microsoft YaHei","Segoe UI","PingFang SC",sans-serif;
  --mono:"Cascadia Code","JetBrains Mono",Consolas,"Courier New",monospace;
}
html[data-theme="light"]{
  --bg:#F3F0E8;--top:#FAF7F0;--side:#EFEBE1;--surface:#FCFAF4;--surface2:#F6F2E9;--surface3:#ECE6D9;
  --line:#DDD6C7;--line-strong:#C6BDA9;--text:#1E241F;--muted:#566257;--dim:#5D6A60;
  --accent:#8A5B1E;--accent-hi:#A56C24;--accent-ink:#FFFAF0;--accent-soft:#F2E5CB;--accent-line:#D9BE8E;
  --blue:#3E6F8F;--green:#3F7A5B;--red:#B03B36;--warn:#8A5B1E;
  --ok-soft:#E9F1EA;--ok-line:#C9DCCB;--warn-soft:#F4E7CD;--warn-line:#DEC18D;--bad-soft:#F8E8E5;--bad-line:#E3B8B2;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--text)}
body{font:12.5px/1.55 var(--ui)}
a{color:var(--accent-hi);text-decoration:none}
a:hover{color:var(--text)}
.wrap{max-width:1460px;margin:0 auto;padding:0 28px}
.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--top) 92%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.top-in{height:52px;display:flex;align-items:center;gap:20px}
.brand{display:flex;align-items:center;gap:8px;font-weight:700;font-size:13px}
.brand:before{content:"◈";color:var(--accent);font-size:14px}
.top nav{display:flex;gap:16px;margin-left:28px;font:9px var(--mono);color:var(--muted)}
.top nav a{color:var(--muted)}
.top nav a:hover{color:var(--text)}
.top-right{margin-left:auto;display:flex;align-items:center;gap:8px}
.pill{font:9px var(--mono);color:var(--muted);border:1px solid var(--line);background:var(--surface2);padding:4px 7px}
.pill b{color:var(--green);font-weight:500}
.toggle{font:9px var(--mono);background:var(--surface2);border:1px solid var(--line);color:var(--muted);padding:5px 8px;cursor:pointer}
.toggle:hover{border-color:var(--accent-line);color:var(--text)}
.hero{padding:58px 0 34px;border-bottom:1px solid var(--line);background:linear-gradient(180deg,var(--surface2),var(--bg) 62%)}
.hero .eyebrow,.eyebrow{font:9px var(--mono);color:var(--dim);letter-spacing:.06em;text-transform:uppercase}
.hero h1{font-size:46px;line-height:1.12;letter-spacing:-.02em;margin:14px 0 12px;max-width:980px}
.hero h1 em{font-style:normal;color:var(--accent)}
.hero p{max-width:940px;color:var(--muted);font-size:13px;line-height:1.7;margin:0}
.hero .source{font:9px var(--mono);color:var(--dim);margin-top:18px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin:28px 0 0}
.kpi{background:var(--surface);padding:12px 13px}
.kpi span{display:block;font:8.5px var(--mono);color:var(--dim);letter-spacing:.05em}
.kpi b{display:block;font:24px var(--mono);font-weight:500;margin:3px 0 4px}
.kpi small{font-size:10px;color:var(--muted)}
.kpi.warn b{color:var(--warn)}.kpi.bad b{color:var(--red)}.kpi.ok b{color:var(--green)}
section{padding:52px 0;border-bottom:1px solid var(--line)}
.section-head{display:flex;align-items:flex-start;gap:16px;margin-bottom:22px}
.section-head .idx{font:11px var(--mono);color:var(--accent);padding-top:2px;min-width:34px}
.section-head h2{font-size:25px;line-height:1.2;margin:0 0 6px}
.section-head p{color:var(--muted);font-size:11.5px;line-height:1.65;margin:0;max-width:820px}
.section-head .spacer{flex:1}
.section-head .meta{font:9px var(--mono);color:var(--dim);white-space:nowrap}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:3px}
.panel-h{display:flex;align-items:center;gap:10px;padding:9px 12px;border-bottom:1px solid var(--line);background:var(--surface2);font-size:11.5px;font-weight:600}
.panel-h .right{margin-left:auto;font:9px var(--mono);color:var(--dim);font-weight:400}
.panel-b{padding:12px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.note{color:var(--muted);font-size:10.5px;line-height:1.65}
.tiny{font:9px var(--mono);color:var(--dim);line-height:1.6}
.table{width:100%;border-collapse:collapse;font-size:10.5px}
.table th{font:8.5px var(--mono);color:var(--dim);text-align:left;text-transform:uppercase;letter-spacing:.05em;border-bottom:1px solid var(--line);padding:8px 9px;background:var(--surface2)}
.table td{border-bottom:1px solid var(--line);padding:8px 9px;vertical-align:top}
.table tr:last-child td{border-bottom:0}
.table td.mono{font-family:var(--mono);font-size:9.5px;color:var(--muted)}
.tag{display:inline-block;font:8.5px var(--mono);border:1px solid var(--line);color:var(--dim);background:var(--surface2);padding:2px 5px;white-space:nowrap}
.tag.ok{color:var(--green);border-color:var(--ok-line);background:var(--ok-soft)}
.tag.bad{color:var(--red);border-color:var(--bad-line);background:var(--bad-soft)}
.tag.warn{color:var(--warn);border-color:var(--warn-line);background:var(--warn-soft)}
.swatches{display:grid;grid-template-columns:repeat(5,1fr);gap:1px;background:var(--line);border:1px solid var(--line)}
.swatch{background:var(--surface);padding:7px}
.swatch .chip{height:34px;border:1px solid var(--line);margin-bottom:6px}
.swatch .n{font:8.5px var(--mono);color:var(--muted);display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.swatch .h{font:8px var(--mono);color:var(--dim);display:block;margin-top:1px}
.colorline{display:flex;height:8px;border:1px solid var(--line);margin-bottom:8px}
.colorline span{height:100%}
.spec-row{display:grid;grid-template-columns:120px 1fr;gap:12px;padding:8px 0;border-bottom:1px solid var(--line);font-size:10.5px}
.spec-row:last-child{border-bottom:0}
.spec-row .k{font:9px var(--mono);color:var(--dim)}
.spec-row .v{color:var(--muted)}
.spec-row b{color:var(--text);font-weight:500}
.shot{width:100%;display:block;border:1px solid var(--line);background:var(--surface2)}
.shot-cap{font:8.5px var(--mono);color:var(--dim);margin-top:5px;display:flex;gap:6px;align-items:center}
.dot{width:5px;height:5px;border-radius:50%;background:var(--green);display:inline-block}
.dot.light{background:var(--warn)}
.pages-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.page-card{background:var(--surface);border:1px solid var(--line);border-radius:3px;padding:12px;scroll-margin-top:62px}
.page-card-h{display:flex;align-items:flex-start;gap:10px;margin-bottom:9px}
.page-card-h .eyebrow{display:block;margin-bottom:4px}
.page-card-h h3{font-size:16px;margin:0;line-height:1.2}
.page-card-h .tag{margin-left:auto}
.shots{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.shots img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block;border:1px solid var(--line);background:var(--surface2)}
.shots figcaption{font:8px var(--mono);color:var(--dim);margin-top:4px;display:flex;align-items:center;gap:5px}
.page-meta{display:grid;grid-template-columns:1fr 1fr 1fr;gap:1px;background:var(--line);border:1px solid var(--line);margin-top:10px}
.page-meta div{background:var(--surface2);padding:6px 7px;min-width:0}
.page-meta span{display:block;font:8px var(--mono);color:var(--dim)}
.page-meta b{display:block;font-size:9.5px;color:var(--muted);font-weight:400;margin-top:2px;line-height:1.3;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.page-meta b.bad{color:var(--red)}
.page-note{font-size:9.5px;color:var(--dim);line-height:1.55;margin:8px 0 5px;min-height:30px}
.open{font:9px var(--mono);color:var(--accent-hi)}
.state-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.state-grid figure{margin:0;background:var(--surface);border:1px solid var(--line);padding:8px}
.state-grid img{width:100%;display:block;border:1px solid var(--line)}
.state-grid figcaption{font:9px var(--mono);color:var(--muted);padding-top:6px}
.callout{border-left:2px solid var(--accent);background:var(--surface2);padding:10px 12px;color:var(--muted);font-size:10.5px;line-height:1.65}
.callout b{color:var(--text)}
.files{width:100%;border-collapse:collapse;font-size:10px}
.files th{font:8.5px var(--mono);color:var(--dim);text-align:left;border-bottom:1px solid var(--line);padding:7px}
.files td{border-bottom:1px solid var(--line);padding:7px;vertical-align:top}
.files td.mono{font:9px var(--mono);color:var(--muted)}
.compare{width:100%;border-collapse:collapse;font-size:10px}
.compare th{font:8.5px var(--mono);color:var(--dim);text-align:left;border-bottom:1px solid var(--line);padding:6px 7px;background:var(--surface2)}
.compare td{border-bottom:1px solid var(--line);padding:6px 7px;vertical-align:top}
.compare tr:last-child td{border-bottom:0}
.compare img{width:100%;height:70px;object-fit:cover;object-position:top left;border:1px solid var(--line);display:block}
.compare .cap{font:8px var(--mono);color:var(--dim);margin-top:3px}
.compare .nm{font-size:10.5px;font-weight:600}
.compare .id{display:block;font:8.5px var(--mono);color:var(--dim);margin-top:2px}
.compare .verdict{font:8.5px var(--mono);color:var(--muted);line-height:1.5}
.compare .verdict b{color:var(--red);font-weight:500}
.phase{display:grid;grid-template-columns:54px 1fr 60px;gap:12px;align-items:center;padding:9px 0;border-bottom:1px solid var(--line)}
.phase:last-child{border-bottom:0}
.phase .id{font:10px var(--mono);color:var(--accent)}
.phase .nm{font-size:11px;font-weight:600}
.phase .ds{font-size:10px;color:var(--muted);margin-top:2px}
.phase .ct{font:9px var(--mono);color:var(--dim);text-align:right}
.decisions{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.decision{border:1px solid var(--line);background:var(--surface);padding:11px 12px}
.decision .k{font:8.5px var(--mono);color:var(--dim)}
.decision b{display:block;font-size:12px;margin:4px 0 3px}
.decision span{font-size:10px;color:var(--muted);line-height:1.55}
.residual{background:var(--bad-soft);border:1px solid var(--bad-line);padding:12px}
.residual b{color:var(--red)}
.residual p{color:var(--muted);font-size:10.5px;line-height:1.6;margin:5px 0 0}
.footer{padding:28px 0 50px;color:var(--dim);font:9px var(--mono);display:flex;gap:18px;flex-wrap:wrap}
.footer a{color:var(--muted)}
@media (max-width:1100px){
  .kpis{grid-template-columns:1fr 1fr}.grid4{grid-template-columns:1fr 1fr}.pages-grid{grid-template-columns:1fr}
  .hero h1{font-size:36px}.top nav{display:none}.grid2,.grid3,.state-grid,.decisions{grid-template-columns:1fr}
}
@media (max-width:700px){
  .wrap{padding:0 16px}.kpis{grid-template-columns:1fr 1fr}.swatches{grid-template-columns:1fr 1fr}
  .shots{grid-template-columns:1fr}.page-meta{grid-template-columns:1fr}
}
</style>
</head>
<body>
<header class="top"><div class="wrap top-in">
  <div class="brand">ProtoLink <span class="pill">A v2 · FULL WORKBENCH</span></div>
  <nav><a href="#status">现状</a><a href="#system">设计系统</a><a href="#pages">15 页矩阵</a><a href="#states">状态</a><a href="#data">长数据</a><a href="#assets">资源</a><a href="#workflow">工作流</a></nav>
  <div class="top-right"><span class="pill">DESIGN PACK <b>2.0.0</b></span><button class="toggle" id="themeBtn" type="button">LIGHT</button></div>
</div></header>

<main>
<div class="hero"><div class="wrap">
  <div class="eyebrow">ProtoLink / design system v2 / 2026-11-28</div>
  <h1>精密仪表，<em>全工作面</em>。<br>15 页都能改，不是一张 Modbus 海报。</h1>
  <p>同一套壳层、五种页面原型、五状态契约、双主题、长数据与长运行策略。所有页面已有布局、文案、截图与资源；生产 Qt 还没有按这套方案改。下面先把“现在到哪了”说清楚，再给可直接执行的任务图。</p>
  <div class="source">DESIGN PACK COMPLETE · PRODUCTION UI NOT YET REBUILT · 388 TESTS PASSED BASELINE</div>
  <div class="kpis">
    <div class="kpi"><span>ACTUAL FUNCTION PAGES</span><b>14 / 15</b><small>packet_inspector 无独立页，导航回落 dashboard</small></div>
    <div class="kpi warn"><span>A-GRADE FINAL PAGES</span><b>0 / 15</b><small>实机界面尚未按任何一页定稿</small></div>
    <div class="kpi ok"><span>DESIGN V2 COVERAGE</span><b>15 / 15</b><small>15 页 × 双主题，30 张页面截图</small></div>
    <div class="kpi bad"><span>QT IMPLEMENTATION</span><b>0 / 15</b><small>本轮只交付设计与资源，不改生产代码</small></div>
  </div>
</div></div>

<section id="status"><div class="wrap">
  <div class="section-head"><span class="idx">01</span><div><h2>先回答：现在到底是什么情况</h2><p>项目不是“UI 快做完了”，而是“功能基本齐、视觉定稿为零、设计包刚补齐”。把三件事分开：实际功能、现有 UI、v2 设计包、生产改造。</p></div><div class="spacer"></div><span class="meta">15 MODULES · 31 TASKS</span></div>
  <div class="grid4">
    <div class="panel"><div class="panel-h">实际功能<span class="right">REAL</span></div><div class="panel-b"><div class="note">14/15 模块有实际功能页；13 个外置面板，dashboard 在 main_window 内。packet_inspector 没有独立页。</div></div></div>
    <div class="panel"><div class="panel-h">现有 UI<span class="right">CURRENT</span></div><div class="panel-b"><div class="note">旧表单布局为主，Modbus TCP 是唯一详细原型；实机没有按原型重排。A 级页面定稿 0/15。</div></div></div>
    <div class="panel"><div class="panel-h">v2 设计包<span class="right">DESIGN</span></div><div class="panel-b"><div class="note">15 页完成布局、状态文案、双主题、截图、tokens、QSS、页面规范、QA 与 31 任务工作流。</div></div></div>
    <div class="panel"><div class="panel-h">生产改造<span class="right">CODE</span></div><div class="panel-b"><div class="note">尚未开始。P4 FrameBuffer 核心已实现但 24h/500MB 淘汰未接 inspector；8h soak、流式导出仍未完成。</div></div></div>
  </div>
  <div style="height:12px"></div>
  <div class="panel"><div class="panel-h">15 模块矩阵<span class="right">ACTUAL vs DESIGN vs IMPL</span></div><div class="panel-b" style="padding:0">
    <table class="table"><thead><tr><th>#</th><th>模块</th><th>实际功能</th><th>现有 UI</th><th>v2 设计</th><th>生产改造</th></tr></thead><tbody>
    ${pages.map(p=>`<tr><td class="mono">${p.n}</td><td><b>${p.title}</b></td><td><span class="tag ${p.actual==='有'?'ok':'bad'}">${p.actual}</span></td><td class="mono">${p.current}</td><td><span class="tag ok">${p.design}</span></td><td><span class="tag ${p.impl==='未接'?'warn':'bad'}">${p.impl}</span></td></tr>`).join('')}
    </tbody></table>
  </div></div>
  <div style="height:12px"></div>
  <div class="panel"><div class="panel-h">设计稿 vs 实机 · 15 组对照<span class="right">DON'T CONFUSE DESIGN WITH PRODUCTION</span></div><div class="panel-b" style="padding:0">
    <table class="compare"><thead><tr><th style="width:110px">模块</th><th>实机 / 当前</th><th>v2 设计 / 暗色</th><th style="width:190px">判定</th></tr></thead><tbody>
    ${pages.map(p=>{
      const shotIdx = String(parseInt(p.n, 10) - 1).padStart(2, '0');
      return `<tr><td><div class="nm">${p.title}</div><span class="id">${p.n} · ${p.id}</span></td><td><img src="screenshots/actual/${shotIdx}-${p.id}.png" alt="${p.title} 实机"><div class="cap">实机 · 当前构建</div></td><td><img src="screenshots/pages/${p.n}-${p.id}-dark.png" alt="${p.title} 设计"><div class="cap">v2 设计 · 1440×900</div></td><td><div class="verdict">${p.actual === '缺独立页' ? '<b>缺独立页</b> · 导航回落 dashboard' : '有功能页 · 未按 v2 重排'}<br>A 级定稿：0/15</div></td></tr>`;
    }).join('')}
    </tbody></table>
  </div></div>
  <div class="callout" style="margin-top:12px"><b>结论：</b>布局和资源现在有了，但还只是设计与原型，不是已经改好的 Qt。任何“已完成”的汇报都要分开写：设计包 15/15；生产改造 0/15；A 级定稿 0/15。</div>
</div></section>

<section id="system"><div class="wrap">
  <div class="section-head"><span class="idx">02</span><div><h2>设计系统：一套结构，两套值</h2><p>延续已接受的 A“精密仪表”。石墨/黄铜暗色，暖纸亮色；1px 边框、2/3px 圆角、无阴影；等宽数字。不换框架，不做 React/Tauri。</p></div><div class="spacer"></div><span class="meta">TOKENS 2.0</span></div>
  <div class="grid2">
    <div class="panel"><div class="panel-h">暗色 / Dark<span class="right">DEFAULT</span></div><div class="panel-b">
      <div class="colorline"><span style="width:18%;background:#090C0F"></span><span style="width:18%;background:#10151A"></span><span style="width:18%;background:#1D252D"></span><span style="width:18%;background:#8D9AA7"></span><span style="width:18%;background:#D7A05C"></span><span style="width:10%;background:#57A982"></span></div>
      <div class="swatches">
        ${[['BG','#090C0F'],['SURFACE','#10151A'],['LINE','#1D252D'],['TEXT','#E7EDF3'],['MUTED','#8D9AA7'],['ACCENT','#D7A05C'],['ACCENT HI','#E4B274'],['GREEN','#57A982'],['BLUE','#6FA7C7'],['RED','#D06D6D']].map(([n,h])=>`<div class="swatch"><div class="chip" style="background:${h}"></div><span class="n">${n}</span><span class="h">${h}</span></div>`).join('')}
      </div>
    </div></div>
    <div class="panel"><div class="panel-h">亮色 / Light<span class="right">PERSISTED</span></div><div class="panel-b">
      <div class="colorline"><span style="width:18%;background:#F3F0E8"></span><span style="width:18%;background:#FCFAF4"></span><span style="width:18%;background:#DDD6C7"></span><span style="width:18%;background:#566257"></span><span style="width:18%;background:#8A5B1E"></span><span style="width:10%;background:#3F7A5B"></span></div>
      <div class="swatches">
        ${[['BG','#F3F0E8'],['SURFACE','#FCFAF4'],['LINE','#DDD6C7'],['TEXT','#1E241F'],['MUTED','#566257'],['ACCENT','#8A5B1E'],['ACCENT HI','#A56C24'],['GREEN','#3F7A5B'],['BLUE','#3E6F8F'],['RED','#B03B36']].map(([n,h])=>`<div class="swatch"><div class="chip" style="background:${h}"></div><span class="n">${n}</span><span class="h">${h}</span></div>`).join('')}
      </div>
    </div></div>
  </div>
  <div style="height:12px"></div>
  <div class="grid2">
    <div class="panel"><div class="panel-h">布局 token<span class="right">CSS px · 100% DPI</span></div><div class="panel-b">
      <div class="spec-row"><span class="k">SIDEBAR</span><span class="v"><b>226</b> / 64 紧凑 · 1px 右边框</span></div>
      <div class="spec-row"><span class="k">TOP / TABS</span><span class="v"><b>50</b> / <b>38</b> · 状态条 28</span></div>
      <div class="spec-row"><span class="k">DOCK</span><span class="v"><b>216</b> / 34 折叠 · 6 行视口</span></div>
      <div class="spec-row"><span class="k">WORKAREA</span><span class="v"><b>1.6fr / .88fr</b> · 右列 ≥300</span></div>
      <div class="spec-row"><span class="k">INSPECTOR</span><span class="v"><b>1.55fr / .75fr</b> · 右列 ≥320</span></div>
      <div class="spec-row"><span class="k">WINDOW</span><span class="v">参考 <b>1440×900</b> · 最小 <b>1180×760</b></span></div>
      <div class="spec-row"><span class="k">RADIUS</span><span class="v">控件 <b>2</b> · 面板 <b>3</b> · 无阴影</span></div>
    </div></div>
    <div class="panel"><div class="panel-h">字体与数字<span class="right">MONO NUMERALS</span></div><div class="panel-b">
      <div class="spec-row"><span class="k">UI FONT</span><span class="v">Microsoft YaHei UI / Segoe UI <b>12.5px</b> base</span></div>
      <div class="spec-row"><span class="k">MONO</span><span class="v">Cascadia Code / Consolas → 地址、帧长、RTT、寄存器</span></div>
      <div class="spec-row"><span class="k">SCALE</span><span class="v">micro 9 · caption 9.5 · small 10.5 · title 21 · hero 26</span></div>
      <div class="spec-row"><span class="k">READABLE</span><span class="v">最小 <b>10.5px</b>；mono 值不低于 9px（仅元信息）</span></div>
      <div class="spec-row"><span class="k">MOTION</span><span class="v">fast 120 · base 160 · slow 220 · theme 180 · toast 1900</span></div>
      <div class="spec-row"><span class="k">CONTRAST</span><span class="v">正文 ≥4.5:1；关键数值 ≥7:1；dim 不用于关键值</span></div>
    </div></div>
  </div>
  <div style="height:12px"></div>
  <div class="panel"><div class="panel-h">壳层尺寸图<span class="right">SHELL MAP · 226 / 50 / 38 / 28 / 216 / 25</span></div><div class="panel-b"><img class="shot" src="resources/diagrams/shell-map.svg" alt="壳层尺寸图"></div></div>
</div></section>

<section id="pages"><div class="wrap">
  <div class="section-head"><span class="idx">03</span><div><h2>15 页矩阵：每页都有暗/亮两版</h2><p>不是 15 套互不相干的页面；五种原型（overview / request / terminal / matrix / inspector）复用壳层。报文分析台是独立页 + Dock 摘要双入口，不再回落 dashboard。</p></div><div class="spacer"></div><span class="meta">30 SHOTS · 1440×900</span></div>
  <div class="pages-grid">${pages.map(pageCard).join('')}</div>
</div></section>

<section id="states"><div class="wrap">
  <div class="section-head"><span class="idx">04</span><div><h2>状态不是换皮，是对象生命周期</h2><p>normal / empty / waiting / processing / fault。每页都有对应文案；空态不造数据，故障必须给 owner/boundary/evidence/recovery。状态条只在原型用于演示，生产由真实对象驱动。</p></div><div class="spacer"></div><span class="meta">5 STATES × 2 THEMES</span></div>
  <div class="grid2" style="align-items:start">
    <div class="panel"><div class="panel-h">状态机<span class="right">CONTRACT</span></div><div class="panel-b"><img class="shot" src="resources/diagrams/state-machine.svg" alt="状态机"></div></div>
    <div class="state-grid">
      <figure><img src="screenshots/states/modbus_tcp-empty-dark.png" alt="空态暗色"><figcaption>EMPTY · 无对象 · 无假数据</figcaption></figure>
      <figure><img src="screenshots/states/modbus_tcp-waiting-dark.png" alt="等待暗色"><figcaption>WAITING · 外部 IO · 2.4 / 8.0s</figcaption></figure>
      <figure><img src="screenshots/states/modbus_tcp-processing-dark.png" alt="处理中暗色"><figcaption>PROCESSING · 本地任务 · 860 / 1,284</figcaption></figure>
      <figure><img src="screenshots/states/modbus_tcp-error-light.png" alt="故障亮色"><figcaption>FAULT · MODBUS_EX_02 · 亮色可读</figcaption></figure>
    </div>
  </div>
  <div style="height:12px"></div>
  <div class="grid2">
    <div class="panel"><div class="panel-h">异常契约<span class="right">FAULT ENVELOPE</span></div><div class="panel-b">
      <div class="spec-row"><span class="k">CODE</span><span class="v"><b>MODBUS_EX_02</b> · 可复制、可检索</span></div>
      <div class="spec-row"><span class="k">OWNER</span><span class="v">remote-device · 不是“系统错误”</span></div>
      <div class="spec-row"><span class="k">BOUNDARY</span><span class="v">远端拒绝 · 链路仍在线</span></div>
      <div class="spec-row"><span class="k">EVIDENCE</span><span class="v">原始帧 9 B · #E-0412</span></div>
      <div class="spec-row"><span class="k">LAST</span><span class="v">14:32:08.570 · 40002 = 255</span></div>
      <div class="spec-row"><span class="k">RECOVERY</span><span class="v">调整地址并重试；不要用重连掩盖</span></div>
    </div></div>
    <div class="panel"><div class="panel-h">跨页证明<span class="right">SERIAL · LIGHT</span></div><div class="panel-b"><img class="shot" src="screenshots/states/serial_studio-error-light.png" alt="串口故障亮色"><div class="shot-cap"><span class="dot light"></span>同一状态契约可跨页面复用 · 不是 Modbus 专属</div></div></div>
  </div>
</div></section>

<section id="data"><div class="wrap">
  <div class="section-head"><span class="idx">05</span><div><h2>长数据：视图暂停，采集不暂停</h2><p>50,000 活帧只做视口渲染；24h / 500MB 是证据保留约束；超过 90% 内存只降采样显示，不丢原始字节。暂停、回到最新、加载更早、流式导出都必须有明确反馈。</p></div><div class="spacer"></div><span class="meta">P4 · LONG RUN</span></div>
  <div class="grid2" style="align-items:start">
    <div class="panel"><div class="panel-h">管线<span class="right">ONE SOURCE, MANY SURFACES</span></div><div class="panel-b"><img class="shot" src="resources/diagrams/data-pipeline.svg" alt="数据管线"></div></div>
    <div class="panel"><div class="panel-h">暂停态实拍<span class="right">PAUSE VIEW, NOT CAPTURE</span></div><div class="panel-b"><img class="shot" src="screenshots/overlays/packet-inspector-paused-dark.png" alt="报文暂停暗色"><div class="shot-cap"><span class="dot"></span>视图冻结 · 后台 +N · 原始帧完整保留</div></div></div>
  </div>
  <div style="height:12px"></div>
  <div class="grid4">
    <div class="panel"><div class="panel-h">50k<span class="right">VIEW</div><div class="panel-b"><div class="tiny">只渲染视口 8 行；批量 64；单帧预算 16ms；不整表重排。</div></div></div>
    <div class="panel"><div class="panel-h">24h/500MB<span class="right">EVIDENCE</span></div><div class="panel-b"><div class="tiny">原始证据分块保留；超限淘汰有记录；导出可回读。</div></div></div>
    <div class="panel"><div class="panel-h">8h<span class="right">SOAK</span></div><div class="panel-b"><div class="tiny">连续采集无泄漏、无卡死；暂停/导出/加载更早中途操作。</div></div></div>
    <div class="panel"><div class="panel-h">现状<span class="right">GAP</span></div><div class="panel-b"><div class="tiny">FrameBuffer 核心已有；24h/500MB 淘汰未接 inspector；8h soak/流式导出未完成。</div></div></div>
  </div>
</div></section>

<section id="motion"><div class="wrap">
  <div class="section-head"><span class="idx">06</span><div><h2>动效只解释状态变化</h2><p>统一口径，替代旧方案里 120–220ms 与 160/220/320ms 的冲突。页面切换、状态卡、浮层、Dock、Toast 都有明确时长；逐行循环、假进度、glow 全部禁止。</p></div><div class="spacer"></div><span class="meta">FAST 120 / BASE 160 / SLOW 220</span></div>
  <div class="panel"><div class="panel-b"><img class="shot" src="resources/diagrams/motion-timeline.svg" alt="动效时间线"></div></div>
  <div style="height:12px"></div>
  <div class="grid3">
    <div class="panel"><div class="panel-h">允许<span class="right">ALLOWED</span></div><div class="panel-b"><div class="tiny">页面切换 160ms fade + 2px；状态卡 160ms + 3px；浮层 160ms scale .98→1；Dock 220ms；单行高亮 120ms；Toast 1900ms。</div></div></div>
    <div class="panel"><div class="panel-h">禁止<span class="right">FORBIDDEN</span></div><div class="panel-b"><div class="tiny">逐行动画、逐帧数字滚动、假进度、背景渐变、glow、暂停时行入场、用动画掩盖故障。</div></div></div>
    <div class="panel"><div class="panel-h">减少动态<span class="right">REDUCED MOTION</span></div><div class="panel-b"><div class="tiny">尊重系统设置；时长归零保留静态状态；不靠闪烁表达“实时”。</div></div></div>
  </div>
</div></section>

<section id="assets"><div class="wrap">
  <div class="section-head"><span class="idx">07</span><div><h2>资源包：拿来就能交给工程</h2><p>设计包与原型在同一个目录；所有资源在 zip 内。注意：这些是设计/原型资源，不是已经合入 Qt 的生产代码。</p></div><div class="spacer"></div><span class="meta">DESIGN PACK 2.0.0</span></div>
  <div class="grid2" style="align-items:start">
    <div class="panel"><div class="panel-h">文件清单<span class="right">RELATIVE TO design/a-ultimate-v2</span></div><div class="panel-b" style="padding:0">
      <table class="files"><thead><tr><th>文件</th><th>用途</th></tr></thead><tbody>
        <tr><td class="mono">A-全页面-终极版.html</td><td>15 页交互原型；?page= / ?theme= / ?state= / ?dock=</td></tr>
        <tr><td class="mono">A-设计系统-v2.html</td><td>本页：现状、设计系统、15 页矩阵、状态、资源、工作流</td></tr>
        <tr><td class="mono">resources/design-tokens.json</td><td>v2 token：布局/字体/双主题/状态/数据/动效/Qt</td></tr>
        <tr><td class="mono">resources/theme_qt.py</td><td>QSS + QPalette 生成器；ThemeManager</td></tr>
        <tr><td class="mono">resources/theme_dark.qss<br>resources/theme_light.qss</td><td>两份生成后的 QSS（含页面组件契约）</td></tr>
        <tr><td class="mono">resources/page-specs.md</td><td>15 页逐页规范与验收</td></tr>
        <tr><td class="mono">resources/copy-deck.md</td><td>15 页四状态文案 + 微文案</td></tr>
        <tr><td class="mono">resources/qa-matrix.md</td><td>设计包 / 页面 / 状态 / 长数据 / 回归验收</td></tr>
        <tr><td class="mono">resources/objectname-map.md</td><td>既有 objectName 不改名 + 新增 Page* 原语</td></tr>
        <tr><td class="mono">resources/motion.md</td><td>统一动效口径与 Qt 映射</td></tr>
        <tr><td class="mono">resources/workflow.yaml</td><td>31 任务 P0–P5，可直接执行</td></tr>
        <tr><td class="mono">screenshots/*</td><td>30 页 + 15 实机对照 + 9 状态 + 8 浮层 + 4 响应式</td></tr>
        <tr><td class="mono">README.md</td><td>当前状态、目录、执行顺序、已知缺口</td></tr>
        <tr><td class="mono">asset-manifest.json</td><td>全部文件的类别、大小与 SHA-256</td></tr>
        <tr><td class="mono">A-终极资源包-v2.zip</td><td>上述资源的打包副本</td></tr>
      </tbody></table>
    </div></div>
    <div class="panel"><div class="panel-h">浮层与长数据<span class="right">INTERACTION PROOF</span></div><div class="panel-b">
      <div class="grid2">
        <figure style="margin:0"><img class="shot" src="screenshots/overlays/command-palette-dark.png" alt="命令面板"><div class="shot-cap"><span class="dot"></span>命令面板 · Ctrl+K</div></figure>
        <figure style="margin:0"><img class="shot" src="screenshots/overlays/help-drawer-light.png" alt="帮助抽屉"><div class="shot-cap"><span class="dot light"></span>帮助抽屉 · 亮色</div></figure>
      </div>
      <div class="callout" style="margin-top:10px"><b>临时交接：</b>本机生成、默认脱敏、24h 失效；凭据永不进入交接包。它是交互原型，不生成真实文件。</div>
    </div></div>
  </div>
</div></section>

<section id="workflow"><div class="wrap">
  <div class="section-head"><span class="idx">08</span><div><h2>改造工作流：31 个任务，按依赖跑</h2><p>不是“排期”，是任务图。每项都有 reads / writes / actions / exit_gate / rollback。P0 冻结、P1 主题、P2 壳层、P3 页面与状态、P4 长数据、P5 验收交付。</p></div><div class="spacer"></div><span class="meta">WORKFLOW 2.0</span></div>
  <div class="grid2" style="align-items:start">
    <div class="panel"><div class="panel-h">阶段<span class="right">31 TASKS</span></div><div class="panel-b">
      ${phaseCounts.map(([id,nm,ct,ds])=>`<div class="phase"><span class="id">${id}</span><div><div class="nm">${nm}</div><div class="ds">${ds}</div></div><span class="ct">${ct} tasks</span></div>`).join('')}
    </div></div>
    <div class="panel"><div class="panel-h">执行顺序（摘要）<span class="right">DEPENDENCY GRAPH</span></div><div class="panel-b">
      <div class="tiny" style="line-height:1.9">P0-01 → P0-02 → P0-03 → P1-01 → P1-02 → P1-03<br>→ P2-01 → P2-02 → P2-03 → P2-04 → P2-05 → P2-06<br>→ P3-01 → P3-02 / P3-03 / P3-04 / P3-05 / P3-06 → P3-07<br>→ P4-01 → P4-02 → P4-03 → P4-04 → P4-05 → P4-06<br>→ P5-01 → P5-02 → P5-03 → P5-04 → P5-05 → P5-06</div>
      <div class="callout" style="margin-top:12px"><b>硬约束：</b>PySide6 锁定 6.8.3；不要升到 6.12（全量测试 abort）。每阶段跑 388 基线（以实际执行数为准）与 smoke-check。设计包完成 ≠ Qt 已改造。</div>
    </div></div>
  </div>
</div></section>

<section id="decisions"><div class="wrap">
  <div class="section-head"><span class="idx">09</span><div><h2>已经定下的 / 还没有做的</h2><p>把“待拍板”变成默认决策，避免改造时反复。非阻塞项单独列出，不伪装成已完成。</p></div><div class="spacer"></div><span class="meta">DECISION LOG</span></div>
  <div class="decisions">
    <div class="decision"><span class="k">DECIDED</span><b>页面模板</b><span>五个原型，不再以 Modbus TCP 单页为母版复制；15 页按原型组织。</span></div>
    <div class="decision"><span class="k">DECIDED</span><b>报文分析台</b><span>独立页 + Dock 摘要双入口；共用同一保留区/模型，导航不再回落 dashboard。</span></div>
    <div class="decision"><span class="k">DECIDED</span><b>主题</b><span>默认暗色，亮色持久化；双主题同结构，由 token 生成。</span></div>
    <div class="decision"><span class="k">DECIDED</span><b>窗口 / DPI</b><span>参考 1440×900；最小 1180×760；100/125/150% DPI 纳入验收。</span></div>
    <div class="decision"><span class="k">DECIDED</span><b>动效</b><span>fast 120 / base 160 / slow 220 / theme 180 / toast 1900；减少动态归零。</span></div>
    <div class="decision"><span class="k">DECIDED</span><b>长数据</b><span>暂停视图不暂停采集；50k 视口；24h/500MB；1:10 降采样可见。</span></div>
  </div>
  <div style="height:12px"></div>
  <div class="grid2">
    <div class="residual"><b>尚未完成（生产）</b><p>15 页 Qt 改造 0/15；packet_inspector 独立页未注册；FrameBuffer 24h/500MB 淘汰未接 inspector；8h soak、流式导出未验收；真实 Qt 截图未生成。</p></div>
    <div class="residual" style="background:var(--warn-soft);border-color:var(--warn-line)"><b style="color:var(--warn)">非阻塞项</b><p>150% DPI 截图未补；字体子集/安装包资源未验证；真实设备故障样本仍可扩充；P4 性能数字需在目标机复测。</p></div>
  </div>
</div></section>
</main>

<footer class="wrap footer">
  <span>ProtoLink A v2 · Full Workbench · Design Pack 2.0.0 · 2026-11-28</span>
  <span>DESIGN COMPLETE · PRODUCTION NOT STARTED</span>
  <span><a href="resources/workflow.yaml">workflow.yaml</a> · <a href="resources/page-specs.md">page-specs.md</a> · <a href="A-全页面-终极版.html">prototype</a></span>
</footer>

<script>
(function(){
  const btn = document.getElementById('themeBtn');
  let theme = localStorage.getItem('protolink-design-theme') || 'dark';
  function apply(t){ document.documentElement.dataset.theme = t; btn.textContent = t === 'dark' ? 'LIGHT' : 'DARK'; localStorage.setItem('protolink-design-theme', t); }
  apply(theme);
  btn.addEventListener('click', ()=>apply(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'));
})();
</script>
</body>
</html>`;

fs.writeFileSync(path.join(root,'A-设计系统-v2.html'), html, 'utf8');
console.log(JSON.stringify({out:path.join(root,'A-设计系统-v2.html'), bytes:Buffer.byteLength(html), pages:pages.length}, null, 2));
