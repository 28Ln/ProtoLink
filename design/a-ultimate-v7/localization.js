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
    'SYS':'系统','RX':'接收','TX':'发送','IN':'接收','OUT':'发送','ERR':'错误','WARN':'预警',
    'LOCAL':'本机','LOCAL PROCESS':'本机进程','LOCAL DIAG':'本机诊断','TCP CLIENT':'TCP 客户端','TCP SERVER':'TCP 服务端',
    'RTU MASTER':'RTU 主站','REGISTER MONITOR':'寄存器监视','UDP SOCKET':'UDP 套接字','MQTT BROKER':'MQTT 服务端','SERIAL':'串口',
    'STDOUT':'标准输出','NO ACTIVE OBJECT':'无活动对象','FAIL 1':'失败 1','REFUSED 1':'已拒绝 1','LOSS 0':'丢包 0',
    'RETAINED 8':'保留 8','TODAY 6':'今日 6','TODAY 42':'今日 42','TODAY 18':'今日 18','LAST 4':'最近 4 条','LAST 5':'最近 5 条',
    'COM3':'COM3','UNIT 1':'单元 1','3 RUN':'3 项运行','P50 / P95':'P50 / P95','P95':'P95','CRC':'CRC','HEX':'HEX','TLS':'TLS',
    'MQTT / TLS':'MQTT / TLS','DNS':'DNS','JSON / CSV':'JSON / CSV','ABCD / UINT16':'ABCD / UINT16','UINT16 / ABCD':'UINT16 / ABCD',
    'RTU MASTER':'RTU 主站','TODAY 42':'今日 42','LAST 60 s':'最近 60 秒'
  }));
  const ZH_PATTERNS = [
    [/^LAST (\d+)$/,'最近 $1 条'],[/^TODAY (\d+)$/,'今日 $1'],[/^UNIT (\d+)$/,'单元 $1'],
    [/^EX (\d{2})$/,'异常 $1'],[/^MEM (\d+)%$/,'内存 $1%'],[/^(\d+) clients?$/,'$1 个客户端'],
    [/^(\d+) refused$/,'$1 个拒绝'],[/^(\d+) tools?$/,'$1 个工具'],[/^(\d+) rules?$/,'$1 条规则'],
    [/^(\d+) points?$/,'$1 个点位'],[/^(\d+) sessions?$/,'$1 个会话'],[/^(\d+) entries?$/,'$1 个入口'],
    [/^(\d+) targets?$/,'$1 个目标'],[/^RX ([\d,]+)$/,'接收 $1'],[/^TX ([\d,]+)$/,'发送 $1'],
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
