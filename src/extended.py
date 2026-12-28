"""Year-on-year market bridge, rolling forecast, and labeled mock operating review."""
from analyze import ROOT, DATA, OUT, read, convert, save_csv, mean, economics
from pathlib import Path
import math, json, sqlite3

def extend(result):
    y25=convert(read('import_monthly_2025.csv'))
    m26=result['monthly']; y26=m26
    sources={s['id'] for s in result['sources']}
    fy25=next(r for r in convert(read('import_reference.csv')) if str(r['period'])=='2025')
    def check(name,ok):
        return dict(check_name=name,failures=int(not ok),status='PASS' if ok else 'FAIL')
    checks=[
        check('2025_unique_contiguous_months',[r['month'] for r in y25]==[f'2025-{i:02d}' for i in range(1,13)]),
        check('2025_fuel_partition',all(r['total']==sum(r[k] for k in ['bev','hybrid','gasoline','diesel']) for r in y25)),
        check('2025_fuel_nonnegative',all(min(r[k] for k in ['total','bev','hybrid','gasoline','diesel'])>=0 for r in y25)),
        check('2025_source_fk',all(r['source_id'] in sources for r in y25)),
        check('2025_annual_reconciliation',all(sum(r[k] for r in y25)==fy25[k] for k in ['total','bev','tesla','byd'])),
        check('2025_monthly_yoy_denominator',all(a['total']==b['prior_year_total'] for a,b in zip(y25,y26))),
        check('2025_december_provenance',y25[-1]['observation_type']=='derived_residual')]
    assert all(c['failures']==0 for c in checks)
    a,b=y25[:11],y26
    t0,t1=sum(r['total'] for r in a),sum(r['total'] for r in b)
    e0,e1=sum(r['bev'] for r in a),sum(r['bev'] for r in b)
    p0,p1=e0/t0,e1/t1
    bridge=dict(comparison='KAIDA Jan-Nov 2025 vs Jan-Nov 2026',base_bev=e0,new_bev=e1,delta=e1-e0,
            volume_effect=(t1-t0)*(p0+p1)/2,penetration_effect=(p1-p0)*(t0+t1)/2)
    assert abs(bridge['volume_effect']+bridge['penetration_effect']-bridge['delta'])<1e-8
    result['bridges'].append(bridge);save_csv('growth_bridge.csv',result['bridges'])
    ytd=dict(import_total_2025=t0,import_total_2026=t1,bev_2025=e0,bev_2026=e1,
        bev_yoy=e1/e0-1,bev_share_2025=p0,bev_share_2026=p1,bev_share_change_pp=(p1-p0)*100)
    brands=[]
    for name in ['tesla','byd']:
        prev=sum(r[name] for r in a);cur=sum(r[name] for r in b)
        brands.append(dict(brand=name,ytd2025=prev,ytd2026=cur,change=cur-prev,yoy=cur/prev-1,
            share2025_all_imports=prev/t0,share2026_all_imports=cur/t1))
    # Brand totals are all powertrains in the KAIDA member register, not an EV-only share.
    prev=t0-sum(r['ytd2025'] for r in brands);cur=t1-sum(r['ytd2026'] for r in brands)
    brands.append(dict(brand='other_member_brands',ytd2025=prev,ytd2026=cur,change=cur-prev,yoy=cur/prev-1,
        share2025_all_imports=prev/t0,share2026_all_imports=cur/t1))
    assert sum(r['change'] for r in brands)==t1-t0
    save_csv('ytd_brand_bridge.csv',brands);save_csv('ytd_comparison.csv',[ytd])
    compare=[]
    for old,new in zip(a,b):
        compare.append(dict(month=new['month'],bev_2025=old['bev'],bev_2026=new['bev'],bev_yoy=new['bev']/old['bev']-1,
          total_2025=old['total'],total_2026=new['total'],bev_share_2025=old['bev']/old['total'],bev_share_2026=new['bev']/new['total']))
    save_csv('monthly_yoy.csv',compare)
    # Common rolling evaluation for Apr-Nov 2026 (8 observations); no model is fit to future data.
    h25=[r['bev'] for r in y25];h26=[r['bev'] for r in y26]
    def preds(i):
        hist=h26[:i];full=h25+hist
        return {'last_month':hist[-1], 'trailing_3_mean':mean(hist[-3:]),
                'rolling_6_mean':mean(full[-6:]), 'seasonal_naive':h25[i],
                'seasonal_ytd_scaled':h25[i]*sum(hist)/sum(h25[:i])}
    f=[]
    for i in range(3,11):
        for model,forecast in preds(i).items():
            f.append(dict(month=y26[i]['month'],method=model,actual=h26[i],prediction=forecast,absolute_error=abs(h26[i]-forecast),error=forecast-h26[i]))
    scores=[]
    for model,fc in preds(11).items():
        subset=[r for r in f if r['method']==model]
        scores.append(dict(method=model,n=len(subset),mae=mean([r['absolute_error'] for r in subset]),
            wape=sum(r['absolute_error'] for r in subset)/sum(r['actual'] for r in subset),
            bias=sum(r['error'] for r in subset)/sum(r['actual'] for r in subset),
            december_forecast=fc,fy2026_estimate=sum(h26)+fc))
    scores.sort(key=lambda r:r['wape']);save_csv('rolling_forecast_backtest.csv',f);save_csv('rolling_forecast_scores.csv',scores)
    # Policy assumptions, explicitly not actual subsidy entitlement. Consumer subsidy never enters revenue.
    base=next(p for p in result['raw_scenarios'] if p['scenario']=='Base')
    base_out=next(p for p in result['scenarios'] if p['scenario']=='Base')
    arows=convert(read('operating_case_assumptions.csv'))
    assert sum(r['planned_deliveries'] for r in arows)==base_out['som_units']
    assert sum(r['planned_fixed_mkrw'] for r in arows)==base['fixed_launch_mkrw']
    assert all(r['planned_deliveries']<=base['outlets']*base['units_per_outlet_month'] for r in arows)
    planned_contrib=base_out['unit_contribution_mkrw']
    records=[]; stock=0;cum=0;cumplan=0
    for r in arows:
        qplan=r['planned_deliveries'];fixed_plan=r['planned_fixed_mkrw']
        order_plan=math.ceil(qplan/.85);td_plan=math.ceil(order_plan/.35);lead_plan=math.ceil(td_plan/.25)
        lead=round(lead_plan*r['lead_multiplier']);testdrive=math.floor(lead*r['testdrive_rate']);order=math.floor(testdrive*r['order_rate'])
        expected_delivery=math.floor(order*r['delivery_rate']);avail=stock+r['receipts']
        capacity=base['outlets']*base['units_per_outlet_month'] if qplan else 0
        delivered=min(expected_delivery,capacity,avail)
        end=avail-delivered
        p={**base,'discount_mkrw':r['actual_discount_mkrw'],'landed_cost_mkrw':r['actual_landed_cost_mkrw'],'fixed_launch_mkrw':r['actual_fixed_mkrw']}
        econ=economics(p,delivered)
        plan_oper=qplan*planned_contrib-fixed_plan; actual_oper=econ['operating_contribution_mkrw']
        cum+=actual_oper;cumplan+=plan_oper
        # diagnostic flags are descriptive, not causal.
        flags=[]
        if qplan:
            if lead<lead_plan*.95: flags.append('lead_shortfall')
            if r['testdrive_rate']<.25: flags.append('testdrive_conversion')
            if r['order_rate']<.35: flags.append('order_conversion')
            if r['delivery_rate']<.85: flags.append('delivery_conversion')
            if delivered<min(expected_delivery,capacity): flags.append('stock_constraint')
            if delivered<expected_delivery and delivered==capacity: flags.append('capacity_constraint')
            if econ['unit_contribution_mkrw']<planned_contrib-.25: flags.append('unit_margin')
        trailing=[x['actual_deliveries'] for x in records[-2:]]+[delivered]
        velocity=mean(trailing)
        days=end/velocity*30 if velocity>0 else None
        if days is not None and days>60: flags.append('stock_days_gt_60')
        records.append(dict(month=r['month'],data_status='SIMULATED',planned_leads=lead_plan,planned_testdrives=td_plan,
            planned_orders=order_plan,planned_deliveries=qplan,actual_leads=lead,actual_testdrives=testdrive,actual_orders=order,
            delivery_candidates=expected_delivery,actual_deliveries=delivered,delivery_variance=delivered-qplan,
            planned_operating_mkrw=plan_oper,actual_operating_mkrw=actual_oper,operating_variance_mkrw=actual_oper-plan_oper,
            planned_fixed_mkrw=fixed_plan,actual_fixed_mkrw=r['actual_fixed_mkrw'],net_price_mkrw=econ['net_revenue_per_unit_mkrw'],
            variable_cost_mkrw=econ['variable_cost_mkrw'],unit_contribution_mkrw=econ['unit_contribution_mkrw'],
            net_revenue_mkrw=econ['net_revenue_mkrw'],begin_stock=stock,receipts=r['receipts'],end_stock=end,inventory_days_proxy=days,
            cumulative_planned_mkrw=cumplan,cumulative_actual_mkrw=cum,flags=';'.join(flags) or 'none'))
        stock=end
    q0=base_out['som_units'];q1=sum(r['actual_deliveries'] for r in records)
    revenue1=sum(r['net_revenue_mkrw'] for r in records);price1=revenue1/q1
    var1=sum(r['variable_cost_mkrw']*r['actual_deliveries'] for r in records)/q1
    fixed1=sum(r['actual_fixed_mkrw'] for r in records)
    actual1=sum(r['actual_operating_mkrw'] for r in records)
    effects=[
        dict(driver='volume',effect_mkrw=(q1-q0)*planned_contrib),
        dict(driver='net_price',effect_mkrw=q1*(price1-base_out['net_revenue_per_unit_mkrw'])),
        dict(driver='variable_cost',effect_mkrw=q1*(base_out['variable_cost_mkrw']-var1)),
        dict(driver='fixed_spend',effect_mkrw=base['fixed_launch_mkrw']-fixed1)]
    assert abs(sum(r['effect_mkrw'] for r in effects)-(actual1-base_out['operating_contribution_mkrw']))<1e-7
    ops_summary=dict(data_status='SIMULATED',planned_deliveries=q0,actual_deliveries=q1,attainment=q1/q0,
        planned_net_revenue_mkrw=base_out['net_revenue_mkrw'],actual_net_revenue_mkrw=revenue1,
        planned_operating_mkrw=base_out['operating_contribution_mkrw'],actual_operating_mkrw=actual1,
        planned_unit_contribution_mkrw=planned_contrib,actual_unit_contribution_mkrw=price1-var1,
        planned_leads=sum(r['planned_leads'] for r in records),actual_leads=sum(r['actual_leads'] for r in records),
        actual_testdrives=sum(r['actual_testdrives'] for r in records),actual_orders=sum(r['actual_orders'] for r in records),
        end_stock=stock,yearend_inventory_days_proxy=records[-1]['inventory_days_proxy'],
        cumulative_breakeven_month=next((r['month'] for r in records if r['cumulative_actual_mkrw']>=0),None))
    checks.extend([
        check('ops_budget_matches_base',abs(sum(r['planned_operating_mkrw'] for r in records)-base_out['operating_contribution_mkrw'])<1e-7),
        check('ops_funnel_nonincreasing',all(r['actual_leads']>=r['actual_testdrives']>=r['actual_orders']>=r['actual_deliveries']>=0 for r in records)),
        check('ops_inventory_reconciliation',all(r['begin_stock']+r['receipts']-r['actual_deliveries']==r['end_stock']>=0 for r in records)),
        check('ops_profit_bridge',abs(sum(r['effect_mkrw'] for r in effects)-(actual1-base_out['operating_contribution_mkrw']))<1e-7),
        check('ops_all_records_labeled_simulated',all(r['data_status']=='SIMULATED' for r in records)),
        check('channel_evidence_source_fk',all(r['source_id'] in sources for r in read('channel_evidence.csv')))])
    save_csv('operating_monthly_simulated.csv',records);save_csv('operating_variance_bridge_simulated.csv',effects);save_csv('operating_summary_simulated.csv',[ops_summary])
    result.update(extended_checks=checks,monthly_2025=y25,ytd=ytd,ytd_brands=brands,monthly_yoy=compare,
        rolling_scores=scores,rolling_predictions=f,operating_records=records,operating_summary=ops_summary,
        operating_bridge=effects,channel_evidence=convert(read('channel_evidence.csv')))
    result['checks']+=checks
    save_csv('data_quality_checks.csv',result['checks'])
    assert not any(c['failures'] for c in result['checks'])
    (OUT/'analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result
