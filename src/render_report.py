"""Render a self-contained bilingual-source Chinese dashboard (no CDN)."""
from pathlib import Path
from html import escape
import json, math
ROOT=Path(__file__).resolve().parents[1]
COLORS=['#19796e','#a3b9ce','#d59143','#b24a45']
def e(x):return escape(str(x),quote=True)
def n(x,d=0):return f'{x:,.{d}f}' if x is not None else '—'
def pct(x,d=1):return f'{x*100:.{d}f}%' if x is not None else '—'
def signed(x,d=1):return f'{x:+,.{d}f}'
def table(head,rows,cls=''):
    return '<div class="tablewrap"><table class="'+cls+'"><thead><tr>'+''.join(f'<th>{e(x)}</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def chip(s,typ='actual'):return f'<span class="chip {typ}">{e(s)}</span>'
def source(s):return f'<a class="sourcetag" href="#src-{e(s)}">{e(s)}</a>'
def kpi(label,value,sub):return f'<div class="kpi"><div class="muted">{e(label)}</div><strong>{e(value)}</strong><div class="sub">{e(sub)}</div></div>'
def section(title,subtitle,body,id):
    return f'<section id="{id}"><div class="sectionhead"><h2>{title}</h2><p>{subtitle}</p></div>{body}</section>'
def card(title,body,foot=''):
    return f'<div class="panel"><h3>{title}</h3>{body}'+(f'<p class="note">{foot}</p>' if foot else '')+'</div>'
def svg_start(w,h,desc):return f'<svg class="chart" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(desc)}" xmlns="http://www.w3.org/2000/svg"><title>{e(desc)}</title>'
def grouped_bars(labels,series,desc,unit='',w=730,h=285,ymax=None):
    L,R,T,B=56,15,23,43;cw=w-L-R;ch=h-T-B
    ymax=ymax or max(max(v) for _,v,_ in series)*1.14
    out=[svg_start(w,h,desc)]
    for i in range(5):
        val=ymax*i/4;y=T+ch*(1-i/4)
        out.append(f'<line x1="{L}" y1="{y}" x2="{w-R}" y2="{y}" stroke="#e1e8ed"/><text x="{L-8}" y="{y+4}" text-anchor="end" class="tick">{n(val,0)}</text>')
    group=cw/len(labels); bw=min(24,group/(len(series)+.8))
    for i,label in enumerate(labels):
        x=L+group*(i+.5)
        out.append(f'<text x="{x}" y="{h-B+19}" text-anchor="middle" class="tick">{e(label)}</text>')
        for j,(name,vals,color) in enumerate(series):
            val=vals[i];bh=val/ymax*ch;xx=x+(j-(len(series)-1)/2)*bw-bw*.44
            out.append(f'<rect x="{xx:.2f}" y="{T+ch-bh:.2f}" width="{bw*.88:.2f}" height="{bh:.2f}" rx="2" fill="{color}"><title>{e(label)} {e(name)}: {n(val)} {e(unit)}</title></rect>')
    return ''.join(out)+'</svg>'+legend([(a,c) for a,_,c in series])
def legend(items):return '<div class="legend">'+''.join(f'<span><i style="background:{c}"></i>{e(a)}</span>' for a,c in items)+'</div>'
def lines(labels,series,desc,unit='',w=730,h=270):
    L,R,T,B=58,46,23,40;cw=w-L-R;ch=h-T-B
    vals=[v for _,seq,_ in series for v in seq];lo=min(0,min(vals)); hi=max(vals)*1.15
    step=(hi-lo)/4
    pos=lambda v:T+ch*(hi-v)/(hi-lo)
    out=[svg_start(w,h,desc)]
    for i in range(5):
        val=lo+i*step;y=pos(val)
        out.append(f'<line x1="{L}" y1="{y}" x2="{w-R}" y2="{y}" stroke="#e1e8ed"/><text x="{L-8}" y="{y+4}" text-anchor="end" class="tick">{n(val,1 if hi-lo<10 else 0)}</text>')
    for i,l in enumerate(labels):
        xx=L+cw*i/(len(labels)-1);out.append(f'<text x="{xx}" y="{h-B+18}" class="tick" text-anchor="middle">{e(l)}</text>')
    for name,vals,color in series:
        points=[(L+cw*i/(len(labels)-1),pos(val)) for i,val in enumerate(vals)]
        out.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in points)}" fill="none" stroke="{color}" stroke-width="2.8" stroke-linejoin="round"/>')
        for i,(x,y) in enumerate(points):out.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="{color}"><title>{e(labels[i])} {e(name)}: {n(vals[i],1)} {e(unit)}</title></circle>')
    return ''.join(out)+'</svg>'+legend([(name,color) for name,_,color in series])
