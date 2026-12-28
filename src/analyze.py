"""Reproducible market sizing & entry economics. Standard library only."""
from pathlib import Path
import csv, json, sqlite3, statistics, math
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'outputs'
OUT.mkdir(exist_ok=True)
VAT=.10

def read(name):
    with open(DATA/name,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def num(s):
    if s=='': return None
    try: return int(s)
    except (ValueError, TypeError):
        try: return float(s)
        except (ValueError, TypeError): return s
def convert(rows):
    return [{k:num(v) for k,v in r.items()} for r in rows]
def save_csv(name,rows):
    if not rows: return
    with open(OUT/name,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def mean(x): return statistics.mean(x)
def price_factor(price,year=2026):
    lo,hi=(53,85) if year==2026 else (50,80)
    return 1 if price<lo else .5 if price<hi else 0
def economics(p,q):
    net=(p['msrp_mkrw']-p['discount_mkrw'])/(1+VAT)
    variable=sum(p[k] for k in ['landed_cost_mkrw','channel_mkrw','warranty_mkrw','other_variable_mkrw'])
    unit=net-variable
    return dict(net_revenue_per_unit_mkrw=net,variable_cost_mkrw=variable,unit_contribution_mkrw=unit,
        contribution_margin=unit/net,net_revenue_mkrw=q*net,total_contribution_mkrw=q*unit,
        operating_contribution_mkrw=q*unit-p['fixed_launch_mkrw'],
        break_even_units=math.ceil(p['fixed_launch_mkrw']/unit) if unit>0 else None,
        break_even_msrp_mkrw=(variable+p['fixed_launch_mkrw']/q)*(1+VAT)+p['discount_mkrw'] if q>0 else None,
        effective_price_mkrw=p['msrp_mkrw']-p['discount_mkrw']-p['consumer_subsidy_mkrw'],
        inventory_proxy_mkrw=q*p['landed_cost_mkrw']*45/365)
def sql_audit(tables):
    con=sqlite3.connect(':memory:')
    for table,rows in tables.items():
        fields=list(rows[0])
        types=[]
        for key in fields:
            vals=[r[key] for r in rows if r[key] is not None]
            t='REAL' if vals and all(isinstance(x,(int,float)) for x in vals) else 'TEXT'
            types.append(f'"{key}" {t}')
        con.execute(f"CREATE TABLE {table} ({','.join(types)})")
        con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in fields)})",[[r[k] for k in fields] for r in rows])
    sql=(ROOT/'src/checks.sql').read_text()
    checks=[dict(check_name=name,failures=fail,status='PASS' if fail==0 else 'FAIL') for name,fail in con.execute(sql)]
    con.close()
    return checks

