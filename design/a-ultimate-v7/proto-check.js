
(function(){
  const $ = (s, r=document) => r.querySelector(s);
  const $$ = (s, r=document) => Array.from(r.querySelectorAll(s));
  const ico = (n, cls='ico') => `<svg class="${cls}"><use href="#i-${n}"/></svg>`;
  const ZH_MAP = new Map(Object.entries({
    'ACTIVE SESSIONS':'活动会话','BUFFERED FRAMES':'缓冲帧','OPEN INCIDENTS':'待处理异常','UPTIME':'运行时长',
    'RX RATE':'接收速率','TX RATE':'发送速率','CRC / PARITY':'CRC / 校验','LINK':'链路','MEM':'内存','BUFFER':'缓冲','RETAINED':'保留',
    'POLL SUCCESS':'轮询成功率','RTT':'往返时延','POINTS':'点位','EXCEPTIONS':'异常','REGISTERS':'寄存器',
    'MSG / MIN':'消息/分钟','TOPICS':'主题','QOS BACKLOG':'QoS 积压','RECONNECT':'重连','CLIENTS':'客户端',
    'ACCEPTED':'已接入','REFUSED':'已拒绝','QUEUE':'队列','ENDPOINTS':'端点','LOSS':'丢包','ALERTS':'告警','REFRESH':'刷新',
    'INTERFACES':'接口','REACHABLE':'可达','FAILED':'失败','TOOLS':'工具','INPUT':'输入','OUTPUT':'输出','WRITE':'写盘',
    'RULES':'规则','RUN TODAY':'今日运行','LOOP GUARD':'循环保护','RUNS':'运行次数','SUCCESS':'成功率','AVG TIME':'平均耗时','TIMEOUT':'超时',
    'HEALTH':'健康','NEXT':'下一步','SAFE':'安全','POLICY':'策略','SESSION':'会话','STATIC':'静态',
    'OPEN':'已打开','RUN':'运行中','PAUSE':'已暂停','OFF':'关闭','IDLE':'空闲','LIVE':'实时','OK':'正常','FAIL':'失败','ACTIVE':'活动',
    'SYS':'系统','RX':'接收','TX':'发送','IN':'接收','OUT':'发送','ERR':'错误','WARN':'预警','BUF':'缓冲',
    'LOCAL':'本机','LOCAL PROCESS':'本机进程','LOCAL DIAG':'本机诊断','TCP CLIENT':'TCP 客户端','TCP SERVER':'TCP 服务端',
    'RTU MASTER':'RTU 主站','REGISTER MONITOR':'寄存器监视','UDP SOCKET':'UDP 套接字','MQTT BROKER':'MQTT 服务端','SERIAL':'串口',
    'STDOUT':'标准输出','NO ACTIVE OBJECT':'无活动对象','FAIL 1':'失败 1','REFUSED 1':'已拒绝 1','LOSS 0':'丢包 0',
    'RETAINED 8':'保留 8','TODAY 6':'今日 6','TODAY 42':'今日 42','TODAY 18':'今日 18','LAST 4':'最近 4 条','LAST 5':'最近 5 条',
    'COM3':'COM3','UNIT 1':'单元 1','3 RUN':'3 项运行','P50 / P95':'P50 / P95','P95':'P95','CRC':'CRC','HEX':'HEX','TLS':'TLS',
    'MQTT / TLS':'MQTT / TLS','DNS':'DNS','JSON / CSV':'JSON / CSV','ABCD / UINT16':'ABCD / UINT16','UINT16 / ABCD':'UINT16 / ABCD',
    'RTU MASTER':'RTU 主站','TODAY 42':'今日 42','LAST 60 s':'最近 60 秒',
    '15 MODULES':'15 个模块','3 LIVE':'3 路实时','COM3 · READY':'COM3 · 就绪','UNIT 1 · LIVE':'单元 1 · 实时',
    '10 pts · 1 Hz':'10 个点位 · 1 Hz','connected':'已连接','ready':'就绪','bound · 0 loss':'已绑定 · 0 丢包',
    '5 RUN · 1 pause':'5 运行 · 1 暂停','184k · LIVE':'184k · 实时','1 pause':'1 暂停','4 ENTRIES':'4 个入口',
    'FAULTEVIDENCE':'故障证据','TOTAL':'总量','CURRENT':'当前值','TREND':'趋势','DRAIN':'排空',
    'CONNECTED':'已连接','KEEPALIVE':'保活','NAGLE':'Nagle 算法','LAST ERROR':'最近错误','NONE':'无','ON':'开',
    'FAILURES':'失败次数','MANUAL':'手动','refused':'已拒绝','retained':'保留','malformed':'格式错误',
    'Client ID':'客户端 ID','CLIENT ID':'客户端 ID','Keepalive':'保活间隔','Clean session':'清理会话',
    '↓ RX':'↓ 接收','↑ TX':'↑ 发送','RX / TX':'接收 / 发送',
    '3 TOPICS':'3 个主题','3 CONNECTED':'3 台已连接','4 CONNECTED':'4 台已连接','4 INTERFACES':'4 个接口',
    '6 ENDPOINTS':'6 个端点','6 TOOLS':'6 个工具','2 ALERTS':'2 条告警','6 RULES · 5 RUN':'6 条规则 · 5 运行',
    '5 RUN':'5 运行','EX 02 · 已记录':'异常 02 · 已记录','COM3 · SERIAL · LOCAL':'COM3 · 串口 · 本机',
    'FAULTEVIDENCE · EX 02':'故障证据 · 异常 02','Transaction':'事务','Unit':'单元','Function':'功能码','Exception':'异常',
    'MBAP · 7 B':'MBAP 头 · 7 B','PDU · 2 B':'PDU 数据 · 2 B','MBAP + PDU · 12 B':'MBAP 头 + PDU · 12 B','EXCEPTION':'异常响应',
    '0x83 · EXCEPTION':'0x83 · 异常响应','过滤条件 · EX 02':'过滤条件 · 异常 02'
  }));
  const ZH_PATTERNS = [
    [/^LAST (\d+)$/,'最近 $1 条'],[/^TODAY (\d+)$/,'今日 $1'],[/^UNIT (\d+)$/,'单元 $1'],
    [/^LINK (\d+)$/,'链路 $1'],[/^(\d+) MODULES$/,'$1 个模块'],[/^(\d+) LIVE$/,'$1 路实时'],
    [/^(\d+) ENTRIES$/,'$1 个入口'],[/^(\d+) sessions · LOCAL$/,'$1 个会话 · 本机'],
    [/^(\d+) TOPICS$/,'$1 个主题'],[/^(\d+) CONNECTED$/,'$1 台已连接'],[/^(\d+) INTERFACES$/,'$1 个接口'],
    [/^(\d+) ENDPOINTS$/,'$1 个端点'],[/^(\d+) TOOLS$/,'$1 个工具'],[/^(\d+) ALERTS$/,'$1 条告警'],
    [/^(\d+) RULES · (\d+) RUN$/,'$1 条规则 · $2 运行'],[/^(\d+) msg \/ min$/,'$1 条/分钟'],
    [/^(\d+) clients? · (\d+) refused$/,'$1 个客户端 · $2 个拒绝'],
    [/^(.+) · UNIT (\d+)$/,'$1 · 单元 $2'],[/^EX (\d{2}) · (.+)$/,'异常 $1 · $2'],
    [/^(.+) · EX (\d{2})$/,'$1 · 异常 $2'],[/^from (.+)$/,'来自 $1'],[/^(.+) · malformed$/,'$1 · 格式错误'],[/^(.+) · EXCEPTION$/,'$1 · 异常响应'],
    [/^min (\d+) \/ max (\d+)$/,'最小 $1 / 最大 $2'],[/^LAST (.+)$/,'最近 $1'],
    [/^LOCAL · (.+)$/,'本机 · $1'],[/^UNIT (\d+) · LIVE$/,'单元 $1 · 实时'],
    [/^(\d+) pts · (.+)$/,'$1 个点位 · $2'],[/^(\d+) RUN · (.+)$/,'$1 运行 · $2'],
    [/^last (.+)$/,'最近 $1'],[/^EX (\d{2})$/,'异常 $1'],[/^MEM (\d+)%$/,'内存 $1%'],[/^(\d+) clients?$/,'$1 个客户端'],
    [/^(\d+) refused$/,'$1 个拒绝'],[/^(\d+) tools?$/,'$1 个工具'],[/^(\d+) rules?$/,'$1 条规则'],
    [/^(\d+) points?$/,'$1 个点位'],[/^(\d+) sessions?$/,'$1 个会话'],[/^(\d+) entries?$/,'$1 个入口'],
    [/^(\d+) targets?$/,'$1 个目标'],[/^RX ([\d,]+) · TX ([\d,]+)$/,'接收 $1 · 发送 $2'],
    [/^RX ([\d,]+) · LOSS (\d+)$/,'接收 $1 · 丢包 $2'],[/^RX ([\d,]+)$/,'接收 $1'],[/^TX ([\d,]+)$/,'发送 $1'],
    [/^ERR ([\d,]+)$/,'错误 $1'],[/^BUF ([\d,]+)$/,'缓冲 $1']
  ];
  function zhText(value){
    const t = String(value).trim();
    if(!t) return value;
    let out = ZH_MAP.get(t);
    if(out) return value.replace(t, out);
    for(const [re,rep] of ZH_PATTERNS){
      if(re.test(t)) return value.replace(t, t.replace(re,rep));
    }
    return value;
  }
  function localizeUI(root=document.body){
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node){
        const p = node.parentElement;
        if(!p || ['SCRIPT','STYLE','PRE','CODE','SVG','KBD'].includes(p.tagName)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    const nodes = [];
    while(walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(node=>{
      const next = zhText(node.nodeValue);
      if(next !== node.nodeValue) node.nodeValue = next;
    });
  }

  const card = (title, right, body, cls='') => `<section class="card ${cls}"><div class="card-h"><span class="card-title">${title}</span><span class="right">${right}</span></div>${body}</section>`;
  const cardB = (inner) => `<div class="card-b">${inner}</div>`;
  function txConsole(value, mode='HEX', target='帧', preset='A'){
    const safe = String(value).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    return `<div class="tx-console">
      <div class="tx-tools">
        <div class="tx-seg"><button class="on" type="button" data-tx-fmt="HEX">HEX</button><button type="button" data-tx-fmt="STR">文本</button><button type="button" data-tx-fmt="DUAL">双栏</button></div>
        <span class="tx-opt">编码 <b>UTF-8</b></span><span class="tx-opt">行尾 <b>${mode==='JSON'?'无':'CRLF'}</b></span><span class="tx-opt">校验 <b>无</b></span>
        <span class="tx-spacer"></span>
        <button class="tx-chip" type="button" data-tx-timer>定时 关</button>
        <button class="tx-chip" type="button" data-tx-seq>序列 3</button>
        <button class="tx-chip" type="button" data-tx-preset>预设 ${preset}</button>
      </div>
      <div class="tx-inputrow"><span class="tx-mode">${mode}</span><div class="tx-input" contenteditable="true" spellcheck="false">${safe}</div><button class="btn" type="button" data-toast="已复制待发送内容">复制</button><button class="btn primary" type="button" data-toast="已发送${target}">${ico('bolt')}发送</button></div>
    </div>`;
  }
  const TX_TARGETS = {modbus_rtu_lab:'RTU 帧',modbus_tcp_lab:'Modbus TCP 帧',mqtt_client:'MQTT 消息',tcp_client:'TCP 帧',tcp_server:'广播帧',udp_lab:'UDP 数据报'};
  function enhanceComposers(){
    $$('.composer').forEach(el=>{
      const mode = (el.querySelector('.mode')?.textContent || 'HEX').trim();
      const value = (el.querySelector('.input')?.textContent || '').trim();
      const holder = document.createElement('div');
      holder.innerHTML = txConsole(value, mode, TX_TARGETS[currentPage] || '帧', 'A');
      el.replaceWith(holder.firstElementChild);
    });
  }
  const metric = (k, v, s, cls='') => `<div class="metric ${cls}"><div class="k">${k}</div><div class="v">${v}</div><div class="s">${s}</div></div>`;
  const field = (label, value, hint='') => `<div class="field"><label>${label}${hint ? `<span class="hint">${hint}</span>` : ''}</label><div class="input">${value}</div></div>`;
  const select = (label, value) => `<div class="field"><label>${label}</label><div class="select">${value}${ico('chev','ico chev')}</div></div>`;
  const formFoot = (note, buttons) => `<div class="form-foot"><span class="note">${note}</span>${buttons}</div>`;
  const table = (heads, rows) => `<table><thead><tr>${heads.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>/^\s*<tr[\s>]/.test(r) ? r : `<tr>${r}</tr>`).join('')}</tbody></table>`;
  const events = (items) => `<div class="events">${items.map(([t,d,c=''])=>`<div class="ev ${c}"><span class="t">${t}</span><span class="d"></span><span class="tx">${d}</span></div>`).join('')}</div>`;
  const stream = (items) => `<div class="stream">${items.map(([t,d,m,c=''])=>`<div class="stream-line ${c}"><span class="t">${t}</span><span class="d">${d}</span><span class="m">${m}</span></div>`).join('')}</div>`;
  const kv = (items) => `<div class="link-grid">${items.map(([k,v,c=''])=>`<span class="k">${k}</span><span class="v ${c}">${v}</span>`).join('')}</div>`;
  const eventsCard = (title, right, items) => card(title, right, `<div class="card-b" style="padding-top:4px;padding-bottom:3px">${events(items)}</div>`);
  const footer = (left, middle, right) => `<div class="page-footer"><span>${left}</span><span class="spacer"></span>${middle}<span>${right}</span></div>`;

  const PAGES = {
    dashboard: {
      nav:'工作台总览', group:'工作台', area:'总览', title:'工作台总览', subtitle:'把会话、链路健康、长运行状态与最近证据放在同一个入口；先看对象，再决定进入哪个工作面。',
      session:'默认工作区 · 仅本机', status:'本地 · 3 会话', addr:'workspace / default', rtt:'LOCAL',
      tone:'', primary:'新建会话', primaryIcon:'play', secondary:'工作区设置',
      tabs:['总览','最近会话','运行健康'],
      render: pageDashboard,
      state:{
        empty:{title:'工作区还没有会话',lead:'先连接一个设备，或从最近模板开始。所有会话默认只在本机；不登录、不上传，关闭后可选择清除。',primary:'新建会话',secondary:'从模板开始',note:'临时会话不写云端；导出时才生成文件。'},
        waiting:{title:'正在等待工作区响应',lead:'工作区正在读取配置索引，当前阻塞在本地磁盘 I/O，不是网络问题；可以取消，也可以保留现场重试。',endpoint:'workspace / default · index.db',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会丢会话；索引会在下次打开时重建。'},
        processing:{title:'正在恢复工作区',lead:'会话元信息已读取，正在重建索引与最近事件；可以继续浏览，不会阻塞其他工作面。',progress:'62% · 860 / 1,284',stages:[['读取工作区清单','18 个文件','done'],['校验会话索引','3 个会话','done'],['重建最近事件','860 / 1,284','now'],['绑定数据保留区','50,000 帧','']]},
        fault:{title:'工作区索引被占用',code:'WORKSPACE_LOCK',lead:'另一个本机进程持有 workspace/index.lock。会话数据没有损坏；当前只能只读打开，不能写入新索引。',owner:'local-workspace',boundary:'本地文件锁',evidence:'index.lock · PID 3141 · 0 B',last:'14:28:06.442 · 上次正常关闭',raw:'lock: workspace/index.lock · owner pid 3141',recovery:'关闭占用进程或只读打开'}
      }
    },
    serial_studio: {
      nav:'串口工作台', group:'传输链路', area:'传输链路', title:'串口工作台', subtitle:'串口参数、收发终端与帧统计保持同一会话；长跑时只增长计数，不堆积历史 DOM。',
      session:'COM3 · 9600 8N1', status:'COM3 已打开', addr:'9600 8N1 · 无流控', rtt:'RX 18,240',
      tone:'', primary:'打开串口', primaryIcon:'serial', secondary:'扫描串口',
      tabs:['连接','收发终端','帧与统计'],
      render: pageSerial,
      state:{
        empty:{title:'还没有打开串口',lead:'选择一个端口或从模板恢复。串口只在本机打开；关闭工作区不会自动删除历史配置。',primary:'扫描串口',secondary:'从模板开始',note:'不显示虚构的在线设备；先枚举本机端口。'},
        waiting:{title:'正在等待串口响应',lead:'请求已写入 COM3，但当前没有收到从站字节。阻塞在外部设备，不是本地计算；可以取消或重试。',endpoint:'COM3 · 9600 8N1 · UNIT 1',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会丢帧；原始请求与超时证据保留。'},
        processing:{title:'正在解析串口帧',lead:'原始字节已保留，正在按 8N1 与帧边界解析；可以继续浏览或切走，不会阻塞串口读取。',progress:'62% · 860 / 1,284',stages:[['读取原始字节','1,284 帧','done'],['校验帧边界','12 异常帧','done'],['解析 ASCII / HEX','UTC+8','now'],['生成检索索引','地址 / 时间','']]},
        fault:{title:'串口被系统占用',code:'SERIAL_PORT_BUSY',lead:'COM3 已被其他进程打开，当前会话无法独占端口。历史帧仍在；不要通过重复重连掩盖资源冲突。',owner:'local-os',boundary:'系统串口资源',evidence:'COM3 · PID 3141 · 设备管理器可见',last:'14:30:08.104 · 上次正常收发',raw:'PORT COM3 · ACCESS_DENIED · PID 3141',recovery:'释放端口或切换 COM4'}
      }
    },
    modbus_rtu_lab: {
      nav:'Modbus RTU 调试台', group:'协议调试', area:'协议调试', title:'Modbus RTU 调试台', subtitle:'从站、请求、CRC 与事务时序在同一上下文；串口帧和寄存器快照共用一条事实链。',
      session:'COM3 · UNIT 1', status:'从站 1 在线', addr:'9600 8N1 · CRC OK', rtt:'RTT 18 ms',
      tone:'', primary:'发送请求', primaryIcon:'bolt', secondary:'读取配置',
      tabs:['请求','帧 / CRC','事务时序'],
      render: pageModbusRtu,
      state:{
        empty:{title:'还没有 RTU 从站',lead:'打开串口并指定从站 ID，或从模板恢复上次的 9600 8N1 配置。没有活动从站时不显示虚构寄存器。',primary:'打开串口',secondary:'从模板开始',note:'从站地址与波特率必须来自真实配置。'},
        waiting:{title:'正在等待 RTU 从站',lead:'请求帧已写入 COM3，尚未收到完整响应。当前阻塞在从站或串口链路；可以取消或保留现场重试。',endpoint:'COM3 · UNIT 1 · 9600 8N1',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会丢帧；CRC 错误与超时证据都会保留。'},
        processing:{title:'正在校验 RTU 帧',lead:'原始字节已保留，正在校验地址、功能码、字节数与 CRC；可以继续浏览或切走。',progress:'62% · 860 / 1,284',stages:[['读取原始字节','1,284 帧','done'],['校验地址与功能码','UNIT 1 / FC 03','done'],['计算 CRC16','1,284 帧','now'],['解码寄存器','ABCD / UINT16','']]},
        fault:{title:'RTU CRC 校验失败',code:'RTU_CRC_MISMATCH',lead:'响应帧的 CRC16 与本地计算不一致。链路收到过字节，但帧完整性不成立；问题在串口物理层或从站实现。',owner:'serial-link',boundary:'帧完整性',evidence:'响应 6 B · CRC 0x7A31 ≠ 0x4C2E',last:'14:31:54.208 · 40002 = 255',raw:'01 03 02 00 FF 7A 31',recovery:'检查波特率、校验位与从站 ID'}
      }
    },
    modbus_tcp_lab: {
      nav:'Modbus TCP 调试台', group:'协议调试', area:'协议调试', title:'Modbus TCP 调试台', subtitle:'请求组包、链路发送、解析与寄存器监视共用同一会话上下文；原始字节始终作为唯一事实源保留。',
      session:'TCP-C-01 · UNIT 1', status:'已连接', addr:'192.168.1.10:502', rtt:'RTT 12 ms',
      tone:'', primary:'发送请求', primaryIcon:'bolt', secondary:'断开',
      tabs:['请求配置','预览与解析','回放与导出'],
      render: pageModbusTcp,
      state:{
        empty:{title:'还没有活动会话',lead:'连接一个设备，或从最近模板开始。会话默认只留在本机；不登录、不上传，关闭后可选择清除。',primary:'新建 TCP 会话',secondary:'从模板开始',note:'没有活动会话时不显示示例寄存器。'},
        waiting:{title:'正在等待设备响应',lead:'请求 #132 已发出，尚未收到 TCP 响应。当前阻塞在设备/链路，不是本地计算；可以取消，也可以保留现场重试。',endpoint:'192.168.1.10:502 · 事务 0x0006',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会丢帧；原始请求与超时证据保留。'},
        processing:{title:'正在解析 1,284 帧',lead:'原始字节已保留，解析在后台进行；可以继续浏览、发送或切走，不会阻塞主链路。',progress:'62% · 860 / 1,284',stages:[['读取原始字节','1,284 帧 · 2.4 MB','done'],['校验长度与事务','12 异常帧','done'],['解码寄存器','UINT16 / ABCD','now'],['生成检索索引','地址 / 事务 / 时间','']]},
        fault:{title:'非法数据地址',code:'MODBUS_EX_02',lead:'从站返回异常码 02：请求的起始地址或数量超出设备映射。链路仍在线，问题在从站数据模型，不在 TCP 连接。',owner:'remote-device',boundary:'远端拒绝',evidence:'原始帧 9 B · #E-0412',last:'14:32:08.570 · 40002 = 255 · 12 B',raw:'00 04 00 00 00 03 01 83 02',recovery:'调整地址并重试，不要用重连掩盖远端拒绝'}
      }
    },
    mqtt_client: {
      nav:'MQTT 客户端', group:'传输链路', area:'传输链路', title:'MQTT 客户端', subtitle:'Broker 连接、订阅与消息流保持一致；QoS、重连和离线积压可被解释，不藏在日志里。',
      session:'MQTT-C-01 · broker.local', status:'已连接', addr:'broker.local:8883', rtt:'TLS 1.3 · QoS 1',
      tone:'', primary:'连接 Broker', primaryIcon:'wifi', secondary:'断开',
      tabs:['连接 / 订阅','消息流','发布'],
      render: pageMqttClient,
      state:{
        empty:{title:'还没有 Broker 连接',lead:'输入 Broker 地址或恢复本机模板。连接参数默认只留在本机；凭据永不进入临时交接包。',primary:'连接 Broker',secondary:'从模板开始',note:'TLS 证书验证默认开启；不连接时不显示虚构消息。'},
        waiting:{title:'正在等待 Broker 握手',lead:'TCP 已建立，但 MQTT CONNACK 尚未返回。当前阻塞在 TLS 或 Broker；可以取消，也可以仅重试一次。',endpoint:'mqtts://broker.local:8883',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会丢订阅配置；握手证据保留。'},
        processing:{title:'正在重放离线消息',lead:'离线积压正在按 QoS 1 重新投递；可以继续浏览其他主题，不会阻塞当前连接。',progress:'62% · 860 / 1,284',stages:[['读取离线队列','1,284 条','done'],['校验主题与 QoS','3 个订阅','done'],['投递消息','QoS 1 · 860 / 1,284','now'],['更新保留索引','主题树','']]},
        fault:{title:'TLS 证书已过期',code:'MQTT_TLS_CERT_EXPIRED',lead:'Broker 的服务器证书已过期，连接被本地 TLS 栈拒绝。消息尚未发出；不要通过关闭验证来绕过。',owner:'broker/tls',boundary:'证书验证',evidence:'cert #E-021 · notAfter 2026-11-27',last:'14:30:11.020 · TLS 1.3 握手成功',raw:'TLS alert 45 · certificate_expired',recovery:'更新 CA 或 Broker 证书后重试'}
      }
    },
    mqtt_server: {
      nav:'MQTT 服务端', group:'传输链路', area:'传输链路', title:'MQTT 服务端', subtitle:'监听器、客户端、主题树与保留消息同屏；长连接与慢客户端要有明确的背压提示。',
      session:'MQTT-S-01 · 0.0.0.0:1883', status:'监听中', addr:'0.0.0.0:1883', rtt:'3 clients · 0 refused',
      tone:'', primary:'启动监听', primaryIcon:'server', secondary:'停止监听',
      tabs:['监听器','客户端','主题树'],
      render: pageMqttServer,
      state:{
        empty:{title:'监听器还没有启动',lead:'设置绑定地址与最大客户端数后启动。没有监听器时不显示虚构客户端或保留消息。',primary:'启动监听',secondary:'加载配置',note:'只绑定需要的网卡；默认不暴露到公网。'},
        waiting:{title:'正在等待客户端接入',lead:'监听器已绑定，当前没有新的 CONNECT。等待不是故障；可以保持监听或收起面板。',endpoint:'0.0.0.0:1883 · 3 clients',last:'14:32:18.220',elapsed:'2.4 s',timeout:'无超时 · 常驻',policy:'停止监听不会断开已导出的会话证据。'},
        processing:{title:'正在处理慢客户端积压',lead:'3 个客户端的发送队列超过阈值，服务端正在批量合并；新消息仍会保留，不会静默丢弃。',progress:'62% · 860 / 1,284',stages:[['扫描客户端队列','3 clients','done'],['合并小包','QoS 0 / QoS 1','done'],['写入保留消息','860 / 1,284','now'],['更新主题树','主题索引','']]},
        fault:{title:'监听端口被占用',code:'MQTT_BIND_EADDRINUSE',lead:'1883 端口已被另一个进程绑定，监听器没有启动。现有客户端连接未受影响；不要反复点击启动。',owner:'local-os',boundary:'端口资源',evidence:'0.0.0.0:1883 · PID 8820',last:'14:30:09.001 · 上次正常监听',raw:'bind(0.0.0.0:1883) · EADDRINUSE',recovery:'停止占用进程或改绑 1884'}
      }
    },
    tcp_client: {
      nav:'TCP 客户端', group:'传输链路', area:'传输链路', title:'TCP 客户端', subtitle:'连接、收发与预设共用同一会话；接收流只保留可检索窗口，历史证据不丢。',
      session:'TCP-C-02', status:'已连接', addr:'192.168.1.10:9000', rtt:'RTT 8 ms',
      tone:'', primary:'连接', primaryIcon:'globe', secondary:'断开',
      tabs:['连接','收发','预设'],
      render: pageTcpClient,
      state:{
        empty:{title:'还没有 TCP 会话',lead:'输入远端地址或选择一个本机预设。会话不会自动重连；需要时由你显式恢复。',primary:'连接',secondary:'从预设选择',note:'连接失败不会写云端日志；诊断只留本机。'},
        waiting:{title:'正在等待远端接受连接',lead:'TCP 握手已发起，远端尚未接受。当前阻塞在远端主机或网络；可以取消或仅重试一次。',endpoint:'192.168.1.10:9000',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会丢发送队列；连接证据保留。'},
        processing:{title:'正在接收大批量数据',lead:'接收流正在按 16 ms 合帧写入视图；原始字节先落保留区，视图不阻塞链路。',progress:'62% · 860 / 1,284',stages:[['读取 socket','1,284 帧','done'],['校验帧边界','12 异常帧','done'],['追加虚拟表','860 / 1,284','now'],['更新会话计数','RX / TX','']]},
        fault:{title:'远端拒绝连接',code:'TCP_CONN_REFUSED',lead:'远端主机在线，但目标端口没有接受连接。问题在远端服务，不是本机网络；不要用不断重连掩盖。',owner:'remote-host',boundary:'远端拒绝',evidence:'SYN → RST · 192.168.1.10:9000',last:'14:31:09.420 · 上次连接成功',raw:'connect() · ECONNREFUSED · 8 ms',recovery:'确认远端服务已启动或改用正确端口'}
      }
    },
    tcp_server: {
      nav:'TCP 服务端', group:'传输链路', area:'传输链路', title:'TCP 服务端', subtitle:'监听器、连接表与广播发送同一屏；连接数和拒绝数必须可解释。',
      session:'TCP-S-01 · 0.0.0.0:9000', status:'监听中', addr:'0.0.0.0:9000', rtt:'4 clients · 1 refused',
      tone:'', primary:'启动监听', primaryIcon:'server', secondary:'停止监听',
      tabs:['监听器','客户端','广播'],
      render: pageTcpServer,
      state:{
        empty:{title:'还没有 TCP 监听器',lead:'绑定一个本机端口后启动。没有监听器时不显示虚构客户端。',primary:'启动监听',secondary:'加载配置',note:'默认仅绑定本机网卡；公网暴露需要显式确认。'},
        waiting:{title:'正在等待客户端接入',lead:'监听器已就绪，当前没有新的连接。等待是正常状态，可以保持或收起面板。',endpoint:'0.0.0.0:9000 · 4 clients',last:'14:32:18.220',elapsed:'2.4 s',timeout:'无超时 · 常驻',policy:'停止监听不会删除已归档的会话证据。'},
        processing:{title:'正在合并广播队列',lead:'多个客户端发送队列正在合并，广播会保留每个连接的成功/失败结果。',progress:'62% · 860 / 1,284',stages:[['扫描客户端','4 clients','done'],['合并广播包','QoS n/a','done'],['写入发送队列','860 / 1,284','now'],['更新拒绝计数','REFUSED 1','']]},
        fault:{title:'监听端口被占用',code:'TCP_BIND_EADDRINUSE',lead:'9000 端口已被其他进程绑定，监听器未启动。已有客户端连接不影响；不要重复点击启动。',owner:'local-os',boundary:'端口资源',evidence:'0.0.0.0:9000 · PID 6712',last:'14:30:09.001 · 上次正常监听',raw:'bind(0.0.0.0:9000) · EADDRINUSE',recovery:'终止占用进程或改绑 9001'}
      }
    },
    udp_lab: {
      nav:'UDP 工作台', group:'传输链路', area:'传输链路', title:'UDP 工作台', subtitle:'数据报没有连接状态，必须把绑定、远端、丢包和最近端点讲清楚。',
      session:'UDP-502 · 0.0.0.0:502', status:'已绑定', addr:'0.0.0.0:502', rtt:'RX 6,204 · LOSS 0',
      tone:'', primary:'绑定端口', primaryIcon:'wifi', secondary:'解除绑定',
      tabs:['绑定','数据报','发送'],
      render: pageUdp,
      state:{
        empty:{title:'还没有 UDP 绑定',lead:'绑定一个本机端口或从模板恢复。数据报无连接状态，先确认端口没有被占用。',primary:'绑定端口',secondary:'从模板开始',note:'没有绑定时不显示虚构远端。'},
        waiting:{title:'正在等待数据报',lead:'端口已绑定，当前没有新的数据报。UDP 没有连接确认；等待是正常状态。',endpoint:'0.0.0.0:502 · bound',last:'14:32:18.220',elapsed:'2.4 s',timeout:'无超时 · 监听中',policy:'解除绑定不会删除已归档的原始数据报。'},
        processing:{title:'正在解析数据报批次',lead:'接收队列正在按来源地址排序；原始 datagram 已保留，视图与解析不会阻塞 socket。',progress:'62% · 860 / 1,284',stages:[['读取 datagram','1,284 个','done'],['按来源分组','6 个端点','done'],['解析载荷','860 / 1,284','now'],['更新丢包统计','LOSS 0','']]},
        fault:{title:'UDP 端口被占用',code:'UDP_BIND_EADDRINUSE',lead:'502 端口已被其他进程绑定，当前监听没有启动。已归档的数据报仍可查看。',owner:'local-os',boundary:'端口资源',evidence:'0.0.0.0:502 · PID 4410',last:'14:30:09.001 · 上次正常绑定',raw:'bind(0.0.0.0:502) · EADDRINUSE',recovery:'终止占用进程或改绑 503'}
      }
    },
    packet_inspector: {
      nav:'报文分析台', group:'共享能力', area:'共享能力', title:'报文分析台', subtitle:'全页深检视与底部摘要共用同一保留区；视图暂停不暂停采集，原始字节永远是多事实源。',
      session:'GLOBAL STREAM · 184,320 帧', status:'LIVE', addr:'保留 50,000 · 24h / 500MB', rtt:'渲染 8 行',
      tone:'', primary:'暂停视图', primaryIcon:'pause', secondary:'导出 JSONL',
      tabs:['分析','构建视图','重放'],
      render: pagePacketInspector,
      state:{
        empty:{title:'分析台还没有帧',lead:'连接一个会话或从保留区选择归档。没有数据时不显示示例报文；可以先打开空视图说明。',primary:'选择一个会话',secondary:'打开归档',note:'原始证据仍在保留区，空视图不会删除任何帧。'},
        waiting:{title:'正在读取保留区',lead:'请求向更早的 5,000 条加载证据；当前阻塞在本地磁盘 I/O，不是网络。可以取消或重试。',endpoint:'retention/2026-11-28/segment-03',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会删除已写入的分块；视图位置保持。'},
        processing:{title:'正在构建检索索引',lead:'原始帧已经保留，正在生成地址/事务/时间索引；可以继续浏览已有结果。',progress:'62% · 860 / 1,284',stages:[['读取分块','1,284 帧','done'],['校验长度','12 异常帧','done'],['建立地址索引','860 / 1,284','now'],['合并过滤代理','视口 8 行','']]},
        fault:{title:'保留区读取失败',code:'BUFFER_READ_FAILED',lead:'证据分块校验失败，当前只读快照仍可查看；不要做新的导出，先修复文件完整性。',owner:'local-buffer',boundary:'证据落盘',evidence:'segment-03 · checksum mismatch',last:'14:31:40.008 · 上次成功读取 5,000 条',raw:'read(segment-03) · SHA256 mismatch',recovery:'重试读取或切换只读快照'}
      }
    },
    register_monitor: {
      nav:'寄存器监视', group:'协议调试', area:'共享能力', title:'寄存器监视', subtitle:'点位、值、趋势与阈值同屏；高频刷新只更新数字，不重建整表。',
      session:'TCP-C-01 · UNIT 1', status:'轮询 1,000 ms', addr:'10 个点位 · ABCD', rtt:'RTT 12 ms',
      tone:'', primary:'开始轮询', primaryIcon:'chip', secondary:'导入点位',
      tabs:['寄存器','趋势','阈值'],
      render: pageRegisterMonitor,
      state:{
        empty:{title:'还没有监控会话',lead:'从活动会话导入点位，或从模板创建一组地址。没有点位不显示虚构值。',primary:'导入点位',secondary:'从模板开始',note:'点位配置只保存在本机工作区。'},
        waiting:{title:'正在等待寄存器响应',lead:'轮询请求已发出，尚未收到从站返回；当前阻塞在外部链路，可以取消或保留现场重试。',endpoint:'TCP-C-01 · 40001 × 10',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会丢上一次快照；异常证据保留。'},
        processing:{title:'正在刷新 10 个点位',lead:'新值已到，正在按字节序解码并计算趋势；表格只更新可见行。',progress:'62% · 860 / 1,284',stages:[['读取新帧','10 个点位','done'],['校验地址映射','UNIT 1','done'],['解码字节序','860 / 1,284','now'],['更新趋势缓存','最近 60 s','']]},
        fault:{title:'寄存器地址越界',code:'MODBUS_EX_02',lead:'从站返回非法数据地址，当前轮询点位超出设备映射；已保留上次正常快照。',owner:'remote-device',boundary:'地址映射',evidence:'40001 × 10 · UNIT 1 · #E-0412',last:'14:32:08.570 · 40002 = 255',raw:'00 04 00 00 00 03 01 83 02',recovery:'调整起始地址或减少数量后重试'}
      }
    },
    automation_rules: {
      nav:'自动化规则', group:'自动化', area:'自动化', title:'自动化规则', subtitle:'规则、触发、动作与运行证据同屏；自动执行必须有冷却、边界和可撤销记录。',
      session:'RULE-ENGINE · 6 规则', status:'5 运行 / 6 规则', addr:'· 1 暂停', rtt:'今日 42 次',
      tone:'warn', primary:'启用规则', primaryIcon:'sliders', secondary:'新建规则',
      tabs:['规则','运行记录','安全'],
      render: pageAutomation,
      state:{
        empty:{title:'还没有自动化规则',lead:'从模板新建一条规则，或导入本机配置。空规则集不会自动执行任何动作。',primary:'新建规则',secondary:'从模板开始',note:'规则只在本机运行；不会默认向公网发消息。'},
        waiting:{title:'规则正在等待条件',lead:'规则 #R-03 已启用，当前在等待温度 > 80 °C 的触发条件；这是正常等待，不是卡住。',endpoint:'rule #R-03 · cooldown 10 s',last:'14:32:18.220',elapsed:'2.4 s',timeout:'无超时 · 等条件',policy:'禁用规则不会删除历史运行证据；可随时恢复。'},
        processing:{title:'正在执行规则动作',lead:'规则已命中，正在串行执行 3 个动作；失败会停止后续动作并记录证据。',progress:'62% · 860 / 1,284',stages:[['检查触发条件','温度 82 °C','done'],['执行动作 1/3','写寄存器','done'],['执行动作 2/3','等待 2/3','now'],['写入运行证据','run #R-031','']]},
        fault:{title:'规则触发被循环保护拦截',code:'RULE_LOOP_GUARD',lead:'同一规则在 10 秒内触发 12 次，已被冷却保护拦截；没有继续执行写动作。',owner:'rule-engine',boundary:'防抖 / 冷却',evidence:'rule #R-03 · 12 triggers / 10 s',last:'14:31:58.220 · 上次正常执行',raw:'guard(rule=R-03) · cooldown 10s',recovery:'增加冷却时间或修正触发条件'}
      }
    },
    script_console: {
      nav:'脚本控制台', group:'自动化', area:'自动化', title:'脚本控制台', subtitle:'脚本源码、运行参数、输出与环境边界同屏；超时、失败和取消都要有明确证据。',
      session:'SCRIPT-01 · Python 3.13', status:'就绪', addr:'Python 3.13 · 本机', rtt:'无沙箱外联',
      tone:'', primary:'运行脚本', primaryIcon:'terminal', secondary:'打开脚本',
      tabs:['脚本','环境','输出'],
      render: pageScript,
      state:{
        empty:{title:'还没有脚本',lead:'新建一个本机脚本或打开工作区中的 .py 文件。空编辑器不会自动执行任何代码。',primary:'新建脚本',secondary:'打开文件',note:'默认不联网；网络能力必须显式声明。'},
        waiting:{title:'脚本正在等待外部 I/O',lead:'脚本已启动，当前等待一个本机文件读取；不是死循环。可以取消运行并保留输出。',endpoint:'script run #S-024 · read workspace',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消只终止本次运行，不删除已写出的输出。'},
        processing:{title:'正在执行脚本',lead:'脚本正在本机进程内运行；输出按行追加，UI 不阻塞。',progress:'62% · 860 / 1,284',stages:[['编译源码','run #S-024','done'],['执行主循环','step 860 / 1,284','now'],['刷新输出缓冲','stdout',''],['写入运行证据','run log','']]},
        fault:{title:'脚本执行超时',code:'SCRIPT_TIMEOUT',lead:'脚本运行超过 8 秒上限，已被终止；已写出的 stdout/stderr 保留，未完成动作未回滚。',owner:'local-script',boundary:'超时 8s',evidence:'run #S-024 · stdout 42 行',last:'14:31:44.220 · 上次成功运行',raw:'timeout(run=S-024) · 8.0s',recovery:'减少循环或提高超时上限'}
      }
    },
    data_tools: {
      nav:'数据工具', group:'共享能力', area:'共享能力', title:'数据工具', subtitle:'输入、转换、输出与历史同屏；任何转换都要可逆、可复制、可追溯到原始数据。',
      session:'DATA-01 · 本机', status:'就绪', addr:'只在本机转换', rtt:'6 工具',
      tone:'', primary:'转换', primaryIcon:'book', secondary:'选择文件',
      tabs:['工具','转换','历史'],
      render: pageDataTools,
      state:{
        empty:{title:'还没有输入数据',lead:'粘贴字节串或选择一个本机文件。没有输入时不显示虚构转换结果。',primary:'选择文件',secondary:'粘贴字节',note:'转换只在内存中进行；导出时才落盘。'},
        waiting:{title:'正在等待文件读取',lead:'已选择本机文件，当前等待磁盘返回内容；可以取消，不会删除原文件。',endpoint:'workspace/imports/sample.bin · 2.4 MB',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会修改源文件；已读取分块保留在临时目录。'},
        processing:{title:'正在转换数据',lead:'原始字节已读取，正在做十六进制/字节序转换；输出会保留来源。',progress:'62% · 860 / 1,284',stages:[['读取输入','2.4 MB','done'],['校验编码','HEX / UTF-8','done'],['执行转换','860 / 1,284','now'],['生成输出预览','JSON / CSV','']]},
        fault:{title:'输入不是合法十六进制',code:'DATA_INVALID_HEX',lead:'输入在偏移 0x12 处包含非十六进制字符，当前转换停止；原始输入未被修改。',owner:'local-parser',boundary:'输入格式',evidence:'offset 0x12 · chars “G1”',last:'14:31:58.220 · 上次转换成功',raw:'input[0x12] = "G1"',recovery:'修正字节串或切换为文本模式'}
      }
    },
    network_tools: {
      nav:'网络诊断', group:'共享能力', area:'运维诊断', title:'网络诊断', subtitle:'接口、DNS、连通性与端口探测统一展示；结果只在本机留存，不默认上传。',
      session:'NET-01 · 4 个接口', status:'就绪', addr:'本地接口 4 · DNS 1', rtt:'最近诊断 14:31',
      tone:'', primary:'开始诊断', primaryIcon:'chart', secondary:'刷新接口',
      tabs:['接口','诊断','结果'],
      render: pageNetwork,
      state:{
        empty:{title:'还没有诊断目标',lead:'输入域名或地址，或选择一个本机接口。没有目标时不伪造探测结果。',primary:'开始诊断',secondary:'刷新接口',note:'诊断结果只在本机；不会上传网络拓扑。'},
        waiting:{title:'正在等待 DNS 解析',lead:'查询已发出，当前等待上游 DNS 返回；可以取消，也可以切换到下一个 DNS。',endpoint:'dns.query · broker.local',last:'14:32:18.220',elapsed:'2.4 s',timeout:'8.0 s',policy:'取消不会影响系统网络设置；查询证据保留。'},
        processing:{title:'正在执行连通性探测',lead:'DNS 已返回，正在按顺序执行 TCP 端口探测；结果会逐条出现，不阻塞其他页面。',progress:'62% · 860 / 1,284',stages:[['解析目标','broker.local','done'],['TCP 443 握手','SYN / SYN-ACK','done'],['端口 1883 探测','860 / 1,284','now'],['汇总诊断','RTT / loss','']]},
        fault:{title:'DNS 查询超时',code:'DNS_TIMEOUT',lead:'上游 DNS 在 8 秒内没有返回结果；不是本机网卡故障。可以切换 DNS 或稍后重试。',owner:'remote-dns',boundary:'域名解析',evidence:'query #N-021 · broker.local',last:'14:31:42.220 · 上次解析成功',raw:'dns(query=N-021) · timeout 8s',recovery:'切换 DNS 或稍后重试'}
      }
    }
  };

  function pageDashboard(){
    return {
      main: `
        ${card('工作台健康','LOCAL · 3 会话',cardB(`<div class="metrics">
          ${metric('ACTIVE SESSIONS','3','TCP / Serial / MQTT','accent')}
          ${metric('BUFFERED FRAMES','184,320','保留 50,000 · 24h','')}
          ${metric('OPEN INCIDENTS','1','MODBUS EX 02','warn')}
          ${metric('UPTIME','02:14:36','无重置 · 本机','')}
        </div>`))}
        <div class="subgrid">
          ${card('活跃会话','3 LIVE',cardB(table(
            ['会话','协议','端点','状态'],
            [
              `<tr><td class="mono-cell">TCP-C-01</td><td>Modbus/TCP</td><td class="mono-cell">192.168.1.10:502</td><td><span class="mini-tag ok">已连接</span></td></tr>`,
              `<tr><td class="mono-cell">COM3</td><td>Modbus RTU</td><td class="mono-cell">9600 8N1 · UNIT 1</td><td><span class="mini-tag ok">在线</span></td></tr>`,
              `<tr><td class="mono-cell">MQTT-C-01</td><td>MQTT/TLS</td><td class="mono-cell">broker.local:8883</td><td><span class="mini-tag warn">重连 1</span></td></tr>`
            ]
          )))}
          ${eventsCard('最近事件','LIVE',[
            ['14:31:52','<b>TCP-C-01 建立</b> · RTT 12 ms','ok'],
            ['14:32:11','<b>MODBUS_EX_02</b> · 非法数据地址','warn'],
            ['14:32:18','<b>轮询恢复</b> · 20 B / 12 ms','ok'],
            ['14:32:20','<b>解析任务</b> · 860 / 1,284','']
          ])}
        </div>
        ${card('模块地图','15 MODULES',cardB(`<div class="module-matrix">
          ${[
            ['grid','工作台总览','3 个会话 · 本机','ok'],
            ['serial','串口工作台','COM3 · 就绪','ok'],['modbus_rtu_lab','Modbus RTU','单元 1 · 实时','ok'],
            ['modbus_tcp_lab','Modbus TCP','TCP-C-01 · 实时','ok'],['register_monitor','寄存器监视','10 个点位 · 1 Hz','ok'],
            ['mqtt_client','MQTT 客户端','broker.local · TLS','ok'],['mqtt_server','MQTT 服务端','3 个客户端','ok'],
            ['tcp_client','TCP 客户端','已连接','ok'],['tcp_server','TCP 服务端','4 个客户端','ok'],
            ['udp_lab','UDP 工作台','已绑定 · 0 丢包','ok'],['packet_inspector','报文分析台','184k · 实时','ok'],
            ['automation_rules','自动化规则','5 运行 · 1 暂停','warn'],['script_console','脚本控制台','就绪','ok'],
            ['data_tools','数据工具','6 个工具','ok'],['network_tools','网络诊断','最近 14:31','ok']
          ].map(([ic,name,st,kind])=>`<div class="module-row"><span>${ico(ic)}</span><b>${name}</b><span class="status ${kind==='warn'?'warn':''}">${st}</span></div>`).join('')}
        </div>`))}
      `,
      context: `
        ${card('工作区','LOCAL',cardB(`
          <div class="session-head"><span class="dot"></span><span class="id">default</span><span class="kind">LOCAL</span></div>
          ${kv([['路径','…\\ProtoLink\\workspace'],['配置','18 个文件'],['会话','3 个 · 可恢复'],['账号','无 · 仅本机'],['写入','正常 · 14:32']])}
        `))}
        ${card('数据保留','24h / 500MB',cardB(`
          <div class="memory-mini"><div><span>BUFFER</span><b>184,320</b><div class="track"><span style="width:84%"></span></div></div><div><span>RETAINED</span><b>50,000</b><div class="track"><span style="width:100%"></span></div></div><div><span>MEM</span><b class="warn">84%</b><div class="track"><span style="width:84%"></span></div></div></div>
          <div class="tiny-note" style="margin-top:8px">超过 50k 只降采样显示；原始证据按会话归档，不进入 Qt 行模型。</div>
        `))}
        ${card('快速入口','4 ENTRIES',cardB(`<div class="quick">
          <button class="qbtn" data-go="packet_inspector">${ico('activity')}报文分析 · 原始证据</button>
          <button class="qbtn" data-go="register_monitor">${ico('chip')}寄存器监视 · 点位 / 阈值</button>
          <button class="qbtn" data-go="automation_rules">${ico('sliders')}自动化 · 规则与计划</button>
          <button class="qbtn" data-go="data_tools">${ico('book')}工具箱 · 转换 / 诊断</button>
        </div>`))}
      `
    };
  }

  function pageInsights(){
    return {
      main: `
        ${card('分析范围','3 SESSIONS · 24H',cardB(`
          <div class="an-scope">
            <div class="an-chips">
              <button class="an-pill active" data-toast="已选择全部会话">全部会话 <span class="n">3</span></button>
              <button class="an-pill" data-toast="已选择 TCP-C-01">TCP-C-01</button>
              <button class="an-pill" data-toast="已选择 COM3">COM3</button>
              <button class="an-pill" data-toast="已选择 MQTT-C-01">MQTT-C-01</button>
            </div>
            <div class="an-controls">
              <span class="an-pill">时间 24h</span><span class="an-pill">粒度 5m</span>
              <button class="btn primary" data-toast="已按当前范围重算">${ico('play')}运行分析</button>
              <button class="btn" data-toast="报告已加入导出队列">${ico('download')}导出报告</button>
            </div>
          </div>
          <div class="an-filter-note">原始帧 184,320 · 聚合样本 2,880 · 时间窗 UTC+8 · 只读保留区</div>
        `))}
        ${card('多序列趋势','5 SERIES · 5 MIN',cardB(`
          <div class="an-chart">
            <div class="an-y"><span>100</span><span>75</span><span>50</span><span>25</span><span>0</span></div>
            <div class="an-plot">
              <div class="an-grid"></div>
              <svg viewBox="0 0 1000 220" preserveAspectRatio="none" aria-hidden="true">
                <path class="an-line a1" d="M0,160 L90,150 L180,145 L270,120 L360,128 L450,95 L540,105 L630,80 L720,92 L810,70 L900,84 L1000,64"/>
                <path class="an-line a2" d="M0,180 L90,176 L180,168 L270,172 L360,150 L450,154 L540,142 L630,136 L720,148 L810,130 L900,124 L1000,118"/>
                <path class="an-line a3" d="M0,200 L90,190 L180,196 L270,184 L360,178 L450,186 L540,170 L630,174 L720,158 L810,166 L900,150 L1000,154"/>
                <path class="an-line a4" d="M0,210 L90,208 L180,206 L270,210 L360,198 L450,206 L540,202 L630,196 L720,204 L810,192 L900,200 L1000,188"/>
              </svg>
              <span class="an-mark" style="left:23%"><b>EX 02</b></span>
              <span class="an-mark" style="left:68%"><b>RESTART</b></span>
              <div class="an-x"><span>00:00</span><span>04:00</span><span>08:00</span><span>12:00</span><span>16:00</span><span>20:00</span><span>24:00</span></div>
            </div>
          </div>
          <div class="an-legend">
            <span><i></i>温度 °C</span><span><i class="b"></i>压力 kPa</span><span><i class="g"></i>流量 L/min</span><span><i class="r"></i>异常计数</span>
            <span style="margin-left:auto;color:var(--dim)">窗口 2026-11-28 00:00 → 14:32</span>
          </div>
        `))}
        <div class="subgrid">
          ${card('统计摘要','N=2,880',cardB(table(
            ['指标','均值','P50','P95','最大','状态'],
            [
              '<tr><td>温度</td><td class="mono-cell">62.8 °C</td><td class="mono-cell">64.1</td><td class="mono-cell">71.2</td><td class="mono-cell">82.6</td><td><span class="mini-tag ok">正常</span></td></tr>',
              '<tr><td>压力</td><td class="mono-cell">48.2 kPa</td><td class="mono-cell">48.0</td><td class="mono-cell">52.4</td><td class="mono-cell">55.1</td><td><span class="mini-tag ok">正常</span></td></tr>',
              '<tr><td>流量</td><td class="mono-cell">18.6 L/m</td><td class="mono-cell">18.9</td><td class="mono-cell">22.7</td><td class="mono-cell">24.0</td><td><span class="mini-tag warn">偏低</span></td></tr>',
              '<tr><td>异常率</td><td class="mono-cell">0.42%</td><td class="mono-cell">0.00</td><td class="mono-cell">1.20</td><td class="mono-cell">2.80</td><td><span class="mini-tag warn">1 峰值</span></td></tr>'
            ]
          )))}
          ${card('分布','P50 / P95',cardB(`
            <div class="an-hist">
              <span style="height:18%"></span><span style="height:26%"></span><span style="height:34%"></span><span style="height:48%"></span><span style="height:62%"></span><span style="height:74%"></span><span class="hi" style="height:88%"></span><span class="hi" style="height:96%"></span><span class="hi" style="height:78%"></span><span style="height:58%"></span><span style="height:42%"></span><span style="height:30%"></span><span style="height:22%"></span><span style="height:14%"></span>
            </div>
            <div class="an-hist-x"><span>0</span><span>25</span><span>50</span><span>75</span><span>100</span></div>
            <div class="an-kpi"><div><span>P50</span><b>64.1 °C</b></div><div><span>P95</span><b>71.2 °C</b></div></div>
          `))}
        </div>
      `,
      context: `
        ${card('数据质量','98.6%',cardB(kv([
          ['完整率','98.6%','ok'],['空洞','2 段 · 18 s','warn'],['解析错误','12 帧','warn'],['重复帧','0.4%'],['保留窗口','24h / 500MB'],['最后聚合','14:32:18']
        ])))}
        ${eventsCard('异常标注','3 EVENTS',[
          ['14:32:11','<b>MODBUS_EX_02</b> · 非法数据地址','warn'],
          ['14:18:04','<b>链路重启</b> · 8 s 空洞','warn'],
          ['13:56:40','<b>流量偏低</b> · 持续 12 min','']
        ])}
        ${card('已保存分析','2 REPORTS',cardB(table(
          ['报告','范围','状态'],
          [
            '<tr><td>夜班温度趋势</td><td class="mono-cell">24h</td><td><span class="mini-tag ok">就绪</span></td></tr>',
            '<tr><td>链路质量周报</td><td class="mono-cell">7d</td><td><span class="mini-tag">草稿</span></td></tr>'
          ]
        )))}
      `
    };
  }

  function pageSchedule(){
    return {
      main: `
        ${card('24 小时时间线','UTC+8 · 4 PRESETS',cardB(`
          <div class="sch-runline"><b>14:32</b><span>NOW · 2026-11-28</span><span class="spacer"></span><span>下一次 00:32:14</span></div>
          <div class="sch-hours"><span>00</span><span>02</span><span>04</span><span>06</span><span>08</span><span>10</span><span>12</span><span>14</span><span>16</span><span>18</span><span>20</span><span>22</span></div>
          <div class="sch-track">
            <span class="sch-block b1" style="left:4%;width:6%">快照</span>
            <span class="sch-block b2" style="left:30%;width:7%">日报</span>
            <span class="sch-block b3" style="left:56%;width:6%">校准</span>
            <span class="sch-block b4" style="left:83%;width:8%">归档</span>
            <span class="sch-now" style="left:60.5%"><span>NOW</span></span>
          </div>
          <div class="sch-legend"><span><i></i>采集快照</span><span><i class="g"></i>日报</span><span><i class="m"></i>校准</span><span><i class="w"></i>归档</span><span style="margin-left:auto;color:var(--dim)">拖动时间线可改窗口（仅本机）</span></div>
        `))}
        <div class="subgrid">
          ${card('预设库','4 PRESETS',cardB(`
            <div class="preset-list">
              <button class="preset-row" data-open-preset><span class="dot"></span><span><b>夜班采样快照</b><span class="sub">每 4h · 3 会话 → JSONL</span></span><span class="next">04:00</span><span class="st">ON</span><span class="more">⋯</span></button>
              <button class="preset-row" data-open-preset><span class="dot"></span><span><b>日报归档</b><span class="sub">每日 23:55 · 原始帧 + 统计</span></span><span class="next">23:55</span><span class="st">ON</span><span class="more">⋯</span></button>
              <button class="preset-row" data-open-preset><span class="dot"></span><span><b>零点校准</b><span class="sub">每周日 00:30 · 写 40002</span></span><span class="next">周日</span><span class="st">ON</span><span class="more">⋯</span></button>
              <button class="preset-row" data-open-preset><span class="dot warn"></span><span><b>月度归档</b><span class="sub">每月 1 日 02:00 · 保留 90d</span></span><span class="next">12-01</span><span class="st warn">PAUSE</span><span class="more">⋯</span></button>
            </div>
            <div class="form-foot"><span class="note">预设只在本机调度；修改后需显式保存。</span><button class="btn primary" data-open-preset>${ico('clock')}新建预设</button></div>
          `))}
          ${card('下一次运行','NEXT',cardB(`
            <span class="lbl">COUNTDOWN · P-01</span><div class="next-run"><span class="big">00:32:14</span></div>
            <div class="next-meta"><div><span>预设</span><b>夜班采样快照</b></div><div><span>目标</span><b>3 会话 · JSONL</b></div><div><span>冲突</span><b class="ok-text">无</b></div><div><span>干跑</span><b>上次 4.2 s</b></div></div>
            <div class="next-actions"><button class="btn primary" data-toast="已开始干跑，不写寄存器">${ico('play')}干跑</button><button class="btn" data-open-preset>编辑预设</button><button class="btn ghost" data-toast="已暂停下一次运行">暂停</button></div>
          `))}
        </div>
        ${card('运行历史','TODAY 18',cardB(table(
          ['时间','预设','动作','结果','耗时'],
          [
            '<tr><td class="mono-cell">14:00:02</td><td>夜班采样快照</td><td>3 会话 → JSONL</td><td><span class="mini-tag ok">成功</span></td><td class="mono-cell">4.2 s</td></tr>',
            '<tr><td class="mono-cell">13:12:00</td><td>日报归档</td><td>2.4 MB · 脱敏</td><td><span class="mini-tag ok">成功</span></td><td class="mono-cell">1.8 s</td></tr>',
            '<tr><td class="mono-cell">08:00:02</td><td>夜班采样快照</td><td>3 会话 → JSONL</td><td><span class="mini-tag ok">成功</span></td><td class="mono-cell">3.9 s</td></tr>',
            '<tr><td class="mono-cell">00:30:00</td><td>零点校准</td><td>干跑 · 未写入</td><td><span class="mini-tag warn">跳过</span></td><td class="mono-cell">0.4 s</td></tr>'
          ]
        )))}
      `,
      context: `
        ${card('调度健康','SCHEDULER',cardB(kv([
          ['队列','0 待执行','ok'],['启用','3 / 4'],['下次','00:32:14','ok'],['最近失败','无'],['时区','UTC+8'],['守护','运行中']
        ])))}
        ${eventsCard('近期运行','LIVE',[
          ['14:00:02','<b>P-01 快照</b> · 4.2 s · 成功','ok'],
          ['13:12:00','<b>P-02 日报</b> · 1.8 s · 成功','ok'],
          ['00:30:00','<b>P-03 校准</b> · 干跑跳过','warn']
        ])}
        ${card('冲突与策略','POLICY',cardB(`<div class="tiny-note">同一分钟只允许一个写动作预设；重叠时后一个进入等待并记录证据。暂停预设不会删除历史运行；干跑默认不写寄存器。</div>`))}
      `
    };
  }

  function pageSerial(){
    return {
      main: `
        ${card('串口链路','COM3',cardB(`
          <div class="form">
            ${select('端口','COM3 · USB-SERIAL')}
            ${select('波特率','9600')}
            ${select('数据 / 校验 / 停止','8 / N / 1')}
            ${select('流控','无')}
            ${field('读取超时','800','ms')}
            ${field('本地回显','关闭')}
          </div>
          ${formFoot('打开后独占端口；配置写入 workspace/profiles/serial_studio.json。', `<button class="btn" data-toast="已保存串口配置">保存</button><button class="btn primary" data-toast="COM3 已打开">${ico('serial')}打开串口</button>`)}
        `))}
        ${card('收发终端','RX 18,240 · TX 842',`${stream([
          ['14:31:52.104','TX','01 03 00 00 00 0A C5 CD','tx'],
          ['14:31:52.118','RX','01 03 14 04 B0 00 FF 00 01 …','rx'],
          ['14:32:08.552','TX','01 06 00 01 00 FF D8 3A','tx'],
          ['14:32:08.570','RX','01 06 00 01 00 FF D8 3A','rx'],
          ['14:32:11.903','RX','01 83 02 C0 F1','err'],
          ['14:32:18.220','SYS','帧间隔 1,000 ms · 无流控','sys']
        ])}<div class="composer"><span class="mode">HEX</span><div class="input">01 03 00 00 00 0A</div><button class="btn" data-toast="已复制请求帧">${ico('copy')}复制</button><button class="btn primary" data-toast="已发送串口帧">${ico('bolt')}发送</button></div>`)}
      `,
      context: `
        ${card('端口状态','OPEN',cardB(`
          <div class="session-head"><span class="dot"></span><span class="id">COM3</span><span class="kind">SERIAL</span></div>
          ${kv([['端口','COM3 · USB-SERIAL'],['参数','9600 8N1 · 无流控'],['打开时长','02:14:36'],['占用','本会话独占'],['最近错误','0'],['驱动','Silicon Labs CP210x']])}
        `))}
        ${card('帧统计','LIVE',cardB(`<div class="data-strip"><div><span>RX FRAMES</span><b>18,240</b></div><div><span>TX FRAMES</span><b>842</b></div><div><span>CRC ERR</span><b class="bad">0</b></div><div><span>PARITY</span><b>NONE</b></div></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>串口打开</b> · COM3','ok'],['14:32:08','<b>写单寄存器</b> · 40002 = 255','ok'],['14:32:11','<b>异常响应</b> · EX 02','warn'],['14:32:18','<b>轮询恢复</b> · 12 ms','ok']])}
      `
    };
  }

  function pageModbusRtu(){
    return {
      main: `
        ${card('从站与请求','UNIT 1',cardB(`
          <div class="form">
            ${select('从站 ID','1')} ${select('功能码','03 · 读保持寄存器')} ${field('起始地址','40001','0-based')}
            ${field('数量','10')} ${field('轮询','1,000','ms')} ${select('字节序','ABCD · 大端')}
          </div>
          ${formFoot('CRC16 自动计算；失败重试 2 次，不改变从站配置。', `<button class="btn" data-toast="已应用配置">应用</button><button class="btn primary" data-toast="已发送 RTU 请求">${ico('bolt')}发送请求</button>`)}
        `))}
        <div class="subgrid">
          ${card('请求帧 · CRC','8 B',cardB(`
            <div class="hex" style="margin:0">
              <div class="hex-ruler"><span>ADDR · FC · START · QTY</span><span style="margin-left:auto">CRC16</span></div>
              <div class="hex-row"><div class="hex-g"><span class="byte hi">01</span></div><div class="hex-g"><span class="byte hi">03</span></div><div class="hex-g"><span class="byte">00</span><span class="byte">00</span></div><div class="hex-g"><span class="byte">00</span><span class="byte">0A</span></div><div class="hex-g"><span class="byte">C5</span><span class="byte">CD</span></div></div>
              <div class="hex-labels"><span>UNIT 1</span><span>FC 03</span><span>START 0x0000</span><span>QTY 0x000A</span><span>CRC 0xC5CD</span></div>
            </div>
            <div class="tiny-note" style="margin-top:7px">CRC 校验通过 · 请求 8 B · 9600 8N1</div>
          `))}
          ${eventsCard('事务时序','T+0',[['14:32:18.220','<b>TX 请求</b> · 8 B',''],['14:32:18.238','<b>RX 响应</b> · 20 B · 18 ms','ok'],['14:32:19.220','<b>下一次轮询</b> · 1,000 ms',''],['14:32:20.220','<b>CRC 复核</b> · OK','ok']])}
        </div>
        ${card('寄存器快照','10 pts · 1 Hz',cardB(table(
          ['地址','名称','DEC','HEX','状态'],
          [
            [`<td class="mono-cell">40001</td><td>母线电压</td><td class="num mono-cell">1,200</td><td class="num mono-cell">04 B0</td><td><span class="mini-tag ok">OK</span></td>`],
            [`<td class="mono-cell">40002</td><td>输出电流</td><td class="num mono-cell">255</td><td class="num mono-cell">00 FF</td><td><span class="mini-tag ok">OK</span></td>`],
            [`<td class="mono-cell">40003</td><td>设备状态</td><td class="num mono-cell">1</td><td class="num mono-cell">00 01</td><td><span class="mini-tag ok">OK</span></td>`],
            [`<td class="mono-cell">40004</td><td>故障字</td><td class="num mono-cell">0</td><td class="num mono-cell">00 00</td><td><span class="mini-tag ok">OK</span></td>`]
          ]
        )))}
      `,
      context: `
        ${card('串口上下文','SESSION',cardB(`
          <div class="session-head"><span class="dot"></span><span class="id">COM3</span><span class="kind">RTU MASTER</span></div>
          ${kv([['从站 ID','1'],['波特率','9600 8N1'],['功能码','03'],['最近响应','14:32:18.238'],['RTT','18 ms'],['重试','0 / 2'],['CRC 错误','0'],['缓冲','184,320 / 50,000']])}
          <div class="spark"><div class="spark-h"><span>响应间隔 · 最近 60 s</span><span>min 16 / max 24</span></div><svg viewBox="0 0 240 30" preserveAspectRatio="none"><path class="spark-line" d="M0 22 L24 18 L48 21 L72 16 L96 19 L120 14 L144 20 L168 17 L192 15 L216 19 L240 16" fill="none"/></svg></div>
        `))}
        ${card('快速动作','4',cardB(`<div class="quick"><button class="qbtn" data-toast="读保持寄存器">${ico('play')}读取保持寄存器</button><button class="qbtn" data-toast="写单寄存器">${ico('bolt')}写入单寄存器</button><button class="qbtn" data-toast="打开寄存器监视">${ico('chip')}寄存器监视</button><button class="qbtn" data-toast="导出 RTU 会话">${ico('download')}导出会话</button></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>串口打开</b> · COM3','ok'],['14:32:08','<b>写单寄存器</b> · 40002','ok'],['14:32:11','<b>异常响应 02</b> · 地址越界','warn'],['14:32:18','<b>轮询恢复</b> · CRC OK','ok']])}
      `
    };
  }

  function pageModbusTcp(){
    return {
      main: `
        ${card('请求配置','TCP-C-01 · UNIT 1',cardB(`
          <div class="form">
            ${field('起始地址','40001','0-based')} ${field('寄存器数量','10')} ${select('功能码','03 · 读保持寄存器')}
            ${field('轮询间隔','1,000','ms')} ${field('响应超时','800','ms')} ${select('字节序','ABCD · 大端')}
          </div>
          ${formFoot('请求 #133 将在下一次轮询发送；配置写入 workspace/profiles/modbus_tcp.json。', `<button class="btn" data-toast="配置已写入">应用配置</button><button class="btn primary" data-toast="请求 #133 已发送">${ico('bolt')}发送请求</button>`)}
        `))}
        ${card('实时寄存器','10 pts · 1 Hz',cardB(table(
          ['地址','名称','DEC','HEX','更新'],
          [
            [`<td class="mono-cell">40001</td><td>母线电压</td><td class="num mono-cell">1,200</td><td class="num mono-cell">04 B0</td><td class="dim">14:32:18.220</td>`],
            [`<td class="mono-cell">40002</td><td>输出电流</td><td class="num mono-cell">255</td><td class="num mono-cell">00 FF</td><td class="dim">14:32:18.220</td>`],
            [`<td class="mono-cell">40003</td><td>设备状态</td><td class="num mono-cell">1</td><td class="num mono-cell">00 01</td><td class="dim">14:32:18.220</td>`],
            [`<td class="mono-cell">40004</td><td>故障字</td><td class="num mono-cell">0</td><td class="num mono-cell">00 00</td><td class="dim">14:32:18.220</td>`]
          ]
        )))}
        ${card('请求帧预览','MBAP + PDU · 12 B',cardB(`
          <div class="hex" style="margin:0">
            <div class="hex-ruler"><span>MBAP · 7 B</span><span style="margin-left:auto">PDU · 5 B</span></div>
            <div class="hex-row"><div class="hex-g"><span class="byte">00</span><span class="byte">01</span></div><div class="hex-g"><span class="byte">00</span><span class="byte">00</span></div><div class="hex-g"><span class="byte">00</span><span class="byte">06</span></div><div class="hex-g"><span class="byte hi">01</span></div><div class="hex-g"><span class="byte hi">03</span></div><div class="hex-g"><span class="byte">00</span><span class="byte">00</span></div><div class="hex-g"><span class="byte">00</span><span class="byte">0A</span></div></div>
            <div class="hex-labels"><span>事务 0x0001</span><span>协议 0x0000</span><span>长度 0x0006</span><span>UNIT 1</span><span>FC 03</span><span>起始 0x0000</span><span>数量 0x000A</span></div>
          </div>
        `))}
      `,
      context: `
        ${card('链路上下文','SESSION',cardB(`
          <div class="session-head"><span class="dot"></span><span class="id">TCP-C-01</span><span class="kind">TCP CLIENT</span></div>
          ${kv([['本地端点','192.168.1.100:53422'],['远端端点','192.168.1.10:502'],['单元标识','1'],['往返延迟','12 ms','ok'],['收发帧','92,160 / 92,160'],['异常响应','1','bad'],['运行 / 缓冲','02:14:36 / 50,000'],['内存','84% · 512 MB','warn'],['重连','0']])}
          <div class="spark"><div class="spark-h"><span>RTT · 最近 60 s</span><span>min 9 / max 31</span></div><svg viewBox="0 0 240 30" preserveAspectRatio="none"><path class="spark-line" d="M0 22 L12 19 L24 20 L36 14 L48 17 L60 12 L72 15 L84 10 L96 16 L108 13 L120 18 L132 11 L144 14 L156 9 L168 13 L180 16 L192 12 L204 15 L216 10 L228 12 L240 14" fill="none"/></svg></div>
        `))}
        ${card('快速动作','4',cardB(`<div class="quick"><button class="qbtn" data-toast="读取保持寄存器">${ico('play')}读取保持寄存器</button><button class="qbtn" data-toast="写单寄存器">${ico('bolt')}写入单寄存器</button><button class="qbtn" data-toast="打开寄存器监视">${ico('chip')}寄存器监视</button><button class="qbtn" data-toast="导出会话">${ico('download')}导出本次会话</button></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>会话建立</b> · 192.168.1.10:502','ok'],['14:32:08','<b>写入成功</b> · 40002 = 255','ok'],['14:32:11','<b>异常响应 02</b> · 非法数据地址','warn'],['14:32:18','<b>轮询恢复</b> · 20 B / 12 ms','ok']])}
      `
    };
  }

  function pageMqttClient(){
    return {
      main: `
        ${card('Broker 连接','MQTT-C-01',cardB(`
          <div class="form">
            ${field('Broker URL','mqtts://broker.local:8883','TLS')} ${field('Client ID','protolink-01')} ${select('QoS 默认','1 · 至少一次')}
            ${field('Keepalive','30','s')} ${select('Clean session','否 · 保留订阅')} ${select('TLS 验证','开启 · CA 本机')}
          </div>
          ${formFoot('凭据永不进入临时交接包；断线后按指数退避重连。', `<button class="btn" data-toast="配置已保存">保存</button><button class="btn primary" data-toast="Broker 已连接">${ico('wifi')}连接 Broker</button>`)}
        `))}
        ${card('订阅','3 TOPICS',cardB(table(
          ['主题','QoS','最近消息','状态'],
          [
            [`<td class="mono-cell">factory/line1/telemetry</td><td class="mono-cell">1</td><td class="mono-cell">14:32:18.220</td><td><span class="mini-tag ok">活跃</span></td>`],
            [`<td class="mono-cell">factory/line1/alerts</td><td class="mono-cell">1</td><td class="mono-cell">14:32:11.903</td><td><span class="mini-tag warn">重连 1</span></td>`],
            [`<td class="mono-cell">factory/line1/commands</td><td class="mono-cell">0</td><td class="mono-cell">14:31:58.220</td><td><span class="mini-tag ok">活跃</span></td>`]
          ]
        )))}
        ${card('消息流','184 msg / min',`${stream([
          ['14:32:18.220','IN','factory/line1/telemetry · {\"v\":1200,\"i\":255}','rx'],
          ['14:32:18.201','OUT','factory/line1/commands · {\"cmd\":\"read\"}','tx'],
          ['14:32:11.903','IN','factory/line1/alerts · {\"code\":\"EX02\"}','err'],
          ['14:31:58.220','SYS','QoS 1 · keepalive 30 s · 无离线积压','sys']
        ])}<div class="composer"><span class="mode">JSON</span><div class="input">{\"cmd\":\"read\",\"addr\":40001}</div><button class="btn primary" data-toast="已发布到 commands">${ico('bolt')}发布</button></div>`)}
      `,
      context: `
        ${card('连接指标','SESSION',cardB(`
          <div class="session-head"><span class="dot"></span><span class="id">MQTT-C-01</span><span class="kind">MQTT / TLS</span></div>
          ${kv([['Broker','broker.local:8883'],['TLS','1.3 · 证书有效'],['Client ID','protolink-01'],['Keepalive','30 s'],['订阅','3'],['QoS 积压','0'],['重连','1 · 14:30'],['缓冲','184,320 / 50,000']])}
        `))}
        ${card('发布消息','QoS 1',cardB(`<div class="form" style="grid-template-columns:1fr"><div class="field"><label>主题</label><div class="input">factory/line1/commands</div></div><div class="field"><label>载荷 <span class="hint">JSON</span></label><div class="input" style="height:auto;min-height:46px;align-items:flex-start;padding:7px">{\"cmd\":\"read\",\"addr\":40001}</div></div></div><div class="form-foot"><span class="note">发布失败会保留在离线队列，不静默丢弃。</span><button class="btn primary" data-toast="消息已排队">${ico('bolt')}发布</button></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>Broker 连接</b> · TLS 1.3','ok'],['14:32:11','<b>告警主题</b> · EX02','warn'],['14:32:18','<b>遥测恢复</b> · 184 msg/min','ok']])}
      `
    };
  }

  function pageMqttServer(){
    return {
      main: `
        ${card('监听器','MQTT-S-01',cardB(`
          <div class="form">
            ${field('绑定地址','0.0.0.0')} ${field('端口','1883')} ${field('最大客户端','50')}
            ${select('认证','本机用户库')} ${select('TLS','关闭 · 内网')} ${field('心跳超时','60','s')}
          </div>
          ${formFoot('仅绑定需要的网卡；公网暴露必须显式确认。配置写入 workspace/profiles/mqtt_server.json。', `<button class="btn" data-toast="配置已保存">保存</button><button class="btn primary" data-toast="监听器已启动">${ico('server')}启动监听</button>`)}
        `))}
        ${card('客户端','3 CONNECTED',cardB(table(
          ['Client ID','地址','订阅','QoS','最近活动'],
          [
            [`<td class="mono-cell">pl-01</td><td class="mono-cell">192.168.1.100</td><td>3</td><td class="mono-cell">1</td><td class="mono-cell">14:32:18.220</td>`],
            [`<td class="mono-cell">edge-02</td><td class="mono-cell">192.168.1.101</td><td>1</td><td class="mono-cell">0</td><td class="mono-cell">14:32:11.903</td>`],
            [`<td class="mono-cell">edge-03</td><td class="mono-cell">192.168.1.102</td><td>2</td><td class="mono-cell">1</td><td class="mono-cell">14:31:58.220</td>`]
          ]
        )))}
        ${card('主题树','RETAINED 8',cardB(`<div class="topic-tree">
          <div class="topic-row">${ico('layers')}<span class="topic">factory/line1/telemetry</span><span class="qos">QoS 1</span><span class="cnt">3 clients</span></div>
          <div class="topic-row">${ico('layers')}<span class="topic">factory/line1/alerts</span><span class="qos">QoS 1</span><span class="cnt">1 retained</span></div>
          <div class="topic-row">${ico('layers')}<span class="topic">factory/line1/commands</span><span class="qos">QoS 0</span><span class="cnt">0 retained</span></div>
          <div class="topic-row">${ico('layers')}<span class="topic">factory/line2/telemetry</span><span class="qos">QoS 1</span><span class="cnt">2 clients</span></div>
        </div>`))}
      `,
      context: `
        ${card('服务端指标','SESSION',cardB(`<div class="data-strip"><div><span>CLIENTS</span><b>3</b></div><div><span>REFUSED</span><b class="bad">0</b></div><div><span>RETAINED</span><b>8</b></div><div><span>QUEUE</span><b>0</b></div></div><div class="tiny-note" style="margin-top:7px">慢客户端队列超过 1,000 条时，先合并小包并提示，不静默丢消息。</div>`))}
        ${card('保留消息','8',cardB(`<div class="topic-tree"><div class="topic-row">${ico('inbox')}<span class="topic">line1/status</span><span class="qos">JSON</span><span class="cnt">14:32:18</span></div><div class="topic-row">${ico('inbox')}<span class="topic">line1/alarm</span><span class="qos">JSON</span><span class="cnt">14:32:11</span></div></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>监听器启动</b> · 0.0.0.0:1883','ok'],['14:32:08','<b>pl-01 CONNECT</b> · TLS 关闭','ok'],['14:32:11','<b>慢队列预警</b> · edge-02','warn'],['14:32:18','<b>合并完成</b> · 0 refused','ok']])}
      `
    };
  }

  function pageTcpClient(){
    return {
      main: `
        ${card('连接','TCP-C-02',cardB(`
          <div class="form">
            ${field('远端地址','192.168.1.10')} ${field('端口','9000')} ${select('连接超时','8 s')}
            ${select('Keepalive','开启')} ${select('Nagle','关闭 · 低延迟')} ${field('本地绑定','自动')}
          </div>
          ${formFoot('连接与发送共用同一会话；断开只结束当前 socket，不删除历史证据。', `<button class="btn" data-toast="配置已保存">保存</button><button class="btn primary" data-toast="TCP 已连接">${ico('globe')}连接</button>`)}
        `))}
        ${card('接收流','RX 92,160 · 12 ms',`${stream([
          ['14:31:52.118','RX','00 01 00 00 00 14 01 03 14 04 B0 …','rx'],
          ['14:32:08.570','RX','00 03 00 00 00 06 01 06 00 01 00 FF','rx'],
          ['14:32:11.903','RX','00 04 00 00 00 03 01 83 02','err'],
          ['14:32:18.238','RX','00 06 00 00 00 0D 01 03 06 00 01 …','rx'],
          ['14:32:18.240','SYS','接收缓冲 50,000 · 视图跟随','sys']
        ])}<div class="composer"><span class="mode">HEX</span><div class="input">00 06 00 00 00 06 01 04 00 00 00 04</div><button class="btn" data-toast="已复制帧">${ico('copy')}复制</button><button class="btn primary" data-toast="已发送 TCP 帧">${ico('bolt')}发送</button></div>`)}
      `,
      context: `
        ${card('会话统计','SESSION',cardB(`<div class="session-head"><span class="dot"></span><span class="id">TCP-C-02</span><span class="kind">TCP CLIENT</span></div>${kv([['本地','192.168.1.100:53422'],['远端','192.168.1.10:9000'],['RTT','8 ms','ok'],['RX','92,160 帧'],['TX','1,284 帧'],['重连','0'],['缓冲','184,320 / 50,000'],['内存','84%','warn']])}`))}
        ${card('快速动作','4',cardB(`<div class="quick"><button class="qbtn" data-toast="发送预设 A">${ico('play')}发送预设 A</button><button class="qbtn" data-toast="清空当前视图">${ico('inbox')}清空视图</button><button class="qbtn" data-toast="打开报文分析台">${ico('activity')}打开分析台</button><button class="qbtn" data-toast="导出会话">${ico('download')}导出会话</button></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>TCP 连接</b> · 8 ms','ok'],['14:32:08','<b>发送成功</b> · 12 B','ok'],['14:32:11','<b>远端拒绝</b> · EX 02','warn'],['14:32:18','<b>接收恢复</b> · 20 B','ok']])}
      `
    };
  }

  function pageTcpServer(){
    return {
      main: `
        ${card('监听器','TCP-S-01',cardB(`
          <div class="form">
            ${field('绑定地址','0.0.0.0')} ${field('端口','9000')} ${field('最大连接','50')}
            ${select('接受策略','先到先服务')} ${field('空闲超时','30','s')} ${select('Keepalive','开启')}
          </div>
          ${formFoot('默认只绑定本机网卡；公网暴露必须显式确认。', `<button class="btn" data-toast="配置已保存">保存</button><button class="btn primary" data-toast="监听器已启动">${ico('server')}启动监听</button>`)}
        `))}
        ${card('客户端','4 CONNECTED',cardB(table(
          ['客户端','远端地址','连接时长','RX / TX','状态'],
          [
            [`<td class="mono-cell">#01</td><td class="mono-cell">192.168.1.100:53422</td><td class="mono-cell">02:14:36</td><td class="mono-cell">92k / 1.2k</td><td><span class="mini-tag ok">活跃</span></td>`],
            [`<td class="mono-cell">#02</td><td class="mono-cell">192.168.1.101:53423</td><td class="mono-cell">00:42:18</td><td class="mono-cell">12k / 3.4k</td><td><span class="mini-tag ok">活跃</span></td>`],
            [`<td class="mono-cell">#03</td><td class="mono-cell">192.168.1.102:53424</td><td class="mono-cell">00:08:09</td><td class="mono-cell">4k / 120</td><td><span class="mini-tag warn">慢</span></td>`],
            [`<td class="mono-cell">#04</td><td class="mono-cell">192.168.1.103:53425</td><td class="mono-cell">00:02:44</td><td class="mono-cell">1k / 20</td><td><span class="mini-tag ok">活跃</span></td>`]
          ]
        )))}
        ${card('广播','4 TARGETS',cardB(`<div class="composer" style="border-top:0;background:transparent"><span class="mode">TEXT</span><div class="input">{\"cmd\":\"sync\",\"seq\":1284}</div><button class="btn" data-toast="广播已排队">${ico('share')}广播</button></div><div class="tiny-note">广播结果按客户端逐条记录；慢客户端不会阻塞其他连接。</div>`))}
      `,
      context: `
        ${card('监听指标','SESSION',cardB(`<div class="data-strip"><div><span>ACCEPTED</span><b>4</b></div><div><span>REFUSED</span><b class="bad">1</b></div><div><span>RX</span><b>109k</b></div><div><span>TX</b><b>4.8k</b></div></div><div class="tiny-note" style="margin-top:7px">1 次拒绝来自空闲连接上限；客户端已提示，不静默丢弃。</div>`))}
        ${card('快速动作','4',cardB(`<div class="quick"><button class="qbtn" data-toast="选择客户端 #01">${ico('server')}查看 #01</button><button class="qbtn" data-toast="广播预设">${ico('share')}广播预设</button><button class="qbtn" data-toast="打开报文分析台">${ico('activity')}分析台</button><button class="qbtn" data-toast="导出监听日志">${ico('download')}导出日志</button></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>监听器启动</b> · 0.0.0.0:9000','ok'],['14:32:08','<b>#03 慢队列</b> · 1,200 条','warn'],['14:32:11','<b>#04 接入</b> · 2 ms','ok'],['14:32:18','<b>广播完成</b> · 4/4','ok']])}
      `
    };
  }

  function pageUdp(){
    return {
      main: `
        ${card('绑定','UDP-502',cardB(`
          <div class="form">
            ${field('绑定地址','0.0.0.0')} ${field('端口','502')} ${field('接收缓冲','2','MB')}
            ${select('广播','允许')} ${select('多播','关闭')} ${field('空闲超时','—','UDP 常驻')}
          </div>
          ${formFoot('UDP 无连接确认；丢包与乱序是正常语义，统计必须可见。', `<button class="btn" data-toast="配置已保存">保存</button><button class="btn primary" data-toast="端口已绑定">${ico('wifi')}绑定端口</button>`)}
        `))}
        ${card('数据报','RX 6,204 · LOSS 0',`${stream([
          ['14:31:52.118','RX','from 192.168.1.101:502 · 12 B · seq 1284','rx'],
          ['14:32:08.570','RX','from 192.168.1.102:502 · 20 B · seq 1285','rx'],
          ['14:32:11.903','RX','from 192.168.1.101:502 · 4 B · malformed','err'],
          ['14:32:18.238','SYS','无连接 · 按来源端点分组 · 60 s 窗口','sys']
        ])}<div class="composer"><span class="mode">HEX</span><div class="input">00 04 00 00 00 03 01 83 02</div><button class="btn" data-toast="已复制数据报">${ico('copy')}复制</button><button class="btn primary" data-toast="数据报已发送">${ico('bolt')}发送</button></div>`)}
      `,
      context: `
        ${card('绑定状态','SESSION',cardB(`<div class="session-head"><span class="dot"></span><span class="id">UDP-502</span><span class="kind">UDP SOCKET</span></div>${kv([['绑定','0.0.0.0:502'],['状态','已绑定 · 常驻'],['接收','6,204'],['发送','842'],['丢包','0'],['乱序','0'],['端点','6'],['缓冲','50,000']])}`))}
        ${card('最近端点','6',cardB(`<div class="topic-tree"><div class="topic-row">${ico('globe')}<span class="topic">192.168.1.101:502</span><span class="qos">4,120</span><span class="cnt">14:32:18</span></div><div class="topic-row">${ico('globe')}<span class="topic">192.168.1.102:502</span><span class="qos">1,842</span><span class="cnt">14:32:08</span></div><div class="topic-row">${ico('globe')}<span class="topic">192.168.1.103:502</span><span class="qos">242</span><span class="cnt">14:31:48</span></div></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>端口绑定</b> · 0.0.0.0:502','ok'],['14:32:11','<b>格式异常</b> · 4 B datagram','warn'],['14:32:18','<b>接收恢复</b> · LOSS 0','ok']])}
      `
    };
  }

  function pagePacketInspector(){
    return {
      main: `
        ${card('报文流 · 全页深检视','184,320 条 · 保留 50,000',`
          <div class="filterbar"><button class="chip active" data-toast="全部">全部 <span class="n">184k</span></button><button class="chip" data-toast="TX 筛选">TX</button><button class="chip" data-toast="RX 筛选">RX</button><button class="chip" data-toast="异常筛选">异常 <span class="n">1</span></button><span class="spacer"></span><span class="searchbox">${ico('search')}<input placeholder="地址 / 事务 / 摘要"></span></div>
          <div class="packet-toolbar"><span>视图已暂停 · 后台 +1,284</span><span class="spacer"></span><span class="warn">保留 24h / 500MB · 降采样 1:10</span><button class="btn" data-toast="已回到最新">回到最新</button></div>
          <div class="packet-page-table"><table>
            <thead><tr><th style="width:74px">时间</th><th style="width:38px">方向</th><th style="width:80px">会话</th><th style="width:90px">协议</th><th>摘要</th><th class="num" style="width:42px">B</th><th>原始字节</th></tr></thead>
            <tbody>
              <tr class="selected"><td class="mono-cell">14:32:11.903</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum err">异常响应 · 非法数据地址 <span class="badge-err">EX 02</span></td><td class="num mono-cell">9</td><td class="raw">00 04 00 00 00 03 01 83 02</td></tr>
              <tr><td class="mono-cell">14:32:11.880</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">请求 #133 · 读保持寄存器 40001 × 10</td><td class="num mono-cell">12</td><td class="raw">00 04 00 00 00 06 01 03 00 00 00 0A</td></tr>
              <tr><td class="mono-cell">14:32:08.570</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">写确认 #129 · 40002 = 255</td><td class="num mono-cell">12</td><td class="raw">00 03 00 00 00 06 01 06 00 01 00 FF</td></tr>
              <tr><td class="mono-cell">14:32:08.552</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">写单寄存器 40002 = 255</td><td class="num mono-cell">12</td><td class="raw">00 03 00 00 00 06 01 06 00 01 00 FF</td></tr>
              <tr><td class="mono-cell">14:31:52.118</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">响应 #127 · 10 寄存器</td><td class="num mono-cell">20</td><td class="raw">00 01 00 00 00 14 01 03 14 04 B0 …</td></tr>
              <tr><td class="mono-cell">14:31:52.104</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">请求 #127 · 读保持寄存器 40001 × 10</td><td class="num mono-cell">12</td><td class="raw">00 01 00 00 00 06 01 03 00 00 00 0A</td></tr>
              <tr><td class="mono-cell">14:31:41.220</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">COM3</td><td class="mono-cell">Modbus/RTU</td><td class="sum">响应 #126 · 1 寄存器</td><td class="num mono-cell">7</td><td class="raw">01 03 02 00 FF 39 8C</td></tr>
              <tr><td class="mono-cell">14:31:41.206</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">COM3</td><td class="mono-cell">Modbus/RTU</td><td class="sum">请求 #126 · 读保持寄存器 40002 × 1</td><td class="num mono-cell">8</td><td class="raw">01 03 00 01 00 01 D5 CA</td></tr>
              <tr><td class="mono-cell">14:31:30.115</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">MQTT-C-01</td><td class="mono-cell">MQTT</td><td class="sum">PUBLISH · sensors/line1 · QoS 1</td><td class="num mono-cell">42</td><td class="raw">30 26 00 01 73 65 6E …</td></tr>
              <tr><td class="mono-cell">14:31:30.110</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">MQTT-C-01</td><td class="mono-cell">MQTT</td><td class="sum">PUBACK · packet 0x0001</td><td class="num mono-cell">4</td><td class="raw">40 02 00 01</td></tr>
              <tr><td class="mono-cell">14:31:20.008</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">TCP-S-01</td><td class="mono-cell">Raw TCP</td><td class="sum">接收 #118 · 客户端 192.168.1.44</td><td class="num mono-cell">120</td><td class="raw">7B 22 74 65 6D 70 …</td></tr>
              <tr><td class="mono-cell">14:31:19.994</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">TCP-S-01</td><td class="mono-cell">Raw TCP</td><td class="sum">广播 #118 · 4 clients</td><td class="num mono-cell">120</td><td class="raw">7B 22 74 65 6D 70 …</td></tr>
              <tr><td class="mono-cell">14:31:02.552</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">UDP-01</td><td class="mono-cell">Raw UDP</td><td class="sum">数据报 #77 · 123.45.6.7:9000</td><td class="num mono-cell">18</td><td class="raw">50 52 4F 54 4F 4C 49 4E 4B …</td></tr>
              <tr><td class="mono-cell">14:31:02.540</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">UDP-01</td><td class="mono-cell">Raw UDP</td><td class="sum">数据报 #77 · 应答 ACK</td><td class="num mono-cell">11</td><td class="raw">41 43 4B 3A 30 30 37 37</td></tr>
              <tr><td class="mono-cell">14:30:58.330</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">响应 #125 · 10 寄存器</td><td class="num mono-cell">20</td><td class="raw">00 03 00 00 00 14 01 03 14 …</td></tr></tbody>
          </table></div>
          <div class="page-footer"><span>虚拟化：仅渲染视口 8 行 · 原始证据 184,320</span><span class="spacer"></span><button class="btn" data-toast="加载更早 5,000 条">加载更早 5,000</button><span>按 ←/→ 保持视图位置</span></div>
        `)}
      `,
      context: `
        ${card('选中帧 · 详情','#E-0412',cardB(`
          <div class="packet-detail">
            <div class="state-head" style="margin-bottom:7px"><span class="state-pill bad">FAULTEVIDENCE · EX 02</span><span class="mono">9 B</span></div>
            <div class="dump"><div class="dump-line"><span class="dump-off">0000</span><span class="dump-bytes">00 04 00 00 00 03 <span class="sel">01 83 02</span></span></div><div class="dump-line"><span class="dump-off">0003</span><span class="dump-bytes dim">— 帧结束 · 事务 0x0004 —</span></div></div>
            <div class="parse-tree"><div class="pt-row head"><span class="k">MBAP · 7 B</span><span class="v"></span></div><div class="pt-row"><span class="k">Transaction</span><span class="v">0x0004 · 4</span></div><div class="pt-row"><span class="k">Unit</span><span class="v">0x01 · 1</span></div><div class="pt-row head"><span class="k">PDU · 2 B</span><span class="v"></span></div><div class="pt-row"><span class="k">Function</span><span class="v">0x83 · EXCEPTION</span></div><div class="pt-row"><span class="k">Exception</span><span class="v" style="color:var(--red)">0x02 · 非法数据地址</span></div></div>
          </div>
          <div class="form-foot" style="margin-top:0"><span class="note">原始字节优先；解析失败仍可复制/导出证据。</span><button class="btn" data-toast="已复制证据">${ico('copy')}复制</button></div>
        `))}
        ${card('缓冲与保留','HEALTH',cardB(`<div class="memory-mini"><div><span>TOTAL</span><b>184,320</b></div><div><span>RETAINED</span><b>50,000</b></div><div><span>MEM</span><b class="warn">84%</b></div></div><div class="tiny-note" style="margin-top:7px">超过 90% 时只降采样显示；原始证据不丢。</div>`))}
        ${eventsCard('视图事件','LIVE',[['14:32:11','<b>异常帧入列</b> · E-0412','warn'],['14:32:12','<b>过滤条件</b> · EX 02',''],['14:32:18','<b>暂停视图</b> · 后台 +1,284','warn']])}
      `
    };
  }

  function pageRegisterMonitor(){
    return {
      main: `
        ${card('监控目标','TCP-C-01 · UNIT 1',cardB(`
          <div class="form">
            ${select('会话','TCP-C-01 · 192.168.1.10:502')} ${field('起始地址','40001')} ${field('点位','10')}
            ${select('字节序','ABCD · 大端')} ${field('轮询','1,000','ms')} ${select('异常策略','保留上次值')}
          </div>
          ${formFoot('点位配置只在本机；轮询不阻塞主链路，失败保留上次快照。', `<button class="btn" data-toast="已导入点位">导入点位</button><button class="btn primary" data-toast="轮询已启动">${ico('play')}开始轮询</button>`)}
        `))}
        ${card('实时点位','10 pts · 1 Hz',cardB(table(
          ['地址','名称','值','HEX','趋势','状态'],
          [
            [`<td class="mono-cell">40001</td><td>母线电压</td><td class="num mono-cell">1,200</td><td class="num mono-cell">04 B0</td><td><span class="ok-text">↗ 0.2%</span></td><td><span class="mini-tag ok">OK</span></td>`],
            [`<td class="mono-cell">40002</td><td>输出电流</td><td class="num mono-cell">255</td><td class="num mono-cell">00 FF</td><td><span class="ok-text">→ 0.0%</span></td><td><span class="mini-tag ok">OK</span></td>`],
            [`<td class="mono-cell">40003</td><td>设备状态</td><td class="num mono-cell">1</td><td class="num mono-cell">00 01</td><td><span class="dim">—</span></td><td><span class="mini-tag ok">OK</span></td>`],
            [`<td class="mono-cell">40004</td><td>故障字</td><td class="num mono-cell">0</td><td class="num mono-cell">00 00</td><td><span class="dim">—</span></td><td><span class="mini-tag ok">OK</span></td>`],
            [`<td class="mono-cell">40005</td><td>温度</td><td class="num mono-cell">82</td><td class="num mono-cell">00 52</td><td><span class="warn">↗ 2.1%</span></td><td><span class="mini-tag warn">预警</span></td>`]
          ]
        )))}
      `,
      context: `
        ${card('选中点位','40005 · 温度',cardB(`
          <div class="split-visual"><div><div class="label">CURRENT</div><div class="big">82<span style="font-size:11px;color:var(--muted)"> °C</span></div><div class="desc">阈值 80 / 90 · 当前高于预警线</div><div class="bar"><span style="width:91%;background:var(--warn)"></span></div></div><div><div class="label">TREND · 60 s</div><div class="big">+2.1%</div><div class="desc">采样 60 · min 76 / max 83</div><div class="bar"><span style="width:66%"></span></div></div></div>
          <div class="spark" style="border-top:0;padding-top:7px"><div class="spark-h"><span>最近 60 s</span><span>1 Hz</span></div><svg viewBox="0 0 240 34" preserveAspectRatio="none"><path class="spark-line" d="M0 24 L24 22 L48 23 L72 18 L96 19 L120 16 L144 15 L168 13 L192 12 L216 10 L240 9" fill="none"/></svg></div>
        `))}
        ${card('阈值','2 ALERTS',cardB(`<div class="kv"><span class="k">预警</span><span class="v warn">> 80 °C</span><span class="k">严重</span><span class="v bad">> 90 °C</span><span class="k">冷却</span><span class="v">30 s</span></div>`))}
        ${eventsCard('事件流','LIVE',[['14:31:52','<b>轮询启动</b> · 10 pts','ok'],['14:32:18','<b>温度 82 °C</b> · 预警','warn'],['14:32:20','<b>快照保持</b> · 无写操作','']])}
      `
    };
  }

  function pageAutomation(){
    return {
      main: `
        ${card('规则列表','6 RULES · 5 RUN',cardB(`
          <div class="rule-list">
            <button class="rule-item"><span class="led"></span><span><b class="nm">采样快照归档</b><span class="sub">R-01 · 每 60 s → JSONL</span></span><span class="st">RUN</span></button>
            <button class="rule-item"><span class="led"></span><span><b class="nm">越界告警</b><span class="sub">R-02 · EX 02 → 事件流</span></span><span class="st">RUN</span></button>
            <button class="rule-item selected"><span class="led"></span><span><b class="nm">高温停机保护</b><span class="sub">R-03 · 温度 > 80 °C → 写 40002 = 0</span></span><span class="st">RUN</span></button>
            <button class="rule-item"><span class="led"></span><span><b class="nm">断线自动重连</b><span class="sub">R-04 · 链路丢失 → 重试 2 次</span></span><span class="st">RUN</span></button>
            <button class="rule-item"><span class="led"></span><span><b class="nm">日报归档</b><span class="sub">R-05 · 每日 23:55 → JSONL</span></span><span class="st">RUN</span></button>
            <button class="rule-item"><span class="led" style="background:var(--warn)"></span><span><b class="nm">告警聚合</b><span class="sub">R-06 · 5 分钟窗口</span></span><span class="st warn">PAUSE</span></button>
          </div>
        `))}
        ${card('规则详情','R-03 · 折叠',cardB(`
          <details class="fold">
            <summary>编辑规则参数 <span>展开后修改；默认不常驻</span></summary>
            <div class="fold-body">
              <div class="form">
                ${field('触发','温度 > 80 °C')} ${field('冷却','10','s')} ${select('执行方式','串行 · 失败即停')}
                ${field('动作 1','写 40002 = 0')} ${field('动作 2','等待 2 s')} ${field('动作 3','写 40003 = 2')}
              </div>
              ${formFoot('自动写操作必须有冷却与运行证据；禁用规则不会删除历史记录。', `<button class="btn" data-toast="规则已保存">保存</button><button class="btn primary" data-toast="规则已启用">${ico('sliders')}启用规则</button>`)}
            </div>
          </details>
        `))}
      `,
      context: `
        ${card('运行记录','TODAY 42',cardB(`<div class="events">
          <div class="ev ok"><span class="t">14:32:18</span><span class="d"></span><span class="tx"><b>R-03 触发</b> · 温度 82 °C</span></div>
          <div class="ev warn"><span class="t">14:32:11</span><span class="d"></span><span class="tx"><b>循环保护</b> · 12 次 / 10 s</span></div>
          <div class="ev ok"><span class="t">14:31:58</span><span class="d"></span><span class="tx"><b>R-04 重连</b> · 2 次后成功</span></div>
          <div class="ev"><span class="t">14:30:08</span><span class="d"></span><span class="tx"><b>R-05 归档</b> · 2.4 MB</span></div>
        </div>`))}
        ${card('安全边界','LOCAL',cardB(`<div class="tiny-note">自动写操作只在本机规则引擎执行；每条动作都有 cooling、超时和证据。无云端调度、无账号依赖。</div>`))}
        ${eventsCard('事件流','LIVE',[['14:32:11','<b>循环保护</b> · R-03','warn'],['14:32:18','<b>触发成功</b> · 写 40002','ok']])}
      `
    };
  }

  function pageScript(){
    return {
      main: `
        ${card('脚本编辑器','SCRIPT-01 · Python 3.13',`
          <div class="code-toolbar">${ico('terminal')}workspace/scripts/health_check.py<span class="spacer"></span><span>UTF-8 · LF</span><button class="btn" data-toast="已保存脚本">保存</button><button class="btn primary" data-toast="脚本已开始运行">${ico('play')}运行</button></div>
          <div class="code-editor"><div class="code-gutter">1<br>2<br>3<br>4<br>5<br>6<br>7<br>8<br>9<br>10<br>11<br>12<br>13<br>14<br>15</div><pre class="code-body"><span class="cm"># ProtoLink local health probe</span>
<span class="kw">from</span> protolink <span class="kw">import</span> client
<span class="kw">import</span> json, time

session = client.<span class="fn">tcp</span>(<span class="str">"192.168.1.10"</span>, <span class="num">502</span>)
session.<span class="fn">connect</span>(timeout=<span class="num">8</span>)
values = session.<span class="fn">read_holding</span>(<span class="num">40001</span>, count=<span class="num">10</span>)
<span class="kw">print</span>(json.<span class="fn">dumps</span>(values, ensure_ascii=<span class="kw">False</span>))

<span class="kw">for</span> point <span class="kw">in</span> values:
    <span class="kw">if</span> point[<span class="str">"name"</span>] == <span class="str">"temperature"</span>:
        <span class="kw">print</span>(<span class="str">"TEMP"</span>, point[<span class="str">"value"</span>], <span class="str">"°C"</span>)

session.<span class="fn">close</span>()</pre></div>
          ${footer('本机进程 · 无沙箱外联', `<span class="ok">● 就绪</span>`, 'Ctrl+Enter 运行')}
        `)}
        ${card('运行参数','RUN #S-024',cardB(`<div class="form">${field('超时','8','s')} ${select('网络外联','禁止')} ${select('失败策略','停止并保留输出')}</div>`))}
      `,
      context: `
        ${card('输出','STDOUT',cardB(`
          <div class="output-console"><div class="output-line"><span class="t">14:32:18</span><span class="l ok">RUN</span><span class="m">health_check.py · PID 12042</span></div><div class="output-line"><span class="t">14:32:18</span><span class="l ok">OUT</span><span class="m">{\"40001\":1200,\"40002\":255}</span></div><div class="output-line"><span class="t">14:32:18</span><span class="l ok">OUT</span><span class="m">TEMP 82 °C</span></div><div class="output-line"><span class="t">14:32:18</span><span class="l warn">WARN</span><span class="m">stdout 42 行 · 仍在追加</span></div></div>
        `))}
        ${card('运行时','LOCAL',cardB(`<div class="kv"><span class="k">进程</span><span class="v">PID 12042</span><span class="k">CPU</span><span class="v">42%</span><span class="k">内存</span><span class="v">38 MB</span><span class="k">外联</span><span class="v bad">禁止</span><span class="k">输出</span><span class="v">42 行</span></div>`))}
        ${eventsCard('事件流','LIVE',[['14:32:18','<b>脚本启动</b> · run #S-024','ok'],['14:32:18','<b>输出追加</b> · 42 行',''],['14:32:19','<b>完成</b> · 0 错误','ok']])}
      `
    };
  }

  function pageDataTools(){
    return {
      main: `
        ${card('工具目录','6 TOOLS',cardB(`<div class="tool-grid">
          <button class="tool-tile selected">${ico('code')}<div><b>HEX ↔ 文本</b><span>UTF-8 / ASCII / GBK</span></div></button>
          <button class="tool-tile">${ico('layers')}<div><b>字节序转换</b><span>ABCD / BADC / CDAB</span></div></button>
          <button class="tool-tile">${ico('chip')}<div><b>CRC 计算</b><span>CRC16 / CRC32</span></div></button>
          <button class="tool-tile">${ico('book')}<div><b>JSON 格式化</b><span>压缩 / 缩进 / 校验</span></div></button>
          <button class="tool-tile">${ico('chart')}<div><b>寄存器解码</b><span>UINT16 / FLOAT32</span></div></button>
          <button class="tool-tile">${ico('download')}<div><b>导出预览</b><span>JSONL / CSV</span></div></button>
        </div>`))}
        ${card('转换工作区','HEX → TEXT',cardB(`
          <div class="form" style="grid-template-columns:1fr 1fr">
            <div class="field"><label>输入 <span class="hint">HEX</span></label><div class="input" style="height:auto;min-height:70px;align-items:flex-start;padding:7px">00 04 00 00 00 03 01 83 02</div></div>
            <div class="field"><label>输出 <span class="hint">UTF-8</span></label><div class="input" style="height:auto;min-height:70px;align-items:flex-start;padding:7px">非法数据地址 · EX 02</div></div>
          </div>
          ${formFoot('转换只在内存中完成；导出时才落盘，输入不会被修改。', `<button class="btn" data-toast="已复制输出">${ico('copy')}复制</button><button class="btn primary" data-toast="转换完成">${ico('refresh')}转换</button>`)}
        `))}
      `,
      context: `
        ${card('输入来源','LOCAL',cardB(`<div class="kv"><span class="k">来源</span><span class="v">粘贴 · 本次会话</span><span class="k">编码</span><span class="v">HEX</span><span class="k">长度</span><span class="v">9 B</span><span class="k">校验</span><span class="v ok">合法</span><span class="k">写盘</span><span class="v">否</span></div>`))}
        ${card('历史','TODAY 6',cardB(`<div class="topic-tree"><div class="topic-row">${ico('code')}<span class="topic">HEX → TEXT</span><span class="qos">9 B</span><span class="cnt">14:32</span></div><div class="topic-row">${ico('layers')}<span class="topic">ABCD → BADC</span><span class="qos">20 B</span><span class="cnt">14:28</span></div><div class="topic-row">${ico('chip')}<span class="topic">CRC16 MODBUS</span><span class="qos">6 B</span><span class="cnt">14:21</span></div></div>`))}
        ${eventsCard('事件流','LOCAL',[['14:32:18','<b>转换完成</b> · 9 B','ok'],['14:31:58','<b>历史归档</b> · 6 条','']])}
      `
    };
  }

  function pageNetwork(){
    return {
      main: `
        ${card('本机接口','4 INTERFACES',cardB(`
          <div class="iface-row">${ico('globe')}<div><b>Ethernet 2</b><span>192.168.1.100 / 24 · 1 Gbps</span></div><span class="tag">ACTIVE</span></div>
          <div class="iface-row">${ico('wifi')}<div><b>Wi-Fi</b><span>172.20.10.2 / 28 · 866 Mbps</span></div><span class="tag">ACTIVE</span></div>
          <div class="iface-row">${ico('server')}<div><b>Loopback</b><span>127.0.0.1 / 8</span></div><span class="tag" style="color:var(--dim)">LOCAL</span></div>
          <div class="iface-row">${ico('layers')}<div><b>VPN / TUN</b><span>10.8.0.6 / 24</span></div><span class="tag" style="color:var(--warn)">MANUAL</span></div>
        `))}
        ${card('诊断结果','LAST 14:31',cardB(`<div class="diag-list">
          <div class="diag-row"><span class="mk">✓</span><div><b>本机接口</b><span class="sub">4 个接口 · 2 个活动</span></div><span class="rtt">—</span><span class="state">OK</span></div>
          <div class="diag-row"><span class="mk">✓</span><div><b>DNS 解析</b><span class="sub">broker.local → 192.168.1.10</span></div><span class="rtt">12 ms</span><span class="state">OK</span></div>
          <div class="diag-row"><span class="mk">✓</span><div><b>TCP 443</b><span class="sub">TLS 握手成功</span></div><span class="rtt">18 ms</span><span class="state">OK</span></div>
          <div class="diag-row"><span class="mk fail">×</span><div><b>TCP 1883</b><span class="sub">连接被远端拒绝</span></div><span class="rtt">8 ms</span><span class="state fail">FAIL</span></div>
          <div class="diag-row"><span class="mk">✓</span><div><b>UDP 502</b><span class="sub">回环响应 12 B</span></div><span class="rtt">6 ms</span><span class="state">OK</span></div>
        </div>`))}
      `,
      context: `
        ${card('诊断目标','NET-01',cardB(`<div class="form" style="grid-template-columns:1fr"><div class="field"><label>目标</label><div class="input">broker.local</div></div><div class="field"><label>探测项</label><div class="input">DNS · TCP · UDP</div></div></div><div class="form-foot"><span class="note">结果只在本机留存，不上传拓扑。</span><button class="btn primary" data-toast="诊断已开始">${ico('chart')}开始诊断</button></div>`))}
        ${card('结果详情','FAIL 1',cardB(`<div class="split-visual"><div><div class="label">DNS</div><div class="big">12<span style="font-size:10px;color:var(--muted)"> ms</span></div><div class="desc">broker.local → 192.168.1.10</div></div><div><div class="label">TCP 1883</div><div class="big" style="color:var(--red)">REFUSED</div><div class="desc">8 ms · 远端服务未启动</div></div></div>`))}
        ${eventsCard('事件流','LOCAL',[['14:31:42','<b>诊断开始</b> · broker.local',''],['14:31:42','<b>DNS 成功</b> · 12 ms','ok'],['14:31:43','<b>TCP 1883 拒绝</b> · 8 ms','warn']])}
      `
    };
  }

  /* ===== v5 data work surfaces ===== */
  function metricsCard(title, right, items){
    return card(title, right, cardB(`<div class="metrics">${items.map(([k,v,s,c=''])=>metric(k,v,s,c)).join('')}</div>`));
  }
  function sparkBlock(label, right, path){
    return `<div class="spark"><div class="spark-h"><span>${label}</span><span>${right}</span></div><svg viewBox="0 0 240 30" preserveAspectRatio="none"><path class="spark-line" d="${path}" fill="none"/></svg></div>`;
  }
  function sessionHealth(title, right, id, kind, items, spark){
    return card(title, right, cardB(`<div class="session-head"><span class="dot"></span><span class="id">${id}</span><span class="kind">${kind}</span></div>${kv(items)}${spark || ''}`));
  }

  function pageSerialV5(){
    const rows = [
      ['14:31:52.104','TX','写保持寄存器 40001 × 10','01 03 00 00 00 0A C5 CD','tx'],
      ['14:31:52.118','RX','响应 · 10 寄存器 / 20 B','01 03 14 04 B0 00 FF 00 01 00 02 00 03 00 04 00 05 00 06 00 07 00 08 00 09','rx'],
      ['14:32:08.552','TX','写单寄存器 40002 = 255','01 06 00 01 00 FF D8 3A','tx'],
      ['14:32:08.570','RX','写确认 · 40002 = 255','01 06 00 01 00 FF D8 3A','rx'],
      ['14:32:11.903','RX','异常响应 · 非法数据地址（EX 02）','01 83 02 C0 F1','err'],
      ['14:32:18.220','TX','读输入寄存器 30001 × 4','01 04 00 00 00 04 F1 C9','tx'],
      ['14:32:18.236','RX','响应 · 4 寄存器 / 8 B','01 04 08 00 01 00 02 00 03 00 04','rx'],
      ['14:32:20.100','SYS','定时发送待命 · 间隔 1,000 ms · 次数 0','—','sys'],
      ['14:32:21.001','SYS','预设已加载：AT 指令','—','sys']
    ];
    return {main:`
      <div class="serial-strip">
        <span class="dot"></span><b>COM3</b><span>9600 8N1 · 无流控</span><span class="tag">OPEN</span>
        <span class="spacer"></span>
        <span class="stat"><em>接收</em> 18,240</span><span class="stat"><em>发送</em> 842</span><span class="stat"><em>错误</em> 1</span><span class="stat warn"><em>缓冲</em> 184,320 / 50,000</span>
      </div>
      ${card('接收区','COM3 · 最近 60 s',`
        <div class="rx-console both" id="serialRx">
          <div class="rx-toolbar">
            <div class="seg" role="group" aria-label="接收显示格式">
              <button type="button" data-rx-view="hex">HEX</button><button type="button" data-rx-view="str">STR</button><button type="button" class="on" data-rx-view="both">双栏</button>
            </div>
            <button class="mini-btn on" type="button" data-v6-switch>时间戳</button>
            <button class="mini-btn on" type="button" data-v6-switch>自动滚动</button>
            <button class="mini-btn" type="button" data-toast="视图已暂停，后台继续接收">暂停</button>
            <button class="mini-btn" type="button" data-toast="已复制当前接收内容">复制</button>
            <span class="spacer"></span>
            <input class="rx-search" type="text" placeholder="查找帧 / 地址 / 内容" aria-label="查找接收内容">
            <button class="mini-btn" type="button" data-toast="已清空接收视图（原始证据未删）">清屏</button>
            <button class="mini-btn" type="button" data-toast="接收日志已导出">保存</button>
          </div>
          <div class="rx-scroll">${rows.map(([t,d,text,hex,c])=>`<div class="rx-row ${c}"><span class="t">${t}</span><span class="d">${d}</span><div class="payload"><span class="textline">${text}</span><span class="hexline">${hex}</span></div></div>`).join('')}</div>
          <details class="rx-stats">
            <summary><b>帧统计</b><span>接收 18,240 · 发送 842 · CRC 1</span></summary>
            <div class="stats-body"><div><span>接收帧</span><b>18,240</b></div><div><span>发送帧</span><b>842</b></div><div><span>平均间隔</span><b>18.4 ms</b></div><div><span>异常</span><b class="bad">1</b></div><div><span>接收字节</span><b>184,320</b></div><div><span>发送字节</span><b>8,420</b></div><div><span>写入缓冲</span><b>184,320 / 50,000</b></div><div><span>最近错误</span><b class="warn">CRC · 已隔离</b></div></div>
          </details>
        </div>
      `)}
      <section class="send-console" aria-label="发送控制台">
        <div class="send-toolbar">
          <div class="seg" role="group" aria-label="发送格式"><button type="button" class="on" data-send-fmt="hex">HEX</button><button type="button" data-send-fmt="str">STR</button></div>
          <span class="opt">编码 <b>UTF-8</b></span><span class="opt">行尾 <b>CRLF</b></span><span class="opt">校验 <b>None</b></span>
          <span class="spacer"></span>
          <button class="tool" type="button" data-toast="DTR 已切换">DTR</button><button class="tool" type="button" data-toast="RTS 已切换">RTS</button><button class="tool" type="button" data-toast="打开文件发送">文件</button><button class="tool" type="button" data-toast="当前帧已存为预设">存为预设</button>
        </div>
        <div class="send-entry">
          <div class="input"><span class="mode" id="sendFmtBadge">HEX</span><span id="serialSendText">01 03 00 00 00 0A</span></div>
          <button class="btn primary go" type="button" data-toast="已发送当前帧">发送 <kbd>↵</kbd></button>
        </div>
        <div class="send-meta"><span>7 B · 预计写入 2 ms</span><span class="ok">● 端口可写</span><span>最近发送 14:32:18.220</span><span>队列 0</span></div>
        <details class="send-panel">
          <summary><svg class="ico"><use href="#i-clock"/></svg><b>定时发送</b><span>间隔 1,000 ms · 次数 0 · 未启用</span><span class="tag">OFF</span></summary>
          <div class="panel-body">
            <div class="panel-grid"><div class="mini-field"><span>间隔</span><b>1,000 ms</b></div><div class="mini-field"><span>次数</span><b>0 = 无限</b></div><div class="mini-field"><span>启动延迟</span><b>0 ms</b></div><div class="mini-field"><span>结束动作</span><b>停止</b></div></div>
            <div class="panel-foot"><span>下一次 14:32:20.100 · 已发送 842 次</span><span class="spacer"></span><button class="btn" type="button" data-toast="定时发送已启动">开始定时</button><button class="btn ghost" type="button" data-toast="定时发送已停止">停止</button></div>
          </div>
        </details>
        <details class="send-panel">
          <summary><svg class="ico"><use href="#i-layers"/></svg><b>顺序发送</b><span>3 步 · 循环 0 次 · 预计 1.1 s</span><span class="tag">IDLE</span></summary>
          <div class="panel-body">
            <div class="seq-mini"><div class="seq-row"><span class="n">01</span><span class="p">01 03 00 00 00 0A</span><span class="delay">+200 ms</span><span class="kind">等响应</span></div><div class="seq-row"><span class="n">02</span><span class="p">01 03 00 01 00 02</span><span class="delay">+100 ms</span><span class="kind">等响应</span></div><div class="seq-row"><span class="n">03</span><span class="p">01 06 00 02 00 FF</span><span class="delay">+500 ms</span><span class="kind">不等</span></div></div>
            <div class="panel-foot"><span>每步可设置延时、等待响应与失败策略</span><span class="spacer"></span><button class="btn" type="button" data-toast="顺序发送已启动">开始顺序</button><button class="btn ghost" type="button" data-toast="已打开序列编辑弹框">编辑序列</button></div>
          </div>
        </details>
        <div class="preset-strip"><span class="lab">快捷预设</span><button type="button" data-preset="AT">AT</button><button type="button" data-preset="01 03 00 00 00 0A">Modbus 读</button><button type="button" data-preset="01 06 00 02 00 FF">写 40002=255</button><button type="button" data-preset="48 65 6C 6C 6F">心跳帧</button><span class="spacer"></span><button class="manage" type="button" data-toast="预设管理弹框">管理预设</button></div>
      </section>
    `, context:`
      ${card('运行状态','COM3 · 已打开',cardB(`
        <div class="status-line"><span class="dot"></span><b>COM3</b><span>CP210x · 9600 8N1</span><span class="spacer"></span><span class="tag">OPEN</span></div>
        <details class="status-fold" open><summary><b>链路</b><span class="sum">02:14:36</span></summary><div class="fold-body">${kv([['端口','COM3 · USB-SERIAL'],['参数','9600 8N1 · 无流控'],['占用','本会话独占'],['驱动','Silicon Labs CP210x']])}</div></details>
        <details class="status-fold"><summary><b>流量与缓冲</b><span class="sum">184k / 50k</span></summary><div class="fold-body">${kv([['接收','18,240 帧 · 184,320 B'],['发送','842 帧 · 8,420 B'],['平均间隔','18.4 ms'],['写入缓冲','184,320 / 50,000']])}</div></details>
        <details class="status-fold"><summary><b>错误与重试</b><span class="sum">CRC 1 · 已隔离</span></summary><div class="fold-body">${kv([['CRC','1 · 已隔离'],['校验位','0'],['溢出','0'],['重试','0 / 2']])}</div></details>
        <details class="status-fold"><summary><b>发送与定时</b><span class="sum">队列 0 · 定时关闭</span></summary><div class="fold-body">${kv([['队列','0 · 无等待'],['下次定时','14:32:20.100'],['序列','3 步 · IDLE'],['预设','12 条']])}</div></details>
        <details class="status-fold"><summary><b>预设库</b><span class="sum">12 条 · 最近 AT</span></summary><div class="fold-body">${kv([['最近使用','AT'],['Modbus','01 03 00 00 00 0A'],['写入','01 06 00 02 00 FF'],['导入','JSON / 文本']])}</div></details>
        <details class="status-fold"><summary><b>最近事件</b><span class="sum">14:32:18</span></summary><div class="fold-body">${kv([['14:31:52','串口打开 · COM3'],['14:32:08','写单寄存器 · 40002 = 255'],['14:32:11','异常响应 02 · 地址越界'],['14:32:18','轮询恢复 · CRC OK']])}</div></details>
      `),'status-card')}
    `};
  }


  function pageModbusRtuV5(){
    return {main:`
      ${metricsCard('轮询脉搏','UNIT 1 · 1 Hz',[
        ['POLL SUCCESS','99.8 <small>%</small>','今日 1,284 次','accent'],['RTT','18 <small>ms</small>','P95 24 ms',''],
        ['POINTS','10','40001 → 40010',''],['EXCEPTIONS','1','EX 02 · 已记录','warn']])}
      ${card('寄存器快照','10 pts · 1 Hz',cardB(table(['地址','名称','DEC','HEX','趋势','状态'],[
        `<td class="mono-cell">40001</td><td>母线电压</td><td class="num mono-cell">1,200</td><td class="num mono-cell">04 B0</td><td><span class="ok-text">↗ 0.2%</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40002</td><td>输出电流</td><td class="num mono-cell">255</td><td class="num mono-cell">00 FF</td><td><span class="dim">→ 0.0%</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40003</td><td>设备状态</td><td class="num mono-cell">1</td><td class="num mono-cell">00 01</td><td><span class="dim">—</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40004</td><td>故障字</td><td class="num mono-cell">0</td><td class="num mono-cell">00 00</td><td><span class="dim">—</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40005</td><td>温度</td><td class="num mono-cell">82</td><td class="num mono-cell">00 52</td><td><span class="warn">↗ 2.1%</span></td><td><span class="mini-tag warn">预警</span></td>`
      ])))}
      ${card('事务时序','LAST 4',cardB(stream([
        ['14:32:18.220','TX','01 03 00 00 00 0A C5 CD','tx'],['14:32:18.238','RX','01 03 14 04 B0 00 FF …','rx'],
        ['14:32:18.240','SYS','CRC OK · 20 B · 18 ms','sys'],['14:32:19.220','SYS','下一次轮询 · 1,000 ms','sys'],
        ['14:32:20.220','SYS','帧完整 · 重试 0 / 2','sys']
      ]) + footer('CRC16 自动计算 · 失败重试 2 次','<span class="ok">● 帧完整性正常</span>','1 Hz')))}
    `, context:`
      ${sessionHealth('从站健康','UNIT 1','COM3','RTU MASTER',[['从站 ID','1'],['波特率','9600 8N1'],['功能码','03 · 读保持寄存器'],['最近响应','14:32:18.238'],['RTT','18 ms','ok'],['重试','0 / 2'],['CRC 错误','1','warn'],['缓冲','184,320 / 50,000']],sparkBlock('响应间隔 · 最近 60 s','min 16 / max 24','M0 22 L24 18 L48 21 L72 16 L96 19 L120 14 L144 20 L168 17 L192 15 L216 19 L240 16'))}
      ${card('帧完整性','CRC / FRAME',cardB(`<div class="data-strip"><div><span>CRC OK</span><b class="ok">1,283</b></div><div><span>CRC ERR</span><b class="bad">1</b></div><div><span>RETRY</span><b>0</b></div><div><span>TIMEOUT</span><b>1</b></div></div><div class="data-quiet" style="margin-top:7px">异常帧保留原始字节；不会因为解析失败而从证据链中消失。</div>`))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>串口打开</b> · COM3','ok'],['14:32:08','<b>写单寄存器</b> · 40002','ok'],['14:32:11','<b>异常响应 02</b> · 地址越界','warn'],['14:32:18','<b>轮询恢复</b> · CRC OK','ok']])}
    `};
  }

  function pageModbusTcpV5(){
    return {main:`
      ${metricsCard('链路与轮询','TCP-C-01 · UNIT 1',[
        ['RTT','12 <small>ms</small>','P95 18 ms','accent'],['POLL SUCCESS','99.9 <small>%</small>','今日 2,104 次',''],
        ['REGISTERS','10','40001 → 40010',''],['EXCEPTIONS','1','EX 02 · 已记录','warn']])}
      ${card('实时寄存器','10 pts · 1 Hz',cardB(table(['地址','名称','DEC','HEX','趋势','更新'],[
        `<td class="mono-cell">40001</td><td>母线电压</td><td class="num mono-cell">1,200</td><td class="num mono-cell">04 B0</td><td><span class="ok-text">↗ 0.2%</span></td><td class="dim">14:32:18.220</td>`,
        `<td class="mono-cell">40002</td><td>输出电流</td><td class="num mono-cell">255</td><td class="num mono-cell">00 FF</td><td><span class="dim">→ 0.0%</span></td><td class="dim">14:32:18.220</td>`,
        `<td class="mono-cell">40003</td><td>设备状态</td><td class="num mono-cell">1</td><td class="num mono-cell">00 01</td><td><span class="dim">—</span></td><td class="dim">14:32:18.220</td>`,
        `<td class="mono-cell">40004</td><td>故障字</td><td class="num mono-cell">0</td><td class="num mono-cell">00 00</td><td><span class="dim">—</span></td><td class="dim">14:32:18.220</td>`,
        `<td class="mono-cell">40005</td><td>温度</td><td class="num mono-cell">82</td><td class="num mono-cell">00 52</td><td><span class="warn">↗ 2.1%</span></td><td class="dim">14:32:18.220</td>`
      ])))}
      ${card('事务记录','LAST 5',cardB(table(['时间','事务','类型','耗时','结果'],[
        `<td class="mono-cell">14:32:18.238</td><td class="mono-cell">#132</td><td>读保持寄存器 40001 × 10</td><td class="mono-cell">12 ms</td><td><span class="mini-tag ok">成功</span></td>`,
        `<td class="mono-cell">14:32:11.903</td><td class="mono-cell">#131</td><td>写单寄存器 40002 = 255</td><td class="mono-cell">9 ms</td><td><span class="mini-tag warn">EX 02</span></td>`,
        `<td class="mono-cell">14:32:08.570</td><td class="mono-cell">#130</td><td>读保持寄存器 40003 × 3</td><td class="mono-cell">11 ms</td><td><span class="mini-tag ok">成功</span></td>`,
        `<td class="mono-cell">14:32:18.220</td><td class="mono-cell">#133</td><td>读输入寄存器 30001 × 4</td><td class="mono-cell">—</td><td><span class="mini-tag">待响应</span></td>`
      ])))}
    `, context:`
      ${sessionHealth('会话健康','TCP-C-01','TCP-C-01','TCP CLIENT',[['本地','192.168.1.100:53422'],['远端','192.168.1.10:502'],['单元标识','1'],['往返延迟','12 ms','ok'],['收发帧','92,160 / 92,160'],['异常响应','1','bad'],['运行 / 缓冲','02:14:36 / 50,000'],['内存','84% · 512 MB','warn']],sparkBlock('RTT · 最近 60 s','min 9 / max 31','M0 22 L12 19 L24 20 L36 14 L48 17 L60 12 L72 15 L84 10 L96 16 L108 13 L120 18 L132 11 L144 14 L156 9 L168 13 L180 16 L192 12 L204 15 L216 10 L228 12 L240 14'))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>会话建立</b> · 192.168.1.10:502','ok'],['14:32:08','<b>写入成功</b> · 40002 = 255','ok'],['14:32:11','<b>异常响应 02</b> · 非法数据地址','warn'],['14:32:18','<b>轮询恢复</b> · 20 B / 12 ms','ok']])}
    `};
  }

  function pageMqttClientV5(){
    return {main:`
      ${metricsCard('消息脉搏','MQTT-C-01 · TLS',[
        ['MSG / MIN','184','↑ 正常 · 60 s','accent'],['TOPICS','3','全部订阅活跃',''],
        ['QOS BACKLOG','0','QoS 1 · 无积压',''],['RECONNECT','1','14:30 · 已恢复','warn']])}
      ${card('订阅与主题','3 TOPICS',cardB(table(['主题','QoS','最近消息','状态'],[
        `<td class="mono-cell">factory/line1/telemetry</td><td class="mono-cell">1</td><td class="mono-cell">14:32:18.220</td><td><span class="mini-tag ok">活跃</span></td>`,
        `<td class="mono-cell">factory/line1/alerts</td><td class="mono-cell">1</td><td class="mono-cell">14:32:11.903</td><td><span class="mini-tag warn">重连 1</span></td>`,
        `<td class="mono-cell">factory/line1/commands</td><td class="mono-cell">0</td><td class="mono-cell">14:31:58.220</td><td><span class="mini-tag ok">活跃</span></td>`
      ])))}
      ${card('消息流','184 msg / min',`${stream([
        ['14:32:18.220','IN','factory/line1/telemetry · {"v":1200,"i":255}','rx'],['14:32:18.201','OUT','factory/line1/commands · {"cmd":"read"}','tx'],
        ['14:32:11.903','IN','factory/line1/alerts · {"code":"EX02"}','err'],['14:31:58.220','SYS','QoS 1 · keepalive 30 s · 无离线积压','sys']
      ])}<div class="composer"><span class="mode">JSON</span><div class="input">{"cmd":"read","addr":40001}</div><button class="btn primary" data-toast="已发布到 commands">${ico('bolt')}发布</button></div>`)}
    `, context:`
      ${sessionHealth('连接健康','MQTT-C-01','MQTT-C-01','MQTT / TLS',[['Broker','broker.local:8883'],['TLS','1.3 · 证书有效','ok'],['Client ID','protolink-01'],['Keepalive','30 s'],['Clean session','否 · 保留订阅'],['订阅','3'],['QoS 积压','0'],['重连','1 · 14:30','warn']],sparkBlock('消息速率 · 最近 60 s','min 142 / max 212','M0 18 L24 14 L48 22 L72 16 L96 12 L120 20 L144 9 L168 17 L192 13 L216 11 L240 15'))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>Broker 连接</b> · TLS 1.3','ok'],['14:32:11','<b>告警主题</b> · EX02','warn'],['14:32:18','<b>遥测恢复</b> · 184 msg/min','ok']])}
    `};
  }

  function pageMqttServerV5(){
    return {main:`
      ${metricsCard('Broker 脉搏','MQTT-S-01 · 1883',[
        ['CLIENTS','3','全部已连接','accent'],['RETAINED','8','主题树索引',''],
        ['QUEUE','0','无慢客户端积压',''],['REFUSED','0','今日拒绝 0','']])}
      ${card('客户端','3 CONNECTED',cardB(table(['Client ID','地址','订阅','QoS','最近活动'],[
        `<td class="mono-cell">pl-01</td><td class="mono-cell">192.168.1.100</td><td>3</td><td class="mono-cell">1</td><td class="mono-cell">14:32:18.220</td>`,
        `<td class="mono-cell">edge-02</td><td class="mono-cell">192.168.1.101</td><td>1</td><td class="mono-cell">1</td><td class="mono-cell">14:32:11.903</td>`,
        `<td class="mono-cell">edge-03</td><td class="mono-cell">192.168.1.102</td><td>2</td><td class="mono-cell">1</td><td class="mono-cell">14:31:58.220</td>`
      ])))}
      ${card('主题树','RETAINED 8',cardB(`<div class="topic-tree">
        <div class="topic-row">${ico('layers')}<span class="topic">factory/line1/telemetry</span><span class="qos">QoS 1</span><span class="cnt">3 clients</span></div>
        <div class="topic-row">${ico('layers')}<span class="topic">factory/line1/alerts</span><span class="qos">QoS 1</span><span class="cnt">1 retained</span></div>
        <div class="topic-row">${ico('layers')}<span class="topic">factory/line1/commands</span><span class="qos">QoS 0</span><span class="cnt">0 retained</span></div>
        <div class="topic-row">${ico('layers')}<span class="topic">factory/line2/telemetry</span><span class="qos">QoS 1</span><span class="cnt">2 clients</span></div>
      </div>`))}
    `, context:`
      ${sessionHealth('监听健康','MQTT-S-01','MQTT-S-01','MQTT BROKER',[['绑定','0.0.0.0:1883'],['运行时长','02:14:36'],['最大客户端','50'],['认证','本机用户库'],['TLS','关闭 · 内网'],['保留消息','8'],['拒绝','0'],['慢队列','0']])}
      ${card('保留消息','8',cardB(`<div class="topic-tree"><div class="topic-row">${ico('inbox')}<span class="topic">line1/status</span><span class="qos">JSON</span><span class="cnt">14:32:18</span></div><div class="topic-row">${ico('inbox')}<span class="topic">line1/alarm</span><span class="qos">JSON</span><span class="cnt">14:32:11</span></div></div>`))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>监听器启动</b> · 0.0.0.0:1883','ok'],['14:32:08','<b>pl-01 CONNECT</b> · TLS 关闭','ok'],['14:32:11','<b>慢队列预警</b> · edge-02','warn'],['14:32:18','<b>合并完成</b> · 0 refused','ok']])}
    `};
  }

  function pageTcpClientV5(){
    return {main:`
      ${metricsCard('链路脉搏','TCP-C-02 · 8 ms',[
        ['RTT','8 <small>ms</small>','P95 14 ms','accent'],['RX','92,160','帧 · 2.4 MB',''],
        ['TX','1,284','帧 · 24 KB',''],['RECONNECT','0','本会话无重连','']])}
      ${card('双向流','RX 92,160 · TX 1,284',`${stream([
        ['14:31:52.118','RX','00 01 00 00 00 14 01 03 14 04 B0 …','rx'],['14:32:08.570','RX','00 03 00 00 00 06 01 06 00 01 00 FF','rx'],
        ['14:32:11.903','RX','00 04 00 00 00 03 01 83 02','err'],['14:32:18.238','RX','00 06 00 00 00 0D 01 03 06 00 01 …','rx'],
        ['14:32:18.240','SYS','接收缓冲 50,000 · 视图跟随','sys']
      ])}<div class="composer"><span class="mode">HEX</span><div class="input">00 06 00 00 00 06 01 04 00 00 00 04</div><button class="btn" data-toast="已复制帧">${ico('copy')}复制</button><button class="btn primary" data-toast="已发送 TCP 帧">${ico('bolt')}发送</button></div>`)}
      ${card('连接质量','LAST 60 s',cardB(`<div class="data-strip"><div><span>CONNECTED</span><b>02:14:36</b></div><div><span>KEEPALIVE</span><b>ON</b></div><div><span>NAGLE</span><b>OFF</b></div><div><span>LAST ERROR</span><b class="ok">NONE</b></div></div><div class="data-quiet" style="margin-top:7px">连接断开只影响当前 socket；原始帧与发送队列保留在会话证据中。</div>`))}
    `, context:`
      ${sessionHealth('会话健康','TCP-C-02','TCP-C-02','TCP CLIENT',[['本地','192.168.1.100:53422'],['远端','192.168.1.10:9000'],['RTT','8 ms','ok'],['RX','92,160 帧'],['TX','1,284 帧'],['重连','0'],['缓冲','184,320 / 50,000'],['内存','84%','warn']],sparkBlock('RTT · 最近 60 s','min 6 / max 19','M0 21 L24 16 L48 18 L72 12 L96 15 L120 10 L144 14 L168 9 L192 12 L216 8 L240 11'))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>TCP 连接</b> · 8 ms','ok'],['14:32:08','<b>发送成功</b> · 12 B','ok'],['14:32:11','<b>远端拒绝</b> · EX 02','warn'],['14:32:18','<b>接收恢复</b> · 20 B','ok']])}
    `};
  }

  function pageTcpServerV5(){
    return {main:`
      ${metricsCard('监听脉搏','TCP-S-01 · 9000',[
        ['CLIENTS','4','全部活跃','accent'],['ACCEPTED','4','今日接入',''],
        ['REFUSED','1','空闲上限','warn'],['TX','4.8 <small>k</small>','广播 / 单发','']])}
      ${card('客户端连接','4 CONNECTED',cardB(table(['客户端','远端地址','连接时长','RX / TX','状态'],[
        `<td class="mono-cell">#01</td><td class="mono-cell">192.168.1.100:53422</td><td class="mono-cell">02:14:36</td><td class="mono-cell">92k / 1.2k</td><td><span class="mini-tag ok">活跃</span></td>`,
        `<td class="mono-cell">#02</td><td class="mono-cell">192.168.1.101:53423</td><td class="mono-cell">00:42:18</td><td class="mono-cell">12k / 3.4k</td><td><span class="mini-tag ok">活跃</span></td>`,
        `<td class="mono-cell">#03</td><td class="mono-cell">192.168.1.102:53424</td><td class="mono-cell">00:08:09</td><td class="mono-cell">4k / 120</td><td><span class="mini-tag warn">慢</span></td>`,
        `<td class="mono-cell">#04</td><td class="mono-cell">192.168.1.103:53425</td><td class="mono-cell">00:02:44</td><td class="mono-cell">1k / 20</td><td><span class="mini-tag ok">活跃</span></td>`
      ])))}
      ${card('广播记录','LAST 4',cardB(table(['时间','目标','载荷','结果','耗时'],[
        `<td class="mono-cell">14:32:18</td><td class="mono-cell">4 clients</td><td class="mono-cell">{"cmd":"sync","seq":1284}</td><td><span class="mini-tag ok">4 / 4</span></td><td class="mono-cell">6 ms</td>`,
        `<td class="mono-cell">14:32:11</td><td class="mono-cell">#03</td><td class="mono-cell">1,200 条积压</td><td><span class="mini-tag warn">慢队列</span></td><td class="mono-cell">1.2 s</td>`,
        `<td class="mono-cell">14:31:58</td><td class="mono-cell">4 clients</td><td class="mono-cell">{"cmd":"ping"}</td><td><span class="mini-tag ok">4 / 4</span></td><td class="mono-cell">4 ms</td>`
      ])))}
    `, context:`
      ${sessionHealth('监听健康','TCP-S-01','TCP-S-01','TCP SERVER',[['绑定','0.0.0.0:9000'],['最大连接','50'],['空闲超时','30 s'],['接受策略','先到先服务'],['Keepalive','开启'],['慢队列','1 client','warn'],['最近错误','0'],['运行','02:14:36']])}
      ${card('接入与背压','HEALTH',cardB(`<div class="data-strip"><div><span>ACCEPTED</span><b>4</b></div><div><span>REFUSED</span><b class="bad">1</b></div><div><span>QUEUE</span><b>1</b></div><div><span>DRAIN</span><b class="ok">OK</b></div></div><div class="data-quiet" style="margin-top:7px">1 次拒绝来自空闲连接上限；广播结果按客户端逐条记录，慢客户端不静默丢弃。</div>`))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>监听器启动</b> · 0.0.0.0:9000','ok'],['14:32:08','<b>#03 慢队列</b> · 1,200 条','warn'],['14:32:18','<b>广播完成</b> · 4/4','ok']])}
    `};
  }

  function pageUdpV5(){
    return {main:`
      ${metricsCard('数据报脉搏','UDP-502 · 0.0.0.0:502',[
        ['RX','6,204','数据报 · 60 s','accent'],['TX','842','应答 / 主动发送',''],
        ['LOSS','0','无缺失 · 无乱序',''],['ENDPOINTS','6','最近 5 分钟','']])}
      ${card('数据报流','RX 6,204 · LOSS 0',`${stream([
        ['14:31:52.118','RX','from 192.168.1.101:502 · 12 B · seq 1284','rx'],['14:32:08.570','RX','from 192.168.1.102:502 · 20 B · seq 1285','rx'],
        ['14:32:11.903','RX','from 192.168.1.101:502 · 4 B · malformed','err'],['14:32:18.238','SYS','无连接 · 按来源端点分组 · 60 s 窗口','sys']
      ])}<div class="composer"><span class="mode">HEX</span><div class="input">00 04 00 00 00 03 01 83 02</div><button class="btn" data-toast="已复制数据报">${ico('copy')}复制</button><button class="btn primary" data-toast="数据报已发送">${ico('bolt')}发送</button></div>`)}
      ${card('来源端点','6 ENDPOINTS',cardB(table(['端点','数据报','字节','最近活动'],[
        `<td class="mono-cell">192.168.1.101:502</td><td class="num mono-cell">4,120</td><td class="num mono-cell">48 KB</td><td class="mono-cell">14:32:18</td>`,
        `<td class="mono-cell">192.168.1.102:502</td><td class="num mono-cell">1,842</td><td class="num mono-cell">18 KB</td><td class="mono-cell">14:32:08</td>`,
        `<td class="mono-cell">192.168.1.103:502</td><td class="num mono-cell">242</td><td class="num mono-cell">2.4 KB</td><td class="mono-cell">14:31:48</td>`
      ])))}
    `, context:`
      ${sessionHealth('绑定健康','UDP-502','UDP-502','UDP SOCKET',[['绑定','0.0.0.0:502'],['状态','已绑定 · 常驻'],['接收','6,204'],['发送','842'],['丢包','0','ok'],['乱序','0'],['端点','6'],['缓冲','50,000']],sparkBlock('数据报速率 · 最近 60 s','min 84 / max 132','M0 20 L24 16 L48 18 L72 13 L96 21 L120 15 L144 19 L168 14 L192 22 L216 17 L240 20'))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>端口绑定</b> · 0.0.0.0:502','ok'],['14:32:11','<b>格式异常</b> · 4 B datagram','warn'],['14:32:18','<b>接收恢复</b> · LOSS 0','ok']])}
    `};
  }

  function pageRegisterMonitorV5(){
    return {main:`
      ${metricsCard('监视脉搏','TCP-C-01 · 1 Hz',[
        ['POINTS','10','40001 → 40010','accent'],['REFRESH','1 <small>Hz</small>','最近 14:32:18',''],
        ['ALERTS','2','温度 / 故障字','warn'],['RTT','12 <small>ms</small>','P95 18 ms','']])}
      ${card('实时点位','10 pts · 1 Hz',cardB(table(['地址','名称','值','HEX','趋势','状态'],[
        `<td class="mono-cell">40001</td><td>母线电压</td><td class="num mono-cell">1,200</td><td class="num mono-cell">04 B0</td><td><span class="ok-text">↗ 0.2%</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40002</td><td>输出电流</td><td class="num mono-cell">255</td><td class="num mono-cell">00 FF</td><td><span class="dim">→ 0.0%</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40003</td><td>设备状态</td><td class="num mono-cell">1</td><td class="num mono-cell">00 01</td><td><span class="dim">—</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40004</td><td>故障字</td><td class="num mono-cell">0</td><td class="num mono-cell">00 00</td><td><span class="dim">—</span></td><td><span class="mini-tag ok">OK</span></td>`,
        `<td class="mono-cell">40005</td><td>温度</td><td class="num mono-cell">82</td><td class="num mono-cell">00 52</td><td><span class="warn">↗ 2.1%</span></td><td><span class="mini-tag warn">预警</span></td>`
      ])))}
      ${card('温度趋势 · 40005','LAST 60 s',cardB(`<div class="split-visual"><div><div class="label">CURRENT</div><div class="big">82<span style="font-size:11px;color:var(--muted)"> °C</span></div><div class="desc">阈值 80 / 90 · 当前高于预警线</div><div class="bar"><span style="width:91%;background:var(--warn)"></span></div></div><div><div class="label">TREND</div><div class="big">+2.1%</div><div class="desc">采样 60 · min 76 / max 83</div></div></div>${sparkBlock('最近 60 s','1 Hz','M0 24 L24 22 L48 23 L72 18 L96 19 L120 16 L144 15 L168 13 L192 12 L216 10 L240 9')}`))}
    `, context:`
      ${sessionHealth('轮询健康','TCP-C-01','TCP-C-01','REGISTER MONITOR',[['会话','TCP-C-01 · 192.168.1.10:502'],['起始地址','40001'],['点位','10'],['字节序','ABCD · 大端'],['轮询','1,000 ms'],['异常策略','保留上次值'],['最近更新','14:32:18'],['异常','1 · EX 02','warn']])}
      ${card('阈值','2 ALERTS',cardB(`<div class="kv"><span class="k">预警</span><span class="v warn">> 80 °C</span><span class="k">严重</span><span class="v bad">> 90 °C</span><span class="k">冷却</span><span class="v">30 s</span><span class="k">动作</span><span class="v">仅记录 · 不自动写</span></div>`))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>轮询启动</b> · 10 pts','ok'],['14:32:18','<b>温度 82 °C</b> · 预警','warn'],['14:32:20','<b>快照保持</b> · 无写操作','']])}
    `};
  }

  function pageAutomationV5(){
    return {main:`
      ${metricsCard('规则引擎','6 RULES · 5 RUN',[
        ['RULES','6','5 运行 / 1 暂停','accent'],['RUN TODAY','42','全部本机执行',''],
        ['FAILURES','0','今日无失败',''],['LOOP GUARD','1','已拦截 · 12/10s','warn']])}
      ${card('规则健康','6 RULES · 5 RUN',cardB(`<div class="rule-list compact">
        <button class="rule-item"><span class="led"></span><span><b class="nm">采样快照归档</b><span class="sub">R-01 · 每 60 s → JSONL · 今日 18 次</span></span><span class="st">RUN</span></button>
        <button class="rule-item"><span class="led"></span><span><b class="nm">越界告警</b><span class="sub">R-02 · EX 02 → 事件流 · 今日 1 次</span></span><span class="st">RUN</span></button>
        <button class="rule-item selected"><span class="led"></span><span><b class="nm">高温停机保护</b><span class="sub">R-03 · 温度 > 80 °C → 写 40002 = 0 · 今日 1 次</span></span><span class="st">RUN</span></button>
        <button class="rule-item"><span class="led"></span><span><b class="nm">断线自动重连</b><span class="sub">R-04 · 链路丢失 → 重试 2 次 · 今日 2 次</span></span><span class="st">RUN</span></button>
        <button class="rule-item"><span class="led"></span><span><b class="nm">日报归档</b><span class="sub">R-05 · 每日 23:55 → JSONL · 今日 0 次</span></span><span class="st">RUN</span></button>
        <button class="rule-item"><span class="led" style="background:var(--warn)"></span><span><b class="nm">告警聚合</b><span class="sub">R-06 · 5 分钟窗口 · 已暂停</span></span><span class="st warn">PAUSE</span></button>
      </div>`))}
      ${card('运行记录','TODAY 42',cardB(table(['时间','规则','触发','动作','结果'],[
        `<td class="mono-cell">14:32:18</td><td>R-03</td><td>温度 82 °C</td><td>写 40002 = 0</td><td><span class="mini-tag ok">成功</span></td>`,
        `<td class="mono-cell">14:32:11</td><td>R-03</td><td>12 次 / 10 s</td><td>循环保护拦截</td><td><span class="mini-tag warn">已拦截</span></td>`,
        `<td class="mono-cell">14:31:58</td><td>R-04</td><td>链路丢失</td><td>重连 2 次</td><td><span class="mini-tag ok">恢复</span></td>`,
        `<td class="mono-cell">14:30:08</td><td>R-05</td><td>每日归档</td><td>JSONL · 2.4 MB</td><td><span class="mini-tag ok">成功</span></td>`
      ])))}
    `, context:`
      ${sessionHealth('执行健康','RULE-ENGINE','RULE-ENGINE','LOCAL',[['启用','5 / 6'],['今日运行','42'],['最近失败','无','ok'],['循环保护','1 次','warn'],['冷却','10 s'],['执行方式','串行 · 失败即停'],['证据','run log · JSONL'],['云端','无依赖']])}
      ${eventsCard('事件流','LIVE',[['14:32:11','<b>循环保护</b> · R-03','warn'],['14:32:18','<b>触发成功</b> · 写 40002','ok'],['14:31:58','<b>R-04 重连</b> · 2 次后成功','ok']])}
    `};
  }

  function pageScriptV5(){
    return {main:`
      ${metricsCard('运行脉搏','SCRIPT-01 · Python 3.13',[
        ['RUNS','24','今日执行','accent'],['SUCCESS','23','成功率 95.8%',''],
        ['AVG TIME','1.2 <small>s</small>','P95 2.4 s',''],['TIMEOUT','1','run #S-021 · 8 s','warn']])}
      ${card('脚本编辑器','SCRIPT-01 · Python 3.13',`
        <div class="code-toolbar">${ico('terminal')}workspace/scripts/health_check.py<span class="spacer"></span><span>UTF-8 · LF</span><button class="btn" data-toast="已保存脚本">保存</button><button class="btn primary" data-toast="脚本已开始运行">${ico('play')}运行</button></div>
        <div class="code-editor"><div class="code-gutter">1<br>2<br>3<br>4<br>5<br>6<br>7<br>8<br>9<br>10<br>11<br>12<br>13<br>14<br>15</div><pre class="code-body"><span class="cm"># ProtoLink local health probe</span>
<span class="kw">from</span> protolink <span class="kw">import</span> client
<span class="kw">import</span> json, time

session = client.<span class="fn">tcp</span>(<span class="str">"192.168.1.10"</span>, <span class="num">502</span>)
session.<span class="fn">connect</span>(timeout=<span class="num">8</span>)
values = session.<span class="fn">read_holding</span>(<span class="num">40001</span>, count=<span class="num">10</span>)
<span class="kw">print</span>(json.<span class="fn">dumps</span>(values, ensure_ascii=<span class="kw">False</span>))

<span class="kw">for</span> point <span class="kw">in</span> values:
    <span class="kw">if</span> point[<span class="str">"name"</span>] == <span class="str">"temperature"</span>:
        <span class="kw">print</span>(<span class="str">"TEMP"</span>, point[<span class="str">"value"</span>], <span class="str">"°C"</span>)

session.<span class="fn">close</span>()</pre></div>
        ${footer('本机进程 · 无沙箱外联','<span class="ok">● 就绪</span>','Ctrl+Enter 运行')}
      `)}
      ${card('输出','STDOUT',cardB(`<div class="output-console"><div class="output-line"><span class="t">14:32:18</span><span class="l ok">RUN</span><span class="m">health_check.py · PID 12042</span></div><div class="output-line"><span class="t">14:32:18</span><span class="l ok">OUT</span><span class="m">{"40001":1200,"40002":255}</span></div><div class="output-line"><span class="t">14:32:18</span><span class="l ok">OUT</span><span class="m">TEMP 82 °C</span></div><div class="output-line"><span class="t">14:32:18</span><span class="l warn">WARN</span><span class="m">stdout 42 行 · 仍在追加</span></div></div>`))}
    `, context:`
      ${sessionHealth('运行时','SCRIPT-01','SCRIPT-01','LOCAL PROCESS',[['进程','PID 12042'],['CPU','42%'],['内存','38 MB'],['外联','禁止','bad'],['超时','8 s'],['输出','42 行'],['上次运行','14:32:18'],['退出码','0','ok']])}
      ${eventsCard('事件流','LIVE',[['14:32:18','<b>脚本启动</b> · run #S-024','ok'],['14:32:18','<b>输出追加</b> · 42 行',''],['14:32:19','<b>完成</b> · 0 错误','ok']])}
    `};
  }

  function pageDataToolsV5(){
    return {main:`
      ${metricsCard('工具脉搏','DATA-01 · 本机',[
        ['TOOLS','6','转换 / 校验 / 导出','accent'],['INPUT','9 <small>B</small>','HEX · 合法',''],
        ['OUTPUT','UTF-8','非法数据地址',''],['WRITE','0','只在内存转换','']])}
      ${card('工具目录','6 TOOLS',cardB(`<div class="tool-grid">
        <button class="tool-tile selected">${ico('code')}<div><b>HEX ↔ 文本</b><span>UTF-8 / ASCII / GBK</span></div></button>
        <button class="tool-tile">${ico('layers')}<div><b>字节序转换</b><span>ABCD / BADC / CDAB</span></div></button>
        <button class="tool-tile">${ico('chip')}<div><b>CRC 计算</b><span>CRC16 / CRC32</span></div></button>
        <button class="tool-tile">${ico('book')}<div><b>JSON 格式化</b><span>压缩 / 缩进 / 校验</span></div></button>
        <button class="tool-tile">${ico('chart')}<div><b>寄存器解码</b><span>UINT16 / FLOAT32</span></div></button>
        <button class="tool-tile">${ico('download')}<div><b>导出预览</b><span>JSONL / CSV</span></div></button>
      </div>`))}
      ${card('转换工作区','HEX → TEXT',cardB(`<div class="form" style="grid-template-columns:1fr 1fr"><div class="field"><label>输入 <span class="hint">HEX</span></label><div class="input" style="height:auto;min-height:70px;align-items:flex-start;padding:7px">00 04 00 00 00 03 01 83 02</div></div><div class="field"><label>输出 <span class="hint">UTF-8</span></label><div class="input" style="height:auto;min-height:70px;align-items:flex-start;padding:7px">非法数据地址 · EX 02</div></div></div>${formFoot('转换只在内存中完成；导出时才落盘，输入不会被修改。',`<button class="btn" data-toast="已复制输出">${ico('copy')}复制</button><button class="btn primary" data-toast="转换完成">${ico('refresh')}转换</button>`)}`))}
    `, context:`
      ${sessionHealth('输入来源','LOCAL','DATA-01','LOCAL',[['来源','粘贴 · 本次会话'],['编码','HEX'],['长度','9 B'],['校验','合法','ok'],['写盘','否'],['历史','今日 6 条'],['最近转换','14:32:18']])}
      ${card('历史','TODAY 6',cardB(`<div class="topic-tree"><div class="topic-row">${ico('code')}<span class="topic">HEX → TEXT</span><span class="qos">9 B</span><span class="cnt">14:32</span></div><div class="topic-row">${ico('layers')}<span class="topic">ABCD → BADC</span><span class="qos">20 B</span><span class="cnt">14:28</span></div><div class="topic-row">${ico('chip')}<span class="topic">CRC16 MODBUS</span><span class="qos">6 B</span><span class="cnt">14:21</span></div></div>`))}
      ${eventsCard('事件流','LOCAL',[['14:32:18','<b>转换完成</b> · 9 B','ok'],['14:31:58','<b>历史归档</b> · 6 条','']])}
    `};
  }

  function pageNetworkV5(){
    return {main:`
      ${metricsCard('网络脉搏','NET-01 · 4 INTERFACES',[
        ['INTERFACES','4','2 活动 / 1 本地','accent'],['DNS','12 <small>ms</small>','broker.local',''],
        ['REACHABLE','2 / 3','TCP · UDP',''],['FAILED','1','TCP 1883 refused','warn']])}
      ${card('本机接口','4 INTERFACES',cardB(`<div class="iface-row">${ico('globe')}<div><b>Ethernet 2</b><span>192.168.1.100 / 24 · 1 Gbps</span></div><span class="tag">ACTIVE</span></div><div class="iface-row">${ico('wifi')}<div><b>Wi-Fi</b><span>172.20.10.2 / 28 · 866 Mbps</span></div><span class="tag">ACTIVE</span></div><div class="iface-row">${ico('server')}<div><b>Loopback</b><span>127.0.0.1 / 8</span></div><span class="tag" style="color:var(--dim)">LOCAL</span></div><div class="iface-row">${ico('layers')}<div><b>VPN / TUN</b><span>10.8.0.6 / 24</span></div><span class="tag" style="color:var(--warn)">MANUAL</span></div>`))}
      ${card('诊断结果','LAST 14:31',cardB(`<div class="diag-list"><div class="diag-row"><span class="mk">✓</span><div><b>本机接口</b><span class="sub">4 个接口 · 2 个活动</span></div><span class="rtt">—</span><span class="state">OK</span></div><div class="diag-row"><span class="mk">✓</span><div><b>DNS 解析</b><span class="sub">broker.local → 192.168.1.10</span></div><span class="rtt">12 ms</span><span class="state">OK</span></div><div class="diag-row"><span class="mk">✓</span><div><b>TCP 443</b><span class="sub">TLS 握手成功</span></div><span class="rtt">18 ms</span><span class="state">OK</span></div><div class="diag-row"><span class="mk fail">×</span><div><b>TCP 1883</b><span class="sub">连接被远端拒绝</span></div><span class="rtt">8 ms</span><span class="state fail">FAIL</span></div><div class="diag-row"><span class="mk">✓</span><div><b>UDP 502</b><span class="sub">回环响应 12 B</span></div><span class="rtt">6 ms</span><span class="state">OK</span></div></div>`))}
    `, context:`
      ${sessionHealth('诊断健康','NET-01','NET-01','LOCAL DIAG',[['目标','broker.local'],['探测项','DNS · TCP · UDP'],['DNS','12 ms','ok'],['TCP 443','18 ms','ok'],['TCP 1883','refused','bad'],['UDP 502','6 ms','ok'],['最近诊断','14:31'],['上传','否']])}
      ${eventsCard('事件流','LOCAL',[['14:31:42','<b>诊断开始</b> · broker.local',''],['14:31:42','<b>DNS 成功</b> · 12 ms','ok'],['14:31:43','<b>TCP 1883 拒绝</b> · 8 ms','warn']])}
    `};
  }

  const SESSION_CONFIGS = {
    serial_studio:{title:'串口会话配置',meta:'COM3 · SERIAL · LOCAL',summary:'COM3 已打开 · 9600 8N1',fields:[['select','端口','COM3 · USB-SERIAL'],['select','波特率','9600'],['select','数据 / 校验 / 停止','8 / N / 1'],['select','流控','无'],['field','读取超时','800','ms'],['select','本地回显','关闭']],note:'打开后独占端口；配置写入本机 workspace/profiles/serial_studio.json。连接后页面只显示实时流、统计与异常。'},
    modbus_rtu_lab:{title:'RTU 会话配置',meta:'COM3 · UNIT 1 · RTU MASTER',summary:'UNIT 1 · 9600 8N1 · CRC OK',fields:[['select','从站 ID','1'],['select','功能码','03 · 读保持寄存器'],['field','起始地址','40001','0-based'],['field','数量','10'],['field','轮询','1,000','ms'],['select','字节序','ABCD · 大端']],note:'CRC16 自动计算；失败重试 2 次，不改变从站配置。发送请求与寄存器快照共享同一会话。'},
    modbus_tcp_lab:{title:'Modbus TCP 会话配置',meta:'TCP-C-01 · UNIT 1',summary:'192.168.1.10:502 · UNIT 1',fields:[['field','起始地址','40001','0-based'],['field','寄存器数量','10'],['select','功能码','03 · 读保持寄存器'],['field','轮询间隔','1,000','ms'],['field','响应超时','800','ms'],['select','字节序','ABCD · 大端']],note:'请求 #133 将在下一次轮询发送；配置写入本机 workspace/profiles/modbus_tcp.json。'},
    mqtt_client:{title:'MQTT 会话配置',meta:'MQTT-C-01 · TLS',summary:'broker.local:8883 · TLS 1.3',fields:[['field','Broker URL','mqtts://broker.local:8883','TLS'],['field','Client ID','protolink-01'],['select','默认 QoS','1 · 至少一次'],['field','Keepalive','30','s'],['select','Clean session','否 · 保留订阅'],['select','TLS 验证','开启 · CA 本机']],note:'凭据永不进入临时交接包；断线后按指数退避重连。连接后页面只显示消息流、订阅与积压。'},
    mqtt_server:{title:'MQTT 服务端配置',meta:'MQTT-S-01 · 0.0.0.0:1883',summary:'0.0.0.0:1883 · 3 clients',fields:[['field','绑定地址','0.0.0.0'],['field','端口','1883'],['field','最大客户端','50'],['select','认证','本机用户库'],['select','TLS','关闭 · 内网'],['field','心跳超时','60','s']],note:'仅绑定需要的网卡；公网暴露必须显式确认。Broker 配置写入本机 workspace/profiles/mqtt_server.json。'},
    tcp_client:{title:'TCP 会话配置',meta:'TCP-C-02 · TCP CLIENT',summary:'192.168.1.10:9000 · RTT 8 ms',fields:[['field','远端地址','192.168.1.10'],['field','端口','9000'],['select','连接超时','8 s'],['select','Keepalive','开启'],['select','Nagle','关闭 · 低延迟'],['field','本地绑定','自动']],note:'连接与发送共用同一会话；断开只结束当前 socket，不删除历史证据。连接参数只在本弹框出现。'},
    tcp_server:{title:'TCP 服务端配置',meta:'TCP-S-01 · 0.0.0.0:9000',summary:'0.0.0.0:9000 · 4 clients',fields:[['field','绑定地址','0.0.0.0'],['field','端口','9000'],['field','最大连接','50'],['select','接受策略','先到先服务'],['field','空闲超时','30','s'],['select','Keepalive','开启']],note:'默认只绑定本机网卡；公网暴露必须显式确认。广播与每客户端队列策略在服务端配置中生效。'},
    udp_lab:{title:'UDP 会话配置',meta:'UDP-502 · 0.0.0.0:502',summary:'0.0.0.0:502 · bound',fields:[['field','绑定地址','0.0.0.0'],['field','端口','502'],['field','接收缓冲','2','MB'],['select','广播','允许'],['select','组播','关闭'],['field','空闲超时','—','UDP 常驻']],note:'UDP 无连接确认；丢包与乱序是正常语义，统计必须可见。解除绑定不会删除已归档的数据报。'},
    register_monitor:{title:'寄存器监视配置',meta:'TCP-C-01 · UNIT 1',summary:'10 pts · 1 Hz · ABCD',fields:[['select','会话','TCP-C-01 · 192.168.1.10:502'],['field','起始地址','40001'],['field','点位','10'],['select','字节序','ABCD · 大端'],['field','轮询','1,000','ms'],['select','异常策略','保留上次值']],note:'点位配置只在本机；轮询不阻塞主链路，失败保留上次快照。阈值与动作在规则配置里维护。'},
    automation_rules:{title:'规则配置',meta:'RULE-ENGINE · LOCAL',summary:'R-03 · 高温停机保护',fields:[['field','触发条件','温度 > 80 °C'],['field','冷却','10','s'],['select','执行方式','串行 · 失败即停'],['field','动作 1','写 40002 = 0'],['field','动作 2','等待 2 s'],['field','动作 3','写 40003 = 2']],note:'自动写操作必须有冷却与运行证据；禁用规则不会删除历史记录。配置保存后不影响已经生成的运行证据。'},
    script_console:{title:'脚本运行配置',meta:'SCRIPT-01 · Python 3.13',summary:'workspace/scripts/health_check.py',fields:[['field','脚本文件','health_check.py'],['field','超时','8','s'],['select','网络外联','禁止'],['select','失败策略','停止并保留输出'],['field','工作目录','workspace/scripts'],['field','参数','—']],note:'本机进程运行；默认不联网，网络能力必须显式声明。运行参数不应平铺在编辑器页面上。'},
    network_tools:{title:'诊断配置',meta:'NET-01 · LOCAL',summary:'broker.local · DNS / TCP / UDP',fields:[['field','目标','broker.local'],['select','探测项','DNS · TCP · UDP'],['field','超时','8','s'],['field','DNS 服务器','自动 · 系统'],['field','重试','1'],['select','源接口','自动']],note:'结果只在本机留存，不上传拓扑。诊断参数只在弹框里维护，页面保留接口与结果。'}
  };

  const V5_PAGES = {
    serial_studio:{subtitle:'接收、发送、定时、顺序与预设都在这一页；链路、流量、错误收进右侧可折叠状态面板。',primary:'暂停接收',primaryIcon:'pause',secondary:'会话配置',tabs:['接收','发送','序列'],render:pageSerialV5,config:SESSION_CONFIGS.serial_studio},
    modbus_rtu_lab:{subtitle:'首屏是寄存器快照、事务时序与帧完整性；从站与请求参数收进“会话配置”弹框。',primary:'读取',primaryIcon:'play',secondary:'会话配置',tabs:['寄存器','事务','帧完整性'],render:pageModbusRtuV5,config:SESSION_CONFIGS.modbus_rtu_lab},
    modbus_tcp_lab:{subtitle:'首屏是实时寄存器、事务记录与链路健康；请求参数不再占用主视图。',primary:'读取',primaryIcon:'play',secondary:'会话配置',tabs:['寄存器','事务','链路'],render:pageModbusTcpV5,config:SESSION_CONFIGS.modbus_tcp_lab},
    mqtt_client:{subtitle:'首屏是消息流、订阅状态与积压；Broker、QoS、TLS 与凭据只在“会话配置”弹框里出现。',primary:'发布',primaryIcon:'bolt',secondary:'会话配置',tabs:['消息流','订阅','发布'],render:pageMqttClientV5,config:SESSION_CONFIGS.mqtt_client},
    mqtt_server:{subtitle:'首屏是客户端、主题树与保留消息；监听器、认证与 TLS 收进“服务端配置”弹框。',primary:'复制端点',primaryIcon:'copy',secondary:'服务端配置',tabs:['客户端','主题树','保留'],render:pageMqttServerV5,config:SESSION_CONFIGS.mqtt_server},
    tcp_client:{subtitle:'首屏是双向流、RTT、重连与错误；远端地址、Keepalive 与 Nagle 收进“会话配置”弹框。',primary:'发送',primaryIcon:'bolt',secondary:'会话配置',tabs:['实时流','连接质量','事件'],render:pageTcpClientV5,config:SESSION_CONFIGS.tcp_client},
    tcp_server:{subtitle:'首屏是客户端表、广播记录与背压；绑定地址、最大连接与空闲超时收进“服务端配置”弹框。',primary:'广播预设',primaryIcon:'share',secondary:'服务端配置',tabs:['客户端','广播','监听健康'],render:pageTcpServerV5,config:SESSION_CONFIGS.tcp_server},
    udp_lab:{subtitle:'首屏是数据报流、丢包与来源端点；绑定、广播与缓冲参数收进“会话配置”弹框。',primary:'发送',primaryIcon:'bolt',secondary:'会话配置',tabs:['数据报','端点','统计'],render:pageUdpV5,config:SESSION_CONFIGS.udp_lab},
    register_monitor:{subtitle:'首屏是点位值、趋势与阈值状态；点位映射和轮询参数收进“监视配置”弹框。',primary:'暂停轮询',primaryIcon:'pause',secondary:'监视配置',tabs:['点位','趋势','阈值'],render:pageRegisterMonitorV5,config:SESSION_CONFIGS.register_monitor},
    automation_rules:{subtitle:'首屏是规则健康与运行记录；触发、冷却和动作参数收进“规则配置”弹框。',primary:'启用规则',primaryIcon:'sliders',secondary:'规则配置',tabs:['规则','运行记录','安全'],render:pageAutomationV5,config:SESSION_CONFIGS.automation_rules},
    script_console:{subtitle:'首屏是编辑器与输出；超时、外联和失败策略收进“运行配置”弹框。',primary:'运行脚本',primaryIcon:'play',secondary:'运行配置',tabs:['脚本','输出','运行'],render:pageScriptV5,config:SESSION_CONFIGS.script_console},
    data_tools:{subtitle:'首屏是工具目录、转换工作区与历史；转换是工具本身，不是连接配置。',primary:'转换',primaryIcon:'refresh',secondary:'选择文件',tabs:['工具','转换','历史'],render:pageDataToolsV5},
    network_tools:{subtitle:'首屏是接口与诊断结果；目标、探测项和超时收进“诊断配置”弹框。',primary:'开始诊断',primaryIcon:'chart',secondary:'诊断配置',tabs:['接口','诊断','结果'],render:pageNetworkV5,config:SESSION_CONFIGS.network_tools},
    packet_inspector:{secondary:'导出 JSONL',primary:'暂停视图',primaryIcon:'pause',tabs:['包流','构建视图','重放']}
  };

  Object.entries(V5_PAGES).forEach(([id, patch])=>Object.assign(PAGES[id], patch));

  function openSessionConfig(){
    const page = PAGES[currentPage];
    const cfg = page.config;
    if(!cfg){ openSettings(); return; }
    $('#sessionModalTitle').textContent = cfg.title;
    $('#sessionModalMeta').textContent = cfg.meta;
    $('#sessionModalBody').innerHTML = `
      <div class="session-summary"><span class="dot"></span><b>${cfg.title.replace('配置','')}</b><span>${cfg.summary || page.addr}</span><span class="tag">${page.status || 'LOCAL'}</span></div>
      <div class="session-section">连接与协议参数</div>
      <div class="form">${cfg.fields.map(f=> f[0]==='select' ? select(f[1],f[2]) : field(f[1],f[2],f[3]||'')).join('')}</div>
      <div class="session-actions-note">${cfg.note}</div>
    `;
    openOverlay('sessionModal');
  }


  let currentPage = 'dashboard';
  let currentState = 'normal';
  let currentTheme = 'dark';
  let paused = false;
  let freezeDelta = 0;
  let freezeTicker = null;
  let liveTotal = 184320;
  let toastTimer;
  let tabState = 0;

  const toastEl = $('#toast');
  function toast(msg){
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(()=>toastEl.classList.remove('show'), 1900);
  }
  function fmt(n){ return Number(n).toLocaleString('en-US'); }

  function renderPageTabs(page){
    const bar = $('#tabbar');
    if(!bar) return;
    bar.classList.toggle('is-muted', currentState !== 'normal');
    bar.innerHTML = page.tabs.map((t,i)=>`<button class="tab ${i===0?'active':''}" type="button" data-tab-index="${i}"><span class="n">${String(i+1).padStart(2,'0')}</span>${t}${i===0?`<span class="badge">${currentState === 'normal' ? 'LIVE' : 'STATIC'}</span>`:''}</button>`).join('') + `<span class="tab-spacer"></span><div class="tab-meta"><span class="item"><span class="led"></span>${page.area}</span><span class="item">${page.session}</span></div>`;
    $$('.tab', bar).forEach(btn=>btn.addEventListener('click',()=>{
      $$('.tab', bar).forEach(b=>b.classList.remove('active'));
      btn.classList.add('active');
      tabState = Number(btn.dataset.tabIndex);
      if(currentState === 'normal') toast(`已切到「${btn.textContent.trim().replace(/^0[1-9]\s*/,'')}」页签；主视图与底部证据保持同步`);
      else toast('当前状态没有请求工作面；先切回“正常”。');
    }));
  }

  function stateContext(page){
    if(currentState === 'empty'){
      return `${card('会话上下文','NO OBJECT',cardB(`<div class="ctx-empty" style="padding:12px 0"><span class="ghost-ring">${ico('inbox')}</span><b>未选择会话</b><p>${page.title}还没有活动对象；先建立或恢复一个最小会话。</p></div>`))}
        ${card('安全边界','LOCAL',cardB(`<div class="tiny-note">临时会话不写云端；导出时才生成文件。没有活动对象时不显示示例数据。</div>`))}
        ${eventsCard('事件流','IDLE',[['—','等待第一条事件','']])}`;
    }
    if(currentState === 'waiting'){
      const s = page.state.waiting;
      return `${card('链路上下文','WAITING',cardB(`<div class="session-head"><span class="dot" style="background:var(--warn);box-shadow:none"></span><span class="id">${page.session}</span><span class="kind">WAITING</span></div>${kv([['对象',s.endpoint],['状态','等待外部 IO','warn'],['最后发出',s.last],['已等待',s.elapsed],['超时阈值',s.timeout],['重试','0 / 2'],['采集','继续 · 不中断'],['缓冲','+1,284 帧']])}`))}
        ${card('等待策略','POLICY',cardB(`<div class="tiny-note">${s.policy}</div>`))}
        ${eventsCard('事件流','LIVE',[['14:32:18',`<b>请求已发出</b> · ${s.endpoint}`,'warn'],['14:32:20','<b>后台缓冲</b> · 采集继续','']])}`;
    }
    if(currentState === 'processing'){
      const s = page.state.processing;
      return `${card('运行时','LOCAL TASK',cardB(`${kv([['任务','parse.index'],['CPU','42%'],['队列','18 帧'],['内存','38 MB'],['已处理',s.progress.split(' · ')[1] || '860 / 1,284','ok'],['可取消','是']])}`))}
        ${card('任务边界','SAFE',cardB(`<div class="tiny-note">只处理已经保留的原始帧；取消只丢弃派生索引，不改写证据。</div>`))}
        ${eventsCard('事件流','LIVE',[['14:32:20','<b>任务启动</b> · 1,284 帧','ok'],['14:32:22','<b>部分结果可检索</b> · 860 帧','']])}`;
    }
    const f = page.state.fault;
    return `${card('异常上下文','FAULT',cardB(`${kv([['Fault code',f.code,'bad'],['Owner',f.owner],['Boundary',f.boundary],['Evidence',f.evidence],['Last success',f.last,'ok'],['链路','仍在线 / 本地进程存活'],['恢复',f.recovery],['原始帧',f.raw]])}`),'fault-card')}
      ${card('恢复建议','NEXT',cardB(`<div class="tiny-note">${f.recovery}。先核对对象与边界，不要用重连掩盖已经被说明的失败。</div>`))}
      ${eventsCard('事件流','LIVE',[['14:32:11',`<b>${f.title}</b> · ${f.code}`,'warn'],['14:32:12','<b>后续操作仍可继续</b> · 未全局阻断','']])}`;
  }

  function stateView(page){
    const s = page.state[currentState] || page.state.fault;
    if(!s) return '';
    if(currentState === 'empty'){
      return `<section class="card state-card"><div class="empty-head"><div class="empty-glyph">${ico('inbox')}</div><div><div class="kicker">NO ACTIVE OBJECT</div><h2>${s.title}</h2><p class="lead">${s.lead}</p></div></div><div class="qs-grid"><button class="qs" data-toast="${s.primary}">${ico('play')}<b>${s.primary}</b><span>从最小对象开始</span></button><button class="qs" data-toast="${s.secondary}">${ico('layers')}<b>${s.secondary}</b><span>本机模板 / 最近配置</span></button><button class="qs" data-toast="打开工作区设置">${ico('book')}<b>工作区设置</b><span>路径、保留与导出</span></button></div><div class="state-foot"><span>${s.note}</span><a href="#" data-toast="打开安全说明">安全边界 →</a></div></section>`;
    }
    if(currentState === 'waiting'){
      return `<section class="card state-card"><div class="state-head"><span class="state-pill warn">WAITING · 外部 IO</span><span class="mono">${s.elapsed} / ${s.timeout}</span></div><h2>${s.title}</h2><p class="lead">${s.lead}</p><div class="wait-visual"><div class="wait-bars">${Array.from({length:10},()=>'<span></span>').join('')}</div><div class="endpoint"><b>${s.endpoint}</b><span>${page.session} · 等待不阻塞采集</span></div></div><div class="meta-grid"><div><span>最后发出</span><b>${s.last}</b></div><div><span>已等待</span><b>${s.elapsed}</b></div><div><span>超时阈值</span><b>${s.timeout}</b></div></div><div class="state-actions"><button class="btn primary" data-toast="已取消等待">取消等待</button><button class="btn" data-toast="仅重试一次">${ico('refresh')}重试一次</button><button class="btn ghost" data-toast="打开上次成功快照">查看上次成功</button><span class="note">${s.policy}</span></div></section>`;
    }
    if(currentState === 'processing'){
      return `<section class="card state-card"><div class="state-head"><span class="state-pill info">PROCESSING · 本地任务</span><span class="mono">批次 3 / 5</span></div><h2>${s.title}</h2><p class="lead">${s.lead}</p><div style="margin-top:14px"><div class="progress"><span></span></div><div class="progress-meta"><span>${s.progress}</span><span>预计剩余 1.8 s</span></div></div><div class="stage-list">${s.stages.map(([n,sub,mode])=>`<div class="stage-row ${mode||''}"><span class="mark">${mode==='done'?'✓':mode==='now'?'·':'4'}</span><div><b>${n}</b><span class="sub">${sub}</span></div><div class="bar"><span style="width:${mode==='done'?'100%':mode==='now'?'62%':'0'}"></span></div><span class="t">${mode==='done'?'0.4 s':mode==='now'?'1.1 s':'—'}</span></div>`).join('')}</div><div class="state-actions"><button class="btn danger" data-toast="任务已取消">取消处理</button><button class="btn" data-toast="已转入后台">后台继续</button><span class="note">取消只丢弃派生索引，原始帧不丢。</span></div></section>`;
    }
    return `<section class="card state-card fault-card"><div class="state-head"><span class="state-pill bad">FAULT · ${s.code}</span><span class="mono">严重度 中 · ${s.boundary}</span></div><h2>${s.title}</h2><p class="lead">${s.lead}</p><div class="fault-grid"><div><label>责任</label><b>${s.owner}</b></div><div><label>边界</label><b>${s.boundary}</b></div><div><label>证据</label><b>${s.evidence}</b></div><div><label>上次正常</label><b>${s.last}</b></div></div><div class="raw-frame"><span class="err">${s.raw}</span></div><div class="state-actions"><button class="btn primary" data-toast="已打开修复路径">修复并重试</button><button class="btn" data-toast="仅重试一次">${ico('refresh')}仅重试一次</button><button class="btn ghost" data-toast="已复制诊断包">复制诊断包</button><span class="note">${s.recovery}</span></div></section>`;
  }

  function renderPage(id, options={}){
    const page = PAGES[id] || PAGES.dashboard;
    currentPage = id;
    document.body.dataset.pageId = id;
    const result = page.render();
    const title = page.title;
    $('#pageTitle').textContent = title;
    $('#pageSubtitle').textContent = page.subtitle;
    $('#sessionEyebrow').textContent = page.session;
    $('#heroArea').textContent = page.nav;
    $('#heroDomain').textContent = page.group;
    document.querySelector('.crumbs').innerHTML = `<span>默认工作区</span><span class="sep">/</span><span>${page.group}</span><span class="sep">/</span><strong>${title}</strong>`;
    let heroPrimary = page.primary, heroIcon = page.primaryIcon || 'bolt', heroSecondary = page.secondary;
    if(currentState === 'empty'){
      heroPrimary = page.state.empty.primary; heroSecondary = page.state.empty.secondary; heroIcon = 'play';
    }else if(currentState === 'waiting'){
      heroPrimary = '取消等待'; heroSecondary = '重试一次'; heroIcon = 'pause';
    }else if(currentState === 'processing'){
      heroPrimary = '后台继续'; heroSecondary = '取消处理'; heroIcon = 'refresh';
    }else if(currentState === 'error'){
      heroPrimary = '修复并重试'; heroSecondary = '复制诊断包'; heroIcon = 'refresh';
    }
    $('#linkState').className = 'link-state ' + page.tone;
    $('#linkState .state').textContent = currentState === 'normal' ? page.status : (currentState === 'empty' ? '未连接' : currentState === 'waiting' ? '等待响应' : currentState === 'error' ? '异常' : page.status);
    $('#linkState .addr').textContent = currentState === 'normal' ? page.addr : (currentState === 'empty' ? '本地工作区' : page.addr);
    $('#linkState .rtt').textContent = currentState === 'normal' ? page.rtt : (currentState === 'waiting' ? 'WAITING' : currentState === 'processing' ? 'PROCESSING' : currentState === 'error' ? 'FAULT' : '—');
    $('#sendLabel').textContent = heroPrimary;
    $('#sendBtn').querySelector('use').setAttribute('href', '#i-' + heroIcon);
    $('#sendBtn').disabled = false;
    $('#linkBtn').innerHTML = (page.config ? ico('sliders') : '') + heroSecondary;
    document.body.dataset.pageMode = id === 'packet_inspector' ? 'inspector' : 'page';
    $$('.nav-item').forEach(a=>{
      const on = a.dataset.page === id;
      a.classList.toggle('active', on);
      if(on) a.setAttribute('aria-current','page'); else a.removeAttribute('aria-current');
    });
    renderPageTabs(page);
    const mount = $('#pageMount');
    if(currentState === 'normal'){
      mount.innerHTML = `<div class="col">${result.main}</div><div class="col context">${result.context}</div>`;
    }else{
      mount.innerHTML = `<div class="col">${stateView(page)}</div><div class="col context">${stateContext(page)}</div>`;
    }
    mount.classList.remove('page-switch');
    void mount.offsetWidth;
    mount.classList.add('page-switch');
    $$('.state-btn').forEach(b=>b.classList.toggle('on', b.dataset.state === currentState));
    enhanceComposers();
    localizeUI();
    syncUrl();
    renderCounts();
  }

  function syncUrl(){
    try{
      const p = new URLSearchParams(location.hash.slice(1));
      p.set('page', currentPage); p.set('state', currentState); p.set('theme', currentTheme);
      history.replaceState(null, '', '#' + p.toString());
    }catch(e){}
  }

  function setState(state){
    if(!['normal','empty','waiting','processing','error'].includes(state)) return;
    currentState = state;
    renderPage(currentPage);
  }

  function setTheme(theme){
    currentTheme = theme;
    document.documentElement.dataset.theme = theme;
    document.documentElement.classList.add('theme-fade');
    setTimeout(()=>document.documentElement.classList.remove('theme-fade'), 260);
    $$('[data-theme-btn]').forEach(b=>b.classList.toggle('on', b.dataset.themeBtn === theme));
    try{ localStorage.setItem('protolink-theme', theme); }catch(e){}
    syncUrl();
  }

  function renderCounts(){
    const total = currentState === 'empty' ? 0 : liveTotal;
    const retained = Math.min(total, 50000);
    const rows = $$('#packetTable tbody tr').filter(r=>r.style.display !== 'none').length;
    const p = PAGES[currentPage];
    $('#pktCount').textContent = `${fmt(total)} 条 · 保留 ${fmt(retained)} · 渲染 ${currentState === 'empty' ? 0 : rows}${p && currentPage==='packet_inspector' ? ' · 全页深检视' : ''}`;
    $('#bufferCount').textContent = `总帧 ${fmt(total)} · 保留 ${fmt(retained)}`;
    $('#topRx').textContent = fmt(total);
    $('#topErr').textContent = currentState === 'empty' ? '0' : '1';
    $('#dockEmpty').hidden = currentState !== 'empty';
    $('#dockFilter').hidden = currentState === 'empty';
    $('#packetTable').hidden = currentState === 'empty';
    $('#liveTag').style.opacity = currentState === 'empty' ? '.35' : '1';
    $('#pauseBtn').disabled = currentState === 'empty';
    $('#loadOlderBtn').disabled = currentState === 'empty';
    $('#footOlderBtn').disabled = currentState === 'empty';
  }

  function setPaused(value){
    paused = value;
    $('#dockFreeze').hidden = !value;
    $('#pauseBtn').innerHTML = value ? '<svg class="ico"><use href="#i-play"/></svg>继续' : '<svg class="ico"><use href="#i-pause"/></svg>暂停';
    $('#liveTag').innerHTML = value ? '<span class="pulse"></span>暂停' : '<span class="pulse"></span>实时';
    $('#liveTag').style.opacity = value ? '.35' : (currentState === 'empty' ? '.35' : '1');
    clearInterval(freezeTicker);
    if(value){
      freezeDelta = 0;
      $('#bufferDelta').textContent = '+0';
      freezeTicker = setInterval(()=>{
        freezeDelta += 128;
        $('#bufferDelta').textContent = '+' + fmt(freezeDelta);
      }, 1200);
    }
  }

  function setDockCollapsed(value){
    document.querySelector('.body').classList.toggle('dock-collapsed', value);
    document.querySelector('.dock').classList.toggle('is-collapsed', value);
    const btn = $('#dockToggle');
    if(btn){ btn.textContent = value ? '展开' : '收起'; btn.title = value ? '展开报文分析台' : '收起报文分析台，给工作面让出高度'; }
  }

  function setDockHidden(value){
    document.body.classList.toggle('dock-hidden', value);
    const dock = document.querySelector('.dock'); if(dock) dock.style.display = value ? 'none' : '';
    document.querySelector('.body').style.gridTemplateRows = value ? 'auto 38px 28px minmax(0,1fr)' : '';
  }

  function filterPackets(){
    const q = ($('#packetSearch')?.value || '').trim().toLowerCase();
    const active = $('.chip.active')?.dataset.filter || 'all';
    $$('#packetTable tbody tr').forEach(r=>{
      const kind = (r.dataset.kind || '').toLowerCase();
      const text = r.textContent.toLowerCase();
      const show = (active === 'all' || kind.includes(active)) && (!q || text.includes(q));
      r.style.display = show ? '' : 'none';
    });
    renderCounts();
  }

  function openOverlay(id){
    const el = document.getElementById(id); if(el) el.hidden = false;
  }
  function closeOverlay(id){ const el = document.getElementById(id); if(el) el.hidden = true; }
  function openSettings(){ openOverlay('settingsModal'); }
  function openPreset(){ openOverlay('presetModal'); }

  function init(){
    const qp = new URLSearchParams(location.search);
    const hp = new URLSearchParams(location.hash.slice(1));
    const stored = (()=>{ try{ return localStorage.getItem('protolink-theme'); }catch(e){ return null; } })();
    currentPage = PAGES[qp.get('page')] ? qp.get('page') : (PAGES[hp.get('page')] ? hp.get('page') : 'dashboard');
    currentState = ['empty','waiting','processing','error'].includes(qp.get('state')) ? qp.get('state') : (['empty','waiting','processing','error'].includes(hp.get('state')) ? hp.get('state') : 'normal');
    setTheme(qp.get('theme') || hp.get('theme') || stored || 'dark');
    renderPage(currentPage);
    if(currentPage !== 'packet_inspector') setDockCollapsed(true);
    if(qp.get('dock') === 'collapsed') setDockCollapsed(true);
    if(qp.get('dock') === 'hidden') setDockHidden(true);
    if(qp.get('pause') === '1') setPaused(true);
    const overlay = qp.get('overlay') || hp.get('overlay');
    if(overlay === 'cmdk') openOverlay('cmdk');
    if(overlay === 'help') openHelp();
    if(overlay === 'temp') openOverlay('tempModal');
    if(overlay === 'settings') openSettings();
    if(overlay === 'preset') openPreset();
    if(overlay === 'session') openSessionConfig();

    // nav capture: prevents old prototype toast listeners from switching pages incorrectly
    const nav = document.querySelector('.nav');
    nav.addEventListener('click', e=>{
      const a = e.target.closest('.nav-item'); if(!a) return;
      e.preventDefault(); e.stopPropagation();
      const label = a.querySelector('.label')?.textContent.trim();
      const entry = a.dataset.page && PAGES[a.dataset.page] ? [a.dataset.page, PAGES[a.dataset.page]] : Object.entries(PAGES).find(([k,p])=>p.nav === label);
      if(entry){ renderPage(entry[0]); toast(`已切换到 ${entry[1].title}`); }
    }, true);

    $$('[data-theme-btn]').forEach(b=>b.addEventListener('click',()=>setTheme(b.dataset.themeBtn)));
    $$('.state-btn').forEach(b=>b.addEventListener('click',()=>setState(b.dataset.state)));
    $('#linkBtn').addEventListener('click',()=>{
      if(PAGES[currentPage].config){ openSessionConfig(); return; }
      if(PAGES[currentPage].secondary === '工作区设置'){ openSettings(); return; }
      toast(`${PAGES[currentPage].secondary}`);
    });
    $('#sendBtn').addEventListener('click',()=>{
      if(currentState === 'empty'){ toast('' + PAGES[currentPage].state.empty.primary); return; }
      if(currentState === 'waiting'){ toast('已取消等待，保留现场证据'); setState('normal'); return; }
      if(currentState === 'processing'){ toast('任务已转入后台，页面可继续浏览'); return; }
      if(currentState === 'error'){ toast('已打开修复路径，不会直接重发写入'); return; }
      if(currentPage === 'serial_studio'){
        const label = $('#sendLabel'), icon = $('#sendBtn').querySelector('use');
        const paused = label.textContent === '继续接收';
        label.textContent = paused ? '暂停接收' : '继续接收';
        if(icon) icon.setAttribute('href', paused ? '#i-pause' : '#i-play');
        toast(paused ? '接收视图已恢复，后台缓冲已合并' : '接收视图已暂停，后台继续缓冲');
        return;
      }
      if(currentPage === 'scheduled_presets'){ openPreset(); return; }
      if(currentPage === 'data_insights'){ toast('已生成分析报告草稿'); return; }
      toast(`${PAGES[currentPage].primary}`);
    });
    $('#settingsBtn').addEventListener('click', openSettings);
    $$('[data-set-tab]').forEach(btn=>btn.addEventListener('click',()=>{
      $$('[data-set-tab]').forEach(b=>b.classList.toggle('on', b === btn));
      $$('[data-set-pane]').forEach(p=>p.hidden = p.dataset.setPane !== btn.dataset.setTab);
    }));
    $$('[data-set-theme]').forEach(btn=>btn.addEventListener('click',()=>{
      setTheme(btn.dataset.setTheme);
      $$('[data-set-theme]').forEach(b=>b.classList.toggle('primary', b === btn));
    }));
    $$('[data-toggle]').forEach(btn=>btn.addEventListener('click',()=>btn.classList.toggle('on')));
    $('#pageMount').addEventListener('click', e=>{
      const rxBtn = e.target.closest('[data-rx-view]');
      if(rxBtn){
        const box = $('#serialRx');
        if(box){ box.classList.remove('hex','str','both'); box.classList.add(rxBtn.dataset.rxView); }
        $$('[data-rx-view]').forEach(b=>b.classList.toggle('on', b === rxBtn));
        return;
      }
      const sendBtn = e.target.closest('[data-send-fmt]');
      if(sendBtn){
        $$('[data-send-fmt]').forEach(b=>b.classList.toggle('on', b === sendBtn));
        const badge = $('#sendFmtBadge'); const text = $('#serialSendText');
        if(badge) badge.textContent = sendBtn.dataset.sendFmt.toUpperCase();
        if(text) text.textContent = sendBtn.dataset.sendFmt === 'str' ? 'Hello ProtoLink' : '01 03 00 00 00 0A';
        return;
      }
      const preset = e.target.closest('[data-preset]');
      if(preset){
        const text = $('#serialSendText');
        if(text) text.textContent = preset.dataset.preset;
        toast(`已加载预设 ${preset.textContent}`);
        return;
      }
      const sw = e.target.closest('[data-v6-switch]');
      if(sw){ sw.classList.toggle('on'); return; }
    });
    $('#settingsCancel').addEventListener('click',()=>closeOverlay('settingsModal'));
    $('#settingsSave').addEventListener('click',()=>{ closeOverlay('settingsModal'); toast('设置已保存在本机（未写真实配置）'); });
    $('#presetCancel').addEventListener('click',()=>closeOverlay('presetModal'));
    $('#presetSave').addEventListener('click',()=>{ closeOverlay('presetModal'); toast('预设已保存，干跑通过（未创建真实任务）'); });
    $('#sessionCancel').addEventListener('click',()=>closeOverlay('sessionModal'));
    $('#sessionTest').addEventListener('click',()=>toast('会话参数合法，测试连接成功（未写真实配置）'));
    $('#sessionSave').addEventListener('click',()=>{ closeOverlay('sessionModal'); toast('会话配置已保存（未写真实配置）'); });
    const sessionModal = $('#sessionModal'); if(sessionModal) sessionModal.addEventListener('click',e=>{ if(e.target===sessionModal) closeOverlay('sessionModal'); });
    const settingsModal = $('#settingsModal'); if(settingsModal) settingsModal.addEventListener('click',e=>{ if(e.target===settingsModal) closeOverlay('settingsModal'); });
    const presetModal = $('#presetModal'); if(presetModal) presetModal.addEventListener('click',e=>{ if(e.target===presetModal) closeOverlay('presetModal'); });
    $('#helpBtn').addEventListener('click', openHelp);
    $('#dockToggle').addEventListener('click',()=>setDockCollapsed(!document.querySelector('.body').classList.contains('dock-collapsed')));
    $('#pauseBtn').addEventListener('click',()=>setPaused(!paused));
    $('#followBtn').addEventListener('click',()=>{ setPaused(false); const sc=$('#packetScroll'); if(sc) sc.scrollTop=sc.scrollHeight; toast('已回到最新；暂停期间后台新增 ' + fmt(freezeDelta) + ' 帧，已合并到视图。'); });
    $('#loadOlderBtn').addEventListener('click',()=>toast('已向更早加载 5,000 条（仅本机）；视图位置保持，原始帧仍在保留区。'));
    $('#footOlderBtn').addEventListener('click',()=>toast('已向更早加载 5,000 条（仅本机）；视图位置保持，原始帧仍在保留区。'));
    $('#healthBtn').addEventListener('click',()=>toast('内存 84%：已自动降采样 1:10，原始帧仍完整保留；可在设置里提高上限。'));
    $$('.chip').forEach(chip=>chip.addEventListener('click',()=>{ $$('.chip').forEach(c=>c.classList.remove('active')); chip.classList.add('active'); filterPackets(); }));
    $('#packetSearch').addEventListener('input',filterPackets);

    // command palette
    const cmdk=$('#cmdk'), cmdInput=$('#cmdInput'), cmdList=$('#cmdList');
    const commands = [
      ['打开工作台总览','grid','即返回总览'], ['打开串口工作台','serial','收发、定时、序列与预设'], ['打开报文分析台','activity','全页深检视 + 原始字节'], ['打开寄存器监视','chip','点位、字节序与阈值'], ['打开自动化规则','sliders','规则、计划与运行证据'], ['暂停 / 继续视图','pause','Space 快捷键'], ['临时交接','share','本机、脱敏、24h'], ['切换主题','sun','暗色 / 亮色']
    ];
    cmdList.innerHTML = commands.map(([label,icon,desc],i)=>`<button class="cmd-row ${i===0?'first':''}" data-cmd="${label}">${ico(icon)}<div><b>${label}</b><em>${desc}</em></div><span class="kind">CMD</span><kbd>↵</kbd></button>`).join('');
    function openCmd(){ cmdk.hidden=false; cmdInput.value=''; setTimeout(()=>cmdInput.focus(),30); }
    function closeCmd(){ cmdk.hidden=true; }
    function runCmd(cmd){
      closeCmd();
      if(cmd === '打开工作台总览'){ renderPage('dashboard'); return; }
      if(cmd === '打开串口工作台'){ renderPage('serial_studio'); return; }
      if(cmd === '打开报文分析台'){ renderPage('packet_inspector'); return; }
      if(cmd === '打开寄存器监视'){ renderPage('register_monitor'); return; }
      if(cmd === '打开自动化规则'){ renderPage('automation_rules'); return; }
      if(cmd === '暂停 / 继续视图'){ setPaused(!paused); return; }
      if(cmd === '临时交接'){ openOverlay('tempModal'); return; }
      if(cmd === '切换主题'){ setTheme(currentTheme === 'dark' ? 'light' : 'dark'); return; }
      toast('' + cmd);
    }
    $('#cmdBtn').addEventListener('click',openCmd);
    cmdk.addEventListener('click',e=>{ if(e.target===cmdk) closeCmd(); });
    cmdInput.addEventListener('input',()=>{
      const q=cmdInput.value.trim().toLowerCase(); let first=true;
      $$('.cmd-row',cmdList).forEach(r=>{ const hit=!q || r.textContent.toLowerCase().includes(q) || r.dataset.cmd.toLowerCase().includes(q); r.hidden=!hit; if(hit){ r.classList.toggle('first',first); first=false; }});
    });
    cmdInput.addEventListener('keydown',e=>{ if(e.key==='Enter'){ const f=$$('.cmd-row',cmdList).find(r=>!r.hidden); if(f) runCmd(f.dataset.cmd); }});
    $$('.cmd-row',cmdList).forEach(r=>r.addEventListener('click',()=>runCmd(r.dataset.cmd)));

    // temp handoff
    const tempModal=$('#tempModal');
    function openTemp(){ tempModal.hidden=false; }
    function closeTemp(){ tempModal.hidden=true; }
    $('#tempBtn').addEventListener('click',openTemp);
    $('#tempCancel').addEventListener('click',closeTemp);
    tempModal.addEventListener('click',e=>{ if(e.target===tempModal) closeTemp(); });
    $('#tempGen').addEventListener('click',()=>{ closeTemp(); toast('已生成 24h 临时交接包（脱敏，未接后端）'); });
    $$('[data-check]').forEach(c=>c.addEventListener('click',()=>c.classList.toggle('on')));

    // help drawer
    const drawer=$('#helpDrawer'), scrim=$('#drawerScrim');
    function openHelp(){ drawer.classList.add('show'); scrim.classList.add('show'); }
    function closeHelp(){ drawer.classList.remove('show'); scrim.classList.remove('show'); }
    $('#helpClose').addEventListener('click',closeHelp);
    scrim.addEventListener('click',closeHelp);

    // generic toast/actions
    document.addEventListener('click',e=>{
      const fmt=e.target.closest('[data-tx-fmt]'); if(fmt && fmt.closest('.tx-console')){ e.preventDefault(); const root=fmt.closest('.tx-console'); root.querySelectorAll('[data-tx-fmt]').forEach(b=>b.classList.toggle('on',b===fmt)); const mode=root.querySelector('.tx-mode'); if(mode) mode.textContent=fmt.dataset.txFmt==='STR'?'STR':fmt.dataset.txFmt==='DUAL'?'双栏':'HEX'; toast(`发送模式：${fmt.textContent.trim()}`); return; }
      const timer=e.target.closest('[data-tx-timer]'); if(timer){ e.preventDefault(); const on=timer.dataset.on!=='1'; timer.dataset.on=on?'1':'0'; timer.classList.toggle('on',on); timer.textContent=on?'定时 1 s':'定时 关'; toast(on?'定时发送已启用：每 1 s 重复，停止前不会累积发送队列':'定时发送已关闭'); return; }
      const seq=e.target.closest('[data-tx-seq]'); if(seq){ e.preventDefault(); const on=seq.dataset.on!=='1'; seq.dataset.on=on?'1':'0'; seq.classList.toggle('on',on); seq.textContent=on?'序列 开':'序列 3'; toast(on?'顺序发送已启用：3 步，每步间隔 800 ms':'顺序发送已关闭'); return; }
      const preset=e.target.closest('[data-tx-preset]'); if(preset){ e.preventDefault(); const next={'A':'B','B':'C','C':'A'}[preset.textContent.trim().slice(-1)]||'A'; preset.textContent=`预设 ${next}`; toast(`已载入快捷预设 ${next}；可在发送前继续编辑`); return; }
      const go=e.target.closest('[data-go]'); if(go){ e.preventDefault(); renderPage(go.dataset.go); return; }
      const p=e.target.closest('[data-open-preset]'); if(p){ e.preventDefault(); openPreset(); return; }
      const t=e.target.closest('[data-toast]'); if(t){ e.preventDefault(); toast(t.dataset.toast); }
      const c=e.target.closest('[data-copy]'); if(c){ e.preventDefault(); toast('已复制到剪贴板（仅本机）'); }
    });

    // keyboard
    document.addEventListener('keydown',e=>{
      const tag=(e.target.tagName||'').toLowerCase(); const typing=['input','textarea','select'].includes(tag);
      if(e.key==='Escape'){ closeCmd(); closeTemp(); closeHelp(); closeOverlay('cmdk'); closeOverlay('tempModal'); closeOverlay('settingsModal'); closeOverlay('presetModal'); return; }
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){ e.preventDefault(); openCmd(); return; }
      if(!typing && e.key===' '){ e.preventDefault(); setPaused(!paused); return; }
    });

    // live rows
    const tbody=$('#packetTable tbody'); let seq=132;
    setInterval(()=>{
      if(paused || currentState !== 'normal') return;
      const now=new Date();
      const t=[String(now.getHours()).padStart(2,'0'),String(now.getMinutes()).padStart(2,'0'),String(now.getSeconds()).padStart(2,'0')].join(':')+'.'+String(now.getMilliseconds()).padStart(3,'0');
      const isTx=seq%2===0; const tr=document.createElement('tr'); tr.dataset.kind=isTx?'tx modbus':'rx modbus'; tr.className='row-new';
      tr.innerHTML=isTx ? `<td class="mono-cell">${t}</td><td><span class="dir tx">↑ TX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">请求 #${seq} · 读保持寄存器 40001 × 10</td><td class="num mono-cell">12</td><td class="raw">00 ${seq.toString(16).padStart(2,'0')} 00 00 00 06 01 03 00 00 00 0A</td>` : `<td class="mono-cell">${t}</td><td><span class="dir rx">↓ RX</span></td><td class="mono-cell">TCP-C-01</td><td class="mono-cell">Modbus/TCP</td><td class="sum">响应 #${seq} · 20 字节 · 10 寄存器</td><td class="num mono-cell">20</td><td class="raw">00 ${seq.toString(16).padStart(2,'0')} 00 00 00 14 01 03 14 04 B0 00 FF …</td>`;
      tbody.appendChild(tr); seq++; liveTotal++;
      while(tbody.children.length>30) tbody.removeChild(tbody.firstElementChild);
      filterPackets();
      const sc=$('#packetScroll'); if(sc) sc.scrollTop=sc.scrollHeight;
    },4200);
  }

  init();
})();