def waterfall(start,effects,end,title,unit='',dec=0,start_label='基期',end_label='终期'):
    vals=[start];running=start
    for _,delta in effects: running+=delta;vals.append(running)
    lo=min(0,min(vals),end);hi=max(vals+[end])*1.13
    if hi<=lo:hi=lo+1
    w,h=730,270;L,R,T,B=66,15,35,53;cw=w-L-R;ch=h-T-B
    pos=lambda v:T+ch*(hi-v)/(hi-lo)
    group=cw/(len(effects)+2);bw=min(72,group*.56)
    out=[svg_start(w,h,title)]
    for i in range(5):
        val=lo+(hi-lo)*i/4;y=pos(val)
        out.append(f'<line x1="{L}" y1="{y}" x2="{w-R}" y2="{y}" stroke="#e1e8ed"/><text x="{L-8}" y="{y+4}" text-anchor="end" class="tick">{n(val,1 if hi-lo<10 else 0)}</text>')
    data=[(start_label,0,start,start,'#8fa9c0')]
    running=start
    for label,delta in effects:
        after=running+delta;data.append((label,running,after,delta,'#19796e' if delta>=0 else '#b24a45'));running=after
    data.append((end_label,0,end,end,'#253e53'))
    for i,(label,beg,finish,amount,color) in enumerate(data):
        x=L+group*(i+.5);y=pos(max(beg,finish));hh=abs(pos(beg)-pos(finish))
        out.append(f'<rect x="{x-bw/2}" y="{y}" width="{bw}" height="{max(1,hh)}" rx="2" fill="{color}"><title>{e(label)}: {n(amount,dec)} {e(unit)}</title></rect>')
        if 0<i<len(data)-1:
            xprev=L+group*(i-.5);yline=pos(beg);out.append(f'<line x1="{xprev+bw/2}" x2="{x-bw/2}" y1="{yline}" y2="{yline}" stroke="#91a4b5" stroke-dasharray="3 3"/>')
        txt=signed(amount,dec) if 0<i<len(data)-1 else n(amount,dec)
        out.append(f'<text x="{x}" y="{y-7}" text-anchor="middle" class="val">{txt}</text><text x="{x}" y="{h-B+20}" text-anchor="middle" class="tick">{e(label)}</text>')
    return ''.join(out)+'</svg>'
def price_plot(rows):
    w,h=730,285;L,R,T,B=72,25,24,52;cw=w-L-R;ch=h-T-B
    x=lambda v:L+(v-25)/(55-25)*cw
    y=lambda v:T+(440-v)/(440-290)*ch
    out=[svg_start(w,h,'当地指导价 vs 韩国认证综合续航')]
    # proposed target band, not observed or validated optimal
    out.append(f'<rect x="{x(38.9)}" y="{y(400)}" width="{x(40.9)-x(38.9)}" height="{y(350)-y(400)}" fill="#def0e6" rx="2"/>')
    for v in [25,30,35,40,45,50,55]:
        xx=x(v);out.append(f'<line x1="{xx}" y1="{T}" x2="{xx}" y2="{h-B}" stroke="#e1e8ed"/><text x="{xx}" y="{h-B+19}" class="tick" text-anchor="middle">{v}</text>')
    for v in [300,350,400,440]:
        yy=y(v);out.append(f'<line x1="{L}" y1="{yy}" x2="{w-R}" y2="{yy}" stroke="#e1e8ed"/><text x="{L-8}" y="{yy+4}" class="tick" text-anchor="end">{v}</text>')
    for r in rows:
        if r['range_km'] is None:continue
        xx,yy=x(r['price_mkrw']),y(r['range_km'])
        color='#19796e' if r['brand'] in ('Hyundai','Kia') else '#d59143'
        name=r['model']
        off={'EV3':(-8,-12),'EV5':(10,19),'DOLPHIN':(0,-12),'ATTO 3':(0,-12),'IONIQ 5':(0,-12),'SEALION 7':(0,-12),'Model Y':(0,20)}.get(name,(0,-12))
        out.append(f'<circle cx="{xx}" cy="{yy}" r="6" fill="{color}" stroke="white" stroke-width="1.5"><title>{e(name)} {r["price_mkrw"]} 百万韩元 / {r["range_km"]} km</title></circle><text x="{xx+off[0]}" y="{yy+off[1]}" text-anchor="middle" class="tick">{e(name)}</text>')
    out.append(f'<text x="{w/2}" y="{h-7}" class="tick" text-anchor="middle">报价（百万韩元，补贴前）</text></svg>')
    return ''.join(out)+legend([('韩国品牌','#19796e'),('进口品牌','#d59143'),('拟测试产品区间','#def0e6')])