def main():
    national=convert(read('national_registrations.csv'))
    monthly=convert(read('import_monthly.csv'))
    ref=convert(read('import_reference.csv'))
    benchmarks=convert(read('product_benchmarks.csv'))
    customer=convert(read('customer_evidence.csv'))
    sources=read('sources.csv')
    # convert() treats year string as int; keep period keys stable in SQL.
    for r in national+ref: r['period']=str(r['period'])
    checks=sql_audit(dict(national=national,monthly=monthly,reference=ref,benchmarks=benchmarks,customer=customer,sources=sources))
    checks.append(dict(check_name='month_coverage_jan_to_nov',failures=int([r['month'] for r in monthly]!=[f'2026-{i:02d}' for i in range(1,12)]),status='PASS' if [r['month'] for r in monthly]==[f'2026-{i:02d}' for i in range(1,12)] else 'FAIL'))
    save_csv('data_quality_checks.csv',checks)
    if any(c['failures'] for c in checks): raise ValueError('Integrity check failed')
    nat=[]
    for i,r in enumerate(national):
        nat.append(dict(**r,bev_penetration=r['bev_new']/r['all_new'],bev_import_share=r['imported_bev']/r['bev_new'],
            bev_yoy=(r['bev_new']/national[i-1]['bev_new']-1) if i and r['months']==12 else None))
    save_csv('national_kpis.csv',nat)
    # Exact symmetric two-factor arithmetic bridge; no causality.
    def bridge(name,t0,b0,t1,b1):
        p0,p1=b0/t0,b1/t1
        v=(t1-t0)*(p0+p1)/2; mix=(p1-p0)*(t0+t1)/2
        assert abs(v+mix-(b1-b0))<1e-6
        return dict(comparison=name,base_bev=b0,new_bev=b1,delta=b1-b0,volume_effect=v,penetration_effect=mix)
    bridges=[bridge('National annual 2024 to 2025',national[3]['all_new'],national[3]['bev_new'],national[4]['all_new'],national[4]['bev_new']),
      bridge('KAIDA Nov 2025 to Nov 2026',29357,10757,monthly[-1]['total'],monthly[-1]['bev'])]
    save_csv('growth_bridge.csv',bridges)
    mm=[]
    for i,r in enumerate(monthly):
        mm.append(dict(**r,bev_share=r['bev']/r['total'],total_yoy=r['total']/r['prior_year_total']-1,
            bev_mom=r['bev']/monthly[i-1]['bev']-1 if i else None,
            private_share=r['private']/r['total'],seoul_gyeonggi_share_private=(r['gyeonggi_private']+r['seoul_private'])/r['private'],
            tesla_share_all_import=r['tesla']/r['total'],byd_share_all_import=r['byd']/r['total'],
            selected_chinese_brand_share_all_import=(r['byd']+r['zeekr'])/r['total']))
    save_csv('monthly_kpis.csv',mm)
    # Monthly business review: same-scope observed growth and brand residual.
    october,november=monthly[-2:]
    brand_bridge=[]
    for k in ['tesla','byd','zeekr']:
        brand_bridge.append(dict(component=k,october=october[k],november=november[k],delta=november[k]-october[k]))
    ot=october['total']-sum(october[k] for k in ['tesla','byd','zeekr'])
    nt=november['total']-sum(november[k] for k in ['tesla','byd','zeekr'])
    brand_bridge.append(dict(component='Other KAIDA member brands',october=ot,november=nt,delta=nt-ot))
    assert sum(x['delta'] for x in brand_bridge)==november['total']-october['total']
    save_csv('monthly_brand_bridge.csv',brand_bridge)
    # Small pseudo-out-of-sample expanding window: June-November, only prior months.
    vals=[r['bev'] for r in monthly]; records=[]
    methods={'last_month':lambda hist:hist[-1], 'trailing_3_mean':lambda hist:mean(hist[-3:]),
             'expanding_mean':lambda hist:mean(hist)}
    for i in range(5,len(vals)):
        for label,fn in methods.items():
            pr=fn(vals[:i]); records.append(dict(month=monthly[i]['month'],method=label,actual=vals[i],prediction=pr,absolute_error=abs(vals[i]-pr)))
    scores=[]
    for label,fn in methods.items():
        group=[r for r in records if r['method']==label]
        scores.append(dict(method=label,n=len(group),mae=mean([r['absolute_error'] for r in group]),
            wape=sum(r['absolute_error'] for r in group)/sum(r['actual'] for r in group),
            december_forecast=fn(vals),fy2026_estimate=sum(vals)+fn(vals)))
    scores.sort(key=lambda x:x['wape'])
    save_csv('forecast_backtest.csv',records); save_csv('forecast_scores.csv',scores)
    # Use the transparent year-to-date annualized baseline, not a best model picked on six months.
    base_runrate=sum(vals)*12/11
    scenarios=[]
    raw=convert(read('scenarios.csv'))
    for p in raw:
        tam=base_runrate*(1+p['market_growth_2027'])
        sam=tam*p['segment_fraction']
        demand=math.floor(sam*p['attainable_share'])
        capacity=p['outlets']*p['units_per_outlet_month']*p['productive_months']
        q=min(demand,capacity)
        econ=economics(p,q)
        scenarios.append(dict(scenario=p['scenario'],market_2027_import_bev=round(tam),
            sam_units=round(sam),demand_units=demand,channel_capacity_units=capacity,som_units=q,
            limiting_factor='demand' if demand<=capacity else 'channel',
            **econ,leads_required=math.ceil(q/(.25*.35*.85)) if q else 0))
    save_csv('entry_scenarios.csv',scenarios)
    base=next(x for x in raw if x['scenario']=='Base')
    base_out=next(x for x in scenarios if x['scenario']=='Base')
    q=base_out['som_units']
    # Sensitivities hold volume fixed; do not claim estimated elasticities.
    sensitivity=[]
    for price_delta in [-3,-2,-1,0,1,2,3]:
        for cost_pct in [-.10,-.05,0,.05,.10,.15]:
            p={**base,'msrp_mkrw':base['msrp_mkrw']+price_delta,'landed_cost_mkrw':base['landed_cost_mkrw']*(1+cost_pct)}
            e=economics(p,q)
            sensitivity.append(dict(price_delta_mkrw=price_delta,landed_cost_change=cost_pct,
                volume_fixed=q,unit_contribution_mkrw=e['unit_contribution_mkrw'],operating_contribution_mkrw=e['operating_contribution_mkrw'],
                break_even_units=e['break_even_units']))
    save_csv('sensitivity_grid.csv',sensitivity)
    volume_grid=[]
    for attainable in [.01,.015,.02,.022,.025,.03,.04]:
        for outlets in [3,4,5,6,8]:
            sam=base_runrate*(1+base['market_growth_2027'])*base['segment_fraction']
            vol=min(math.floor(sam*attainable),outlets*base['units_per_outlet_month']*base['productive_months'])
            e=economics(base,vol)
            volume_grid.append(dict(attainable_share=attainable,outlets=outlets,units=vol,operating_contribution_mkrw=e['operating_contribution_mkrw']))
    save_csv('volume_channel_grid.csv',volume_grid)
    policy=[dict(model=b['model'],trim=b['trim'],price_mkrw=b['price_mkrw'],indicative_2026_price_factor=price_factor(b['price_mkrw']),indicative_announced_2027_price_factor=price_factor(b['price_mkrw'],2027)) for b in benchmarks]
    save_csv('policy_price_screen.csv',policy)
    aggregate={
        'ytd_total':sum(r['total'] for r in monthly),'ytd_prior_total':sum(r['prior_year_total'] for r in monthly),
        'ytd_bev':sum(vals),'ytd_bev_share':sum(vals)/sum(r['total'] for r in monthly),
        'ytd_tesla':sum(r['tesla'] for r in monthly),'ytd_byd':sum(r['byd'] for r in monthly),'ytd_zeekr':sum(r['zeekr'] for r in monthly),
        'seoul_gyeonggi_private_share':sum(r['gyeonggi_private']+r['seoul_private'] for r in monthly)/sum(r['private'] for r in monthly),
        'fy26_annualized_import_bev':base_runrate,
        'nov_bev_yoy':november['bev']/10757-1,
        'nov_import_yoy':november['total']/29357-1,
        'national_bev_2025_yoy':national[4]['bev_new']/national[3]['bev_new']-1,
        'national_2025_import_contribution':(national[4]['imported_bev']-national[3]['imported_bev'])/(national[4]['bev_new']-national[3]['bev_new']),
        'base_margin':base_out['contribution_margin'],
        'base_unit_contribution_max_cost':base_out['net_revenue_per_unit_mkrw']-base['channel_mkrw']-base['warranty_mkrw']-base['other_variable_mkrw']-base['fixed_launch_mkrw']/q
    }
    result=dict(aggregate=aggregate,national=nat,monthly=mm,benchmarks=benchmarks,customer=customer,
        sources=sources,checks=checks,bridges=bridges,brand_bridge=brand_bridge,scores=scores,raw_scenarios=raw,
        scenarios=scenarios,sensitivity=sensitivity,volume_grid=volume_grid,policy=policy)
    (OUT/'analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(aggregate,indent=2))
    for s in scenarios: print(s['scenario'],s['som_units'],round(s['operating_contribution_mkrw'],2),s['break_even_units'])
    print('checks:',len(checks),'passed')
    return result

if __name__=='__main__':main()
