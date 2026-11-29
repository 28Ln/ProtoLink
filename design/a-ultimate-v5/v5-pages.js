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
    return {main:`
      ${metricsCard('链路脉搏','COM3 · 1 Hz',[
        ['RX RATE','312 <small>B/s</small>','↑ 稳定 · 60 s','accent'],['TX RATE','14 <small>B/s</small>','最近发送 14:32:18',''],
        ['CRC / PARITY','0','8N1 · 无校验错误',''],['UPTIME','02:14:36','独占端口 · 无重置','']])}
      ${card('实时收发流','RX 18,240 · TX 842',`${stream([
        ['14:31:52.104','TX','01 03 00 00 00 0A C5 CD','tx'],['14:31:52.118','RX','01 03 14 04 B0 00 FF 00 01 …','rx'],
        ['14:32:08.552','TX','01 06 00 01 00 FF D8 3A','tx'],['14:32:08.570','RX','01 06 00 01 00 FF D8 3A','rx'],
        ['14:32:11.903','RX','01 83 02 C0 F1','err'],['14:32:18.220','SYS','帧间隔 1,000 ms · 无流控 · 视图跟随','sys']
      ])}<div class="composer"><span class="mode">HEX</span><div class="input">01 03 00 00 00 0A</div><button class="btn" data-toast="原型示意：已复制请求帧">${ico('copy')}复制</button><button class="btn primary" data-toast="原型示意：已发送串口帧">${ico('bolt')}发送</button></div>`)}
      ${card('帧统计','LAST 60 s',cardB(table(['方向','帧数','字节','平均间隔','异常'],[
        `<td><span class="mini-tag ok">RX</span></td><td class="num mono-cell">18,240</td><td class="num mono-cell">184,320</td><td class="num mono-cell">18.4 ms</td><td><span class="mini-tag ok">0</span></td>`,
        `<td><span class="mini-tag">TX</span></td><td class="num mono-cell">842</td><td class="num mono-cell">8,420</td><td class="num mono-cell">1,000 ms</td><td><span class="mini-tag ok">0</span></td>`,
        `<td><span class="mini-tag warn">CRC</span></td><td class="num mono-cell">1</td><td class="num mono-cell">7</td><td class="num mono-cell">—</td><td><span class="mini-tag warn">已隔离</span></td>`
      ])))}
    `, context:`
      ${sessionHealth('端口健康','OPEN','COM3','SERIAL',[['端口','COM3 · CP210x'],['参数','9600 8N1 · 无流控'],['打开时长','02:14:36'],['占用','本会话独占'],['最近错误','0'],['写入缓冲','184,320 / 50,000'],['驱动','Silicon Labs CP210x']],sparkBlock('帧间隔 · 最近 60 s','min 16 / max 24','M0 24 L24 18 L48 21 L72 16 L96 19 L120 14 L144 20 L168 17 L192 15 L216 19 L240 16'))}
      ${eventsCard('事件流','LIVE',[['14:31:52','<b>串口打开</b> · COM3','ok'],['14:32:08','<b>写单寄存器</b> · 40002 = 255','ok'],['14:32:11','<b>异常响应</b> · EX 02','warn'],['14:32:18','<b>轮询恢复</b> · 12 ms','ok']])}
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
      ]) + footer('CRC16 自动计算 · 失败重试 2 次','<span class="ok">● 帧完整性正常</span>','1 Hz'))))}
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
      ])}<div class="composer"><span class="mode">JSON</span><div class="input">{"cmd":"read","addr":40001}</div><button class="btn primary" data-toast="原型示意：已发布到 commands">${ico('bolt')}发布</button></div>`)}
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
      ])}<div class="composer"><span class="mode">HEX</span><div class="input">00 06 00 00 00 06 01 04 00 00 00 04</div><button class="btn" data-toast="原型示意：已复制帧">${ico('copy')}复制</button><button class="btn primary" data-toast="原型示意：已发送 TCP 帧">${ico('bolt')}发送</button></div>`)}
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
      ])}<div class="composer"><span class="mode">HEX</span><div class="input">00 04 00 00 00 03 01 83 02</div><button class="btn" data-toast="原型示意：已复制数据报">${ico('copy')}复制</button><button class="btn primary" data-toast="原型示意：数据报已发送">${ico('bolt')}发送</button></div>`)}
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
        <div class="code-toolbar">${ico('terminal')}workspace/scripts/health_check.py<span class="spacer"></span><span>UTF-8 · LF</span><button class="btn" data-toast="原型示意：已保存脚本">保存</button><button class="btn primary" data-toast="原型示意：脚本已开始运行">${ico('play')}运行</button></div>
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
      ${card('转换工作区','HEX → TEXT',cardB(`<div class="form" style="grid-template-columns:1fr 1fr"><div class="field"><label>输入 <span class="hint">HEX</span></label><div class="input" style="height:auto;min-height:70px;align-items:flex-start;padding:7px">00 04 00 00 00 03 01 83 02</div></div><div class="field"><label>输出 <span class="hint">UTF-8</span></label><div class="input" style="height:auto;min-height:70px;align-items:flex-start;padding:7px">非法数据地址 · EX 02</div></div></div>${formFoot('转换只在内存中完成；导出时才落盘，输入不会被修改。',`<button class="btn" data-toast="原型示意：已复制输出">${ico('copy')}复制</button><button class="btn primary" data-toast="原型示意：转换完成">${ico('refresh')}转换</button>`)}`))}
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
    serial_studio:{subtitle:'首屏只显示实时流、帧统计与异常；端口、波特率与流控在“会话配置”弹框里。',primary:'发送',primaryIcon:'bolt',secondary:'会话配置',tabs:['实时流','帧统计','事件'],render:pageSerialV5,config:SESSION_CONFIGS.serial_studio},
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
      <div class="session-summary"><span class="dot"></span><b>${page.session}</b><span>${cfg.summary || page.addr}</span><span class="tag">${page.status || 'LOCAL'}</span></div>
      <div class="session-section">连接与协议参数</div>
      <div class="form">${cfg.fields.map(f=> f[0]==='select' ? select(f[1],f[2]) : field(f[1],f[2],f[3]||'')).join('')}</div>
      <div class="session-actions-note">${cfg.note}</div>
    `;
    openOverlay('sessionModal');
  }
