"""Regression and invariants from raw input through final report."""
import unittest, sys, math, json
from pathlib import Path
from html.parser import HTMLParser
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from analyze import main, economics, price_factor, ROOT
from extended import extend
from render_report import render

class ReportParser(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.anchors=[];self.sections=[];self.svg=0
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.append(d['id'])
        if tag=='a' and d.get('href','').startswith('#'):self.anchors.append(d['href'][1:])
        if tag=='section':self.sections.append(d.get('id'))
        if tag=='svg':self.svg+=1

class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=extend(main());cls.path=render(cls.r)
    def test_reconciliation(self):
        self.assertEqual(len(self.r['checks']),31)
        self.assertTrue(all(c['failures']==0 for c in self.r['checks']))
        self.assertEqual(self.r['ytd']['bev_2025'],84045)
        self.assertEqual(self.r['ytd']['bev_2026'],165868)
        self.assertEqual(self.r['monthly_2025'][-1]['observation_type'],'derived_residual')
    def test_exact_bridges(self):
        for b in self.r['bridges']:
            self.assertAlmostEqual(b['volume_effect']+b['penetration_effect'],b['delta'],places=7)
        self.assertEqual(sum(b['change'] for b in self.r['ytd_brands']),65102)
    def test_rolling_holdout(self):
        self.assertEqual(len(self.r['rolling_predictions']),40)
        self.assertEqual({x['n'] for x in self.r['rolling_scores']},{8})
        preds=self.r['rolling_predictions']
        jan_mar=[x['bev'] for x in self.r['monthly'][:3]]
        april=next(x for x in preds if x['month']=='2026-04' and x['method']=='trailing_3_mean')
        self.assertAlmostEqual(april['prediction'],sum(jan_mar)/3)
    def test_economics(self):
        b=self.r['scenarios'][1]
        self.assertEqual(b['som_units'],1313);self.assertEqual(b['break_even_units'],708)
        self.assertAlmostEqual(b['operating_contribution_mkrw'],2993.3818181818224)
        p=self.r['raw_scenarios'][1]
        self.assertAlmostEqual(economics({**p,'consumer_subsidy_mkrw':0},1313)['operating_contribution_mkrw'],b['operating_contribution_mkrw'])
        self.assertIsNone(economics({**p,'landed_cost_mkrw':100},1313)['break_even_units'])
        self.assertIsNone(economics(p,0)['break_even_msrp_mkrw'])
        self.assertEqual(price_factor(53),.5);self.assertEqual(price_factor(85),0)
        self.assertEqual(price_factor(50,2027),.5);self.assertEqual(price_factor(80,2027),0)
        for b in self.r['scenarios']:
            self.assertEqual(b['som_units'],min(b['demand_units'],b['channel_capacity_units']))
    def test_operating_case(self):
        o=self.r['operating_summary'];self.assertEqual(o['data_status'],'SIMULATED')
        self.assertEqual(o['actual_deliveries'],1257)
        self.assertAlmostEqual(sum(x['effect_mkrw'] for x in self.r['operating_bridge']),o['actual_operating_mkrw']-o['planned_operating_mkrw'])
        records=self.r['operating_records']
        for i,r in enumerate(records):
            self.assertGreaterEqual(r['end_stock'],0)
            if i:self.assertEqual(r['begin_stock'],records[i-1]['end_stock'])
            self.assertGreaterEqual(r['actual_orders'],r['actual_deliveries'])
    def test_html_structure(self):
        parser=ReportParser();parser.feed(self.path.read_text(encoding='utf-8'))
        self.assertEqual(len(set(parser.ids)),len(parser.ids))
        self.assertTrue(set(parser.anchors)<=set(parser.ids))
        self.assertEqual(parser.sections,['overview','market','position','gtm','economics','operations','evidence'])
        self.assertGreaterEqual(parser.svg,10)
        self.assertIn('calc-data',parser.ids)

if __name__=='__main__':unittest.main()
