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
        <span class="stat"><em>RX</em> 18,240</span><span class="stat"><em>TX</em> 842</span><span class="stat"><em>ERR</em> 1</span><span class="stat warn"><em>BUF</em> 184,320 / 50,000</span>
      </div>
      ${card('接收区','COM3 · 最近 60 s',`
        <div class="rx-console both" id="serialRx">
          <div class="rx-toolbar">
            <div class="seg" role="group" aria-label="接收显示格式">
              <button type="button" data-rx-view="hex">HEX</button><button type="button" data-rx-view="str">STR</button><button type="button" class="on" data-rx-view="both">双栏</button>
            </div>
            <button class="mini-btn on" type="button" data-v6-switch>时间戳</button>
            <button class="mini-btn on" type="button" data-v6-switch>自动滚动</button>
            <button class="mini-btn" type="button" data-toast="原型示意：视图已暂停，后台继续接收">暂停</button>
            <button class="mini-btn" type="button" data-toast="原型示意：已复制当前接收内容">复制</button>
            <span class="spacer"></span>
            <input class="rx-search" type="text" placeholder="查找帧 / 地址 / 内容" aria-label="查找接收内容">
            <button class="mini-btn" type="button" data-toast="原型示意：已清空接收视图（原始证据未删）">清屏</button>
            <button class="mini-btn" type="button" data-toast="原型示意：接收日志已导出">保存</button>
          </div>
          <div class="rx-scroll">${rows.map(([t,d,text,hex,c])=>`<div class="rx-row ${c}"><span class="t">${t}</span><span class="d">${d}</span><div class="payload"><span class="textline">${text}</span><span class="hexline">${hex}</span></div></div>`).join('')}</div>
          <details class="rx-stats">
            <summary><b>帧统计</b><span>RX 18,240 · TX 842 · CRC 1</span></summary>
            <div class="stats-body"><div><span>RX 帧</span><b>18,240</b></div><div><span>TX 帧</span><b>842</b></div><div><span>平均间隔</span><b>18.4 ms</b></div><div><span>异常</span><b class="bad">1</b></div><div><span>接收字节</span><b>184,320</b></div><div><span>发送字节</span><b>8,420</b></div><div><span>写入缓冲</span><b>184,320 / 50,000</b></div><div><span>最近错误</span><b class="warn">CRC · 已隔离</b></div></div>
          </details>
        </div>
      `)}
      <section class="send-console" aria-label="发送控制台">
        <div class="send-toolbar">
          <div class="seg" role="group" aria-label="发送格式"><button type="button" class="on" data-send-fmt="hex">HEX</button><button type="button" data-send-fmt="str">STR</button></div>
          <span class="opt">编码 <b>UTF-8</b></span><span class="opt">行尾 <b>CRLF</b></span><span class="opt">校验 <b>None</b></span>
          <span class="spacer"></span>
          <button class="tool" type="button" data-toast="原型示意：DTR 已切换">DTR</button><button class="tool" type="button" data-toast="原型示意：RTS 已切换">RTS</button><button class="tool" type="button" data-toast="原型示意：当前帧已存为预设">存为预设</button>
        </div>
        <div class="send-entry">
          <div class="input"><span class="mode" id="sendFmtBadge">HEX</span><span id="serialSendText">01 03 00 00 00 0A</span></div>
          <button class="btn primary go" type="button" data-toast="原型示意：已发送当前帧">发送 <kbd>↵</kbd></button>
        </div>
        <div class="send-meta"><span>7 B · 预计写入 2 ms</span><span class="ok">● 端口可写</span><span>最近发送 14:32:18.220</span><span>队列 0</span></div>
        <details class="send-panel">
          <summary><svg class="ico"><use href="#i-clock"/></svg><b>定时发送</b><span>间隔 1,000 ms · 次数 0 · 未启用</span><span class="tag">OFF</span></summary>
          <div class="panel-body">
            <div class="panel-grid"><div class="mini-field"><span>间隔</span><b>1,000 ms</b></div><div class="mini-field"><span>次数</span><b>0 = 无限</b></div><div class="mini-field"><span>启动延迟</span><b>0 ms</b></div><div class="mini-field"><span>结束动作</span><b>停止</b></div></div>
            <div class="panel-foot"><span>下一次 14:32:20.100 · 已发送 842 次</span><span class="spacer"></span><button class="btn" type="button" data-toast="原型示意：定时发送已启动">开始定时</button><button class="btn ghost" type="button" data-toast="原型示意：定时发送已停止">停止</button></div>
          </div>
        </details>
        <details class="send-panel">
          <summary><svg class="ico"><use href="#i-layers"/></svg><b>顺序发送</b><span>3 步 · 循环 0 次 · 预计 1.1 s</span><span class="tag">IDLE</span></summary>
          <div class="panel-body">
            <div class="seq-mini"><div class="seq-row"><span class="n">01</span><span class="p">01 03 00 00 00 0A</span><span class="delay">+200 ms</span><span class="kind">等响应</span></div><div class="seq-row"><span class="n">02</span><span class="p">01 03 00 01 00 02</span><span class="delay">+100 ms</span><span class="kind">等响应</span></div><div class="seq-row"><span class="n">03</span><span class="p">01 06 00 02 00 FF</span><span class="delay">+500 ms</span><span class="kind">不等</span></div></div>
            <div class="panel-foot"><span>每步可设置延时、等待响应与失败策略</span><span class="spacer"></span><button class="btn" type="button" data-toast="原型示意：顺序发送已启动">开始顺序</button><button class="btn ghost" type="button" data-toast="原型示意：已打开序列编辑弹框">编辑序列</button></div>
          </div>
        </details>
        <div class="preset-strip"><span class="lab">快捷预设</span><button type="button" data-preset="AT">AT</button><button type="button" data-preset="01 03 00 00 00 0A">Modbus 读</button><button type="button" data-preset="01 06 00 02 00 FF">写 40002=255</button><button type="button" data-preset="48 65 6C 6C 6F">心跳帧</button><span class="spacer"></span><button class="manage" type="button" data-toast="原型示意：预设管理弹框">管理预设</button></div>
      </section>
    `, context:`
      ${card('运行状态','COM3 · OPEN',cardB(`
        <div class="status-line"><span class="dot"></span><b>COM3</b><span>CP210x · 9600 8N1</span><span class="spacer"></span><span class="tag">OPEN</span></div>
        <details class="status-fold" open><summary><b>链路</b><span class="sum">02:14:36</span></summary><div class="fold-body">${kv([['端口','COM3 · USB-SERIAL'],['参数','9600 8N1 · 无流控'],['占用','本会话独占'],['驱动','Silicon Labs CP210x']])}</div></details>
        <details class="status-fold"><summary><b>流量与缓冲</b><span class="sum">184k / 50k</span></summary><div class="fold-body">${kv([['接收','18,240 帧 · 184,320 B'],['发送','842 帧 · 8,420 B'],['平均间隔','18.4 ms'],['写入缓冲','184,320 / 50,000']])}</div></details>
        <details class="status-fold"><summary><b>错误与重试</b><span class="sum">CRC 1 · 已隔离</span></summary><div class="fold-body">${kv([['CRC','1 · 已隔离'],['校验位','0'],['溢出','0'],['重试','0 / 2']])}</div></details>
        <details class="status-fold"><summary><b>最近事件</b><span class="sum">14:32:18</span></summary><div class="fold-body">${kv([['14:31:52','串口打开 · COM3'],['14:32:08','写单寄存器 · 40002 = 255'],['14:32:11','异常响应 02 · 地址越界'],['14:32:18','轮询恢复 · CRC OK']])}</div></details>
      `,'status-card')}
    `};
  }