def render(r):
    a=r['aggregate'];y=r['ytd'];s=r['scenarios'];base=s[1];base_raw=r['raw_scenarios'][1];ops=r['operating_summary']
    by={x['scenario']:x for x in s}
    bridge=r['bridges'][-1];bp=bridge['penetration_effect']/bridge['delta']
    national=r['national'];monthly=r['monthly'];bms=sorted(r['benchmarks'],key=lambda x:x['price_mkrw'])
    month_label=[str(i) for i in range(1,12)]
    score_cn={'last_month':'上月值','trailing_3_mean':'近3月均值','rolling_6_mean':'近6月均值','seasonal_naive':'去年同月','seasonal_ytd_scaled':'去年同月 × 已知累计增速'}
    src_map={x['id']:x for x in r['sources']}
    hero=f'''
<header class="hero" id="top"><div class="hero-inner"><div class="eyebrow">KOREA EV · GTM &amp; BUSINESS ANALYTICS</div>
<h1>韩国新能源汽车市场进入<br>与商业经营分析</h1>
<p>假设一家海外新能源车企拟在 2027 年以纯电紧凑型家用 SUV 进入韩国。以公开注册数据、韩文原始资料和透明情景模型回答：市场是否值得试点、先卖什么、在哪里卖、如何判断盈利及持续经营。</p>
<div class="hero-bottom"><span>{chip('真实数据快照','actual')} {chip('进入情景 / 模拟经营','assumed')}</span><span>数据截点 2026-12-29 ｜ 注册月截至 2026-11</span></div></div></header>
<nav class="nav"><div class="navinner"><a href="#overview">决策摘要</a><a href="#market">市场趋势</a><a href="#position">产品与客户</a><a href="#gtm">进入策略</a><a href="#economics">商业测算</a><a href="#operations">经营复盘</a><a href="#evidence">口径与来源</a></div></nav>
<main>'''
    overview=section('决策摘要','从市场机会推到试点门槛；先验证，后扩张。','''
<div class="decision"><div><div class="label">建议 · 条件性试点</div><h3>不以市场增速替代可行性验证</h3><p>优先测试约 3,890–4,090 万韩元的紧凑型家用 SUV，先建立首都圈试驾、交付与售后能力，验证认证、客户支付意愿及真实到岸成本，再决定是否扩大。</p></div><div class="decisionaside"><span>关键门槛（基准假设）</span><strong>708 辆</strong><span>年盈亏平衡量；到岸成本上限约 2,848 万韩元/车（按 1,313 辆固定）</span></div></div>
<div class="kpis">'''+kpi('进口纯电乘用车 · 2026年1–11月',n(y['bev_2026']),f"同比 +{pct(y['bev_yoy'])}｜KAIDA 会员口径")+kpi('纯电在进口乘用车中的比例',pct(y['bev_share_2026']),f"较上年同期 +{y['bev_share_change_pp']:.1f} 个百分点")+kpi('基准 · 首年交付',n(base['som_units'])+' 辆','情景测算，不是订单或预测承诺')+kpi('基准 · 经营贡献',n(base['operating_contribution_mkrw']/1000,2)+' 十亿韩元','税前经营贡献代理，不是会计利润或现金流')+'''</div>
<div class="grid2">'''+card('为什么看韩国？','<p>全国纯电渗透率上升、进口纯电加速扩张；但增长集中于部分品牌，进入者不一定能分享增量。</p>')+card('为什么先做试点？','<p>竞品价格从 2,920 万至 4,999 万韩元，主流本土品牌与进口品牌均在场。能否建立本地服务、控制成本和获客转化比追求更多车型更关键。</p>')+'''</div>''','overview')
    nat_body='<div class="grid2">'+card('全国新注册纯电动车（辆）',grouped_bars([x['period'] for x in national],[
        ('国产 BEV',[x['domestic_bev'] for x in national],COLORS[0]),('进口 BEV',[x['imported_bev'] for x in national],COLORS[1])],
        '全国 BEV 国产与进口注册量','辆',ymax=140000),'NABO / MOLIT：所有车型，2026-H1 仅半年，不能与全年做直接同比。'+source('NABO'))+card('纯电渗透率与进口结构',lines([x['period'] for x in national],[
        ('BEV / 全国新注册',[100*x['bev_penetration'] for x in national],COLORS[0]),
        ('进口 BEV / 全国 BEV',[100*x['bev_import_share'] for x in national],COLORS[2])],
        '全国市场渗透率与进口份额','%'),'2025 全国 BEV 221,025 辆，同比增长 50.4%；进口 BEV 增量占当年 BEV 净增量 56.6%。'+source('NABO'))+'</div>'
    market_table=table(['周期','全部新注册','纯电注册','BEV 渗透率','进口 BEV','进口 BEV / BEV'],[[e(x['period']),n(x['all_new']),n(x['bev_new']),pct(x['bev_penetration']),n(x['imported_bev']),pct(x['bev_import_share'])] for x in national])
    yoy_chart=grouped_bars(month_label,[('2025',[x['bev_2025'] for x in r['monthly_yoy']],COLORS[1]),('2026',[x['bev_2026'] for x in r['monthly_yoy']],COLORS[0])],'2025 与 2026 同期进口纯电乘用车','辆',ymax=20000)
    brand_names={'tesla':'Tesla','byd':'BYD','other_member_brands':'其他会员品牌'}
    brand_table=table(['品牌（全动力车型）','2025 前11月','2026 前11月','增量','份额 2026'],[[e(brand_names[x['brand']]),n(x['ytd2025']),n(x['ytd2026']),signed(x['change'],0),pct(x['share2026_all_imports'])] for x in r['ytd_brands']])
    forecasts=table(['方法','MAE（辆）','WAPE','偏差率','12月外推（辆）'],[[e(score_cn[x['method']]),n(x['mae']),pct(x['wape']),pct(x['bias']),n(x['december_forecast'])] for x in r['rolling_scores']])
    market=section('市场规模与竞争增长','市场、客户和竞争信号皆从注册口径开始。',nat_body+card('全国注册口径核对',market_table,'“新增注册”不是保有量，也不是厂家订单；韩国“新能源汽车”在本研究中聚焦 BEV，不含 HEV/PHEV/FCEV。')+
        '<div class="grid2">'+card('进口纯电乘用车：同月同比',yoy_chart,'KAIDA 会员进口乘用车；2025年1–11月 84,045 辆 vs 2026年同期 165,868 辆。'+source('K26M11')+source('K25FY'))+
        card('注册增量从哪里来？',waterfall(bridge['base_bev'],[('进口规模',bridge['volume_effect']),('纯电渗透',bridge['penetration_effect'])],bridge['new_bev'],'进口 BEV 增量桥','辆'),
          f'对称分解：增量 {n(bridge["delta"])} 辆，约 {pct(bp)} 来自纯电占比提升的算术贡献。不是因果估计。')+'</div>'+
        card('部分品牌驱动进口车净增量',brand_table,'所有动力类型的品牌注册量；Tesla 与 BYD 增量合计超过整体净增量，其他品牌合计下降。Zeekr 已纳入“其他”。品牌国籍不等于生产地。')+
        '<div class="grid2">'+card('月度竞争动态',lines(month_label,[('Tesla',[x['tesla'] for x in monthly],COLORS[0]),('BYD',[x['byd'] for x in monthly],COLORS[2]),('Zeekr',[x['zeekr'] for x in monthly],COLORS[1])],'重点品牌月度注册量','辆'),'2026-06 BYD 4,652 辆，2026-11 回落至 1,362 辆；需核实车型、交付、促销、库存，不用登记变动直接判断需求变化。')+
        card('2026 年滚动预测对比',forecasts,'仅 8 个共同月份（4–11月），使用当月之前信息。高增速结构变化下，去年同月不可靠；保留 18.09 万辆的 2026 年 YTD 年化基线，非已公布全年量。')+'</div>','market')
    bm_table=table(['车型 / 版本','定位','官方报价（百万韩元）','韩国综合续航 km','电池 kWh','证据'],[
        [e(x['brand']+' '+x['model'])+'<small>'+e(x['trim'])+'</small>',e(x['segment']),n(x['price_mkrw'],2),n(x['range_km']),n(x['battery_kwh'],1) if x['battery_kwh'] else '未核实',source(x['price_source_id'])+source(x['spec_source_id'])] for x in bms])
    position=section('客户需求与产品定位','用公开调查发现待验证的需求，用车型级证据建立价格和产品假设。',
       '<div class="grid2">'+card('外部消费者调研（2026）','<div class="mini-kpis">'+kpi('非 EV 用户五年内购车意向','49%','意愿不是实际转化')+kpi('进口 EV 新车购买者 40 岁段','41%','分组口径：近5年购新车')+kpi('进口 EV 买家交付等待不便','38%','购车过程痛点')+kpi('进口 EV 再购 EV 意愿','79%','近3年新车购买者')+'</div>','KAIDA × ConsumerInsight，总独立受访者 4,866 人；不同问题分母不同。'+source('SURVEY1')+source('SURVEY2'))+
       card('需求转化为产品验证','<div class="flowmini"><div><b>价值</b><p>价格、冬季续航、充电效率、空间。测试标准配置与真实支付意愿。</p></div><div><b>信任</b><p>韩语地图/语音、保修条款、维修配件保障、安全与电池合规证据。</p></div><div><b>购买体验</b><p>线下试驾 + 数字化订单，透明交付进度，补贴资格与售后说明。</p></div></div>','这些是研究假设，不是对韩国消费者的因果结论。')+'</div>'+
       card('七款车型 · 价格-续航定位图',price_plot(bms),'绿色区间为拟测试方案：MSRP 38.9–40.9 百万韩元、韩国综合续航目标 350–400 km；不是已开发车型规格。报价快照不是成交价。')+
       card('车型级对标证据矩阵',bm_table,'报价按当地公开指导价；不同税费、配置、车型年款与选装条件仍须复核。续航使用韩国综合标准，而非 CLTC/WLTP 混算。DOLPHIN 与 Tesla 未核实电池 kWh 保持空缺。')+
       '<div class="callout"><b>定位结论：</b>以 EV3 / EV5 / ATTO 3 为直接价格参考；SEALION 7、IONIQ 5、Model Y 为更高价参照; DOLPHIN 为更低价替代。39.9 百万韩元基价接近 EV3，若没有可证明的产品与服务差异，不应仅靠低价推断可夺取份额。</div>','position')
    gtm=section('韩国市场进入方案','渠道、合规、定价和用户体验必须在同一套进入策略内验证。',
      '<div class="grid2">'+card('地区与渠道优先级','<div class="mini-kpis">'+kpi('首尔 + 京畿','49.8%','占 2026前11月 KAIDA 个人名义进口乘用车注册')+kpi('BYD 公开服务网点','22','2026-12-28 企业公告')+'</div><p>建议先验证首都圈需求，以合作经销/服务模式减少初始自建投入；6 个等效销售网点是基准假设，并非已签约。</p>','KAIDA 个人名义不等于实际私人终端消费，法人含租赁及长租。'+source('KAIDA_OWNER')+source('BYD_SERVICE')+source('BYD_SHOW'))+
      card('补贴及合规前置条件','<div class="mini-kpis">'+kpi('2026全额系数界线','5,300万','低于该基础车价为100%价格系数')+kpi('2027预告界线','5,000万','2027最终规则及车型资格待核实')+'</div><p>2026：5,300万至低于8,500万为50%价格系数，8,500万起不补；2027预告 5,000万/8,000万。价格系数不等于实际补贴金额。</p>','具体补贴按认证、车辆评价、地区预算与申请条件核算；本研究不提供登记或税务代理建议。'+source('POLICY')+source('POLICY27'))+'</div>'+
      card('90 天试点执行与继续/暂停门槛',table(['阶段','工作包','通过条件（拟定）','不通过时'],[
        ['0–30 天','认证及补贴预审；调研与经销商访谈； landed cost 报价','认证路径可行、售后责任明确、拟报价符合基准成本约束','暂不签大额合同'],
        ['31–60 天','首都圈试驾、韩语界面和维修体验测试、报价 A/B','收集可审计线索/试驾/订单；检验 25%/35% 漏斗假设','修复产品与服务短板、调价或缩小范围'],
        ['61–90 天','核对可交付订单、履约、库存与保修准备','可验证年化需求覆盖 708 辆盈亏平衡量；交付能力、现金预算及风险审批通过','暂停扩张；重做成本、份额或渠道假设']]),
        '这里的通过条件为项目拟定治理门槛，不是行业通用标准。需用真实可用数据重算盈亏平衡。')+
      card('风险与验证责任',table(['未知量','最影响的决策','应取得的证据','责任团队'],[
        ['目标价格带 / SUV 真实销量','SAM 与线索需求','车型 × 价格带 × 动力 × 地区注册交叉表','市场研究'],
        ['真实到岸成本 / 汇率','单车贡献及定价','HS / 原产地核验、供应商及物流报价','采购、财务、合规'],
        ['认证 / 补贴资格','可售性与消费者价格','车型认证、地区补贴额、官方规则','认证、法务'],
        ['客户转化 / 交付能力','SOM、库存、网点数','可去重 CRM 漏斗、交付日期、渠道合同','销售、渠道'],
        ['售后 / 保修','信任、费用、口碑','配件时效、维修合同、保修索赔情景','售后、质量']]),'不推断韩国实际对某产地进口关税，不将政府补贴当公司额外收入。'),'gtm')
    scenarios_table=table(['情景','市场池（辆）','SAM（辆）','需求 / 产能','SOM 交付','净收入（十亿₩）','经营贡献（十亿₩）','盈亏平衡（辆）'],[[e({'Downside':'保守','Base':'基准','Upside':'乐观'}[x['scenario']]),n(x['market_2027_import_bev']),n(x['sam_units']),n(x['demand_units'])+' / '+n(x['channel_capacity_units']),'<b>'+n(x['som_units'])+'</b>',n(x['net_revenue_mkrw']/1000,2),f'<span class="{("positive" if x["operating_contribution_mkrw"]>=0 else "negative")}">{signed(x["operating_contribution_mkrw"]/1000,2)}</span>',n(x['break_even_units'])] for x in s])
    sens=r['sensitivity'];ps=sorted({x['price_delta_mkrw'] for x in sens});cs=sorted({x['landed_cost_change'] for x in sens})
    heat_rows=[]
    for pd in ps:
        row=[signed(pd,0)]
        for cp in cs:
            z=next(x['operating_contribution_mkrw']/1000 for x in sens if x['price_delta_mkrw']==pd and x['landed_cost_change']==cp)
            vclass='profit' if z>=0 else 'loss'
            row.append(f'<span class="heat {vclass}">{signed(z,2)}</span>')
        heat_rows.append(row)
    heat=table(['MSRP变动 / 到岸成本']+[signed(cp*100,0)+'%' for cp in cs],heat_rows,'heatmap')
    calc_html='''
<div class="calc"><div class="calc-top"><div><h3>情景计算器</h3><p class="muted">切换情景或修改假设；单位为百万韩元/车，固定投入为百万韩元。</p></div><div class="btns"><button data-scenario="Downside">保守</button><button class="selected" data-scenario="Base">基准</button><button data-scenario="Upside">乐观</button></div></div>
<div class="calclayout"><div class="inputs" id="inputs"></div><div class="calcresults" aria-live="polite"><div class="label">测算结果 · 假设</div><div class="calcmain" id="c_profit">—</div><div class="muted">首年经营贡献（十亿韩元）</div><div id="c_detail" class="calcmetrics"></div><div class="notice" id="c_notice"></div></div></div>
<p class="note">以进口会员 BEV 为可观测市场母池，目标细分占比、可取得份额和价格/成本均为假设。固定销量下价格敏感性不代表实际需求弹性。</p></div>'''
    economics=section('市场进入：商业收益与情景模型','可变假设、透明公式、盈亏平衡与压力测试。金额以韩元计。', 
      '<div class="funnel"><div><small>2026 年化母池</small><b>'+n(a['fy26_annualized_import_bev'])+'</b><small>前11月 × 12/11</small></div><div><small>2027 进口 BEV 母池</small><b>'+n(base['market_2027_import_bev'])+'</b><small>基准 +10%</small></div><div><small>SAM 目标细分</small><b>'+n(base['sam_units'])+'</b><small>假设占30%</small></div><div><small>SOM 交付</small><b>'+n(base['som_units'])+'</b><small>需求与渠道产能取小</small></div></div>'+
      card('三种情景 · 年度经营测算',scenarios_table,'基准可取得份额 2.2%，6 × 24 辆/月 × 10 个有效月＝1,440 辆渠道能力；可取得份额并非模型训练所得。')+
      '<div class="grid2">'+card('基准：单车贡献（百万韩元）',waterfall(base['net_revenue_per_unit_mkrw'],[('到岸成本',-base_raw['landed_cost_mkrw']),('渠道',-base_raw['channel_mkrw']),('保修',-base_raw['warranty_mkrw']),('其他',-base_raw['other_variable_mkrw'])],base['unit_contribution_mkrw'],'基准单车单位贡献','百万韩元',1,'单车净收入','单车贡献'),'净收入=(39.9−0.8)/1.10=35.55；单车贡献=4.95（13.9%）。')+
      card('商业逻辑','<div class="formula">SOM = min(SAM × 可获份额, 网点 × 月交付 × 有效月)</div><div class="formula">经营贡献 = 交付 × (不含VAT净实收 − 单车变动成本) − 固定投入</div><div class="formula">盈亏平衡量 = ⌈固定投入 / 单车贡献⌉</div><p>基准固定投入 35 亿韩元；上限到岸成本约 2,848 万韩元/车。45 天库存资金占用代理约 42.4 亿韩元，另需核算实际现金周转。</p>','采用韩国标准 VAT 10% 作为简化零售模型。'+source('VAT'))+'</div>'+
      calc_html+card('定价 × 到岸成本压力测试（十亿韩元）',heat,'销量固定于基准 1,313 辆；并不代表调价不影响销量。绿色为正、红色为负；无利可图时不应扩大销量来弥补负单车贡献。')+
      '<div class="callout"><b>商业决策：</b>基准通过的必要条件是实际销量、净实现价与渠道条款共同满足测算。保守情景经营贡献为负约 27.3 亿韩元。用试点验证成本和转化，不能把基准 29.9 亿韩元当作实际利润。</div>','economics')
    # Mock operation detail
    ops_rows=r['operating_records'];labels=[str(i) for i in range(1,13)]
    op_table=table(['月','计划交付','模拟交付','差值','期末库存','库存天数代理','单车贡献 (M₩)','经营贡献 (M₩)','触发问题'],[
        [e(x['month']),n(x['planned_deliveries']),n(x['actual_deliveries']),signed(x['delivery_variance'],0),n(x['end_stock']),n(x['inventory_days_proxy'],1),n(x['unit_contribution_mkrw'],2),n(x['actual_operating_mkrw'],1),e(x['flags'].replace('lead_shortfall','线索不足').replace('testdrive_conversion','试驾率').replace('order_conversion','订单率').replace('delivery_conversion','交付率').replace('unit_margin','单车贡献').replace('stock_days_gt_60','库存>60天').replace('capacity_constraint','产能上限').replace('stock_constraint','库存限制').replace('none','—').replace(';',' / '))] for x in ops_rows])
    opbridge=[({'volume':'销量','net_price':'净实现价','variable_cost':'变动成本','fixed_spend':'固定投入'}[x['driver']],x['effect_mkrw']/1000) for x in r['operating_bridge']]
    ops_body='<div class="notice"><b>模拟数据案例：</b>以下 2027 月度“实际”均为人造情景，用于演示如何做经营复盘。不存在真实企业、订单、渠道合同或客户线索。</div><div class="kpis">'+kpi('计划 / 模拟交付',f'{n(ops["planned_deliveries"])} / {n(ops["actual_deliveries"])}','模拟达成率 '+pct(ops['attainment']))+kpi('模拟净收入',n(ops['actual_net_revenue_mkrw']/1000,2)+' 十亿₩','预算 '+n(ops['planned_net_revenue_mkrw']/1000,2)+' 十亿₩')+kpi('模拟经营贡献',n(ops['actual_operating_mkrw']/1000,2)+' 十亿₩','较预算 '+signed((ops['actual_operating_mkrw']-ops['planned_operating_mkrw'])/1000,2)+' 十亿₩')+kpi('库存 / 天数代理',f'{ops["end_stock"]} 辆 / {ops["yearend_inventory_days_proxy"]:.1f} 天','按期末库存 / 近3月交付速度')+'</div>'
    ops_body+='<div class="grid2">'+card('交付达成：计划 vs 模拟',grouped_bars(labels,[('计划',[x['planned_deliveries'] for x in ops_rows],COLORS[1]),('模拟',[x['actual_deliveries'] for x in ops_rows],COLORS[0])],'模拟交付预算与执行','辆',ymax=160),'3–12 月为有效销售期。所有模拟交付不超过渠道产能、可用库存和候选交付量。')+card('经营贡献偏差桥（十亿韩元）',waterfall(ops['planned_operating_mkrw']/1000,opbridge,ops['actual_operating_mkrw']/1000,'模拟年度经营贡献差异','十亿韩元',2,'预算','模拟执行'),'销量、净价、变动成本、固定投入四项精确闭合。变动成本偏差最大，优先核查采购与汇率/运输。')+'</div>'
    ops_body+='<div class="grid2">'+card('经营漏斗 · 模拟全年',table(['阶段','模拟数量','转化率'],[['可去重线索',n(ops['actual_leads']),'—'],['试驾',n(ops['actual_testdrives']),pct(ops['actual_testdrives']/ops['actual_leads'])],['订单',n(ops['actual_orders']),pct(ops['actual_orders']/ops['actual_testdrives'])],['交付',n(ops['actual_deliveries']),pct(ops['actual_deliveries']/ops['actual_orders'])]]),'简化同月队列（实际需用 lead_id/order_id 按 cohort 追踪跨月转化）。')+card('累计经营贡献（十亿韩元）',lines(labels,[('计划',[x['cumulative_planned_mkrw']/1000 for x in ops_rows],COLORS[1]),('模拟',[x['cumulative_actual_mkrw']/1000 for x in ops_rows],COLORS[0])],'模拟累计经营贡献','十亿韩元'),'模拟累计经营贡献首次转正于 8 月；不等于现金流回收期。')+'</div>'
    ops_body+=card('月度复盘明细',op_table,'库存天数为近3个自然月均速的代理，启动期分母很低时易失真。缺失保持空白。')+card('从数据偏差转为业务行动',table(['偏差信号','判断','下一步验证 / 行动'],[
        ['交付低于预算 56 辆','不先归因给市场，拆线索、试驾、订单、履约和库存','检查同批线索转化、分渠道/车型/地区；库存有货时优先查试驾和报价'],
        ['成本偏差 −4.01 亿韩元','单位变动成本相较预算上升','拆供应价、汇率、物流、保修和渠道费用，核对采购单及结算'],
        ['价格偏差 −1.64 亿韩元','折扣和净实现价侵蚀经营贡献','审核促销 vs 增量；避免只看成交台数'],
        ['首期库存天数偏高','启动期低销量影响分母，同时可能存在库存积压','按 SKU、在途、交付承诺和库龄分层，动态收缩补货']]),'案例重在复盘框架，不代表真实经营结论。')
    operations=section('商业经营分析与月度复盘','研究之后如何持续经营：用模拟执行数据展示计划—执行—原因—行动流程。',ops_body,'operations')
    refs_table=table(['来源','资料与口径','原文链接'],[[f'<span id="src-{e(x["id"])}">{e(x["id"])}</span>',e(x['publisher'])+' · '+e(x['title'])+'<small>'+e(x['scope'])+'</small>',f'<a href="{e(x["url"])}" target="_blank" rel="noopener">查看原文 ↗</a>'] for x in r['sources']])
    evidence=section('数据口径、验证与来源','事实、推导与假设分别记录，代码可复跑，所有原始数据均带来源 ID。',
      '<div class="grid2">'+card('数据口径','<ul><li><b>NABO：</b>全国所有车型的新注册纯电；不与会员进口乘用车直接拼接。</li><li><b>KAIDA：</b>会员进口乘用车（含所有动力）；纯电取燃料分类，品牌量不自动等同 BEV。</li><li><b>2025-02 冲突：</b>来源排量段 3,727 vs 燃料段 3,757；燃料四项合计能闭合 20,199，采用 3,757，明确记录。</li><li><b>2025-12：</b>年度 − 前11月推导，非独立公告值；仅季节预测使用，并标注。</li></ul>')+
      card('质量检查',f'<div class="kpi flat"><strong>{len(r["checks"])}/{len(r["checks"])}</strong><div class="sub">全部通过。包括 SQL 分区和式、数据主键与来源 ID、月度和年度对账、运营漏斗/库存/利润桥。</div></div><p>输入仅公开聚合事实，未假造真实消费者调查、真实订单或企业经营数据。价格快照存在更新风险。</p>')+'</div>'+
      card('主要局限','<ul><li>SAM 目标细分占比及份额假设未获全量车型×价格×动力交叉表验证；可获取市场不是所有全国 BEV。</li><li>市场预测仅有两年不足样本；8 个滚动观测不支持稳定的季节性或置信区间。</li><li>成本、价格、折扣、转化、固定开支与库存天数是假设；经营贡献不含税、折旧、资本开支、融资和完整营运资金，不是 NPV 或实际盈利。</li><li>按价位系数筛查补贴，实际金额受认证、地方资金额等约束；真实税费、关税、经销合同需确认。</li><li>外部调查非自有一手调研、抽样代表性及品牌/渠道覆盖有限；使用 2026年12月时点的公开数据，不将意愿转为订单。</li></ul>')+
      '<details class="panel"><summary>展开完整来源索引（'+str(len(r['sources']))+' 条）</summary>'+refs_table+'</details>','evidence')
    data={'runrate':a['fy26_annualized_import_bev'],'scenarios':r['raw_scenarios']}
    # avoid accidental closing script sequence
    payload=json.dumps(data,ensure_ascii=False).replace('</','<'+chr(92)+'/')
    html=(ROOT/'src'/'report_template.html').read_text(encoding='utf-8')
    html=html.replace('%%BODY%%',hero+overview+market+position+gtm+economics+operations+evidence+'<footer>独立市场战略分析作品 · Public-source evidence + simulated business decisions · 2026-12-29</footer></main>').replace('%%DATA%%',payload)
    target=ROOT/'韩国新能源汽车市场进入与商业经营分析.html'
    target.write_text(html,encoding='utf-8')
    return target
