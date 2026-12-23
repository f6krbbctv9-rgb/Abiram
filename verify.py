"""Offline regression and release-gate checks."""
from build import *
import tempfile,unittest
from unittest.mock import patch
import releases
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.load(gzip.open('inputs.json.gz'))
        cls.snapshot=render(cls.data,'2026-12-23')
    def test_snapshot(self):
        self.assertEqual(self.snapshot['covered'],325)
        for t,v in dict(AMZN=-33456000000,NVDA=43777000000,QCOM=1824000000,LRCX=3239955000,PANW=1842000000,FTNT=864800000).items():
            self.assertEqual(self.snapshot['stocks'][t]['Q'][0]['values']['Free cash flow'][0],v)
        rows=[r for c in self.snapshot['stocks'].values() for f in ('FY','Q') for r in c[f]]
        self.assertEqual(sum(r['status']=='Review' for r in rows),5)
        self.assertEqual(sum('split'in r for r in rows),22)
        self.assertEqual(sum('release'in r for r in rows),82)
        self.assertEqual(self.snapshot['stocks']['NVDA']['Q'][3]['values']['Diluted EPS'][0],1.76)
    def test_splits(self):
        for t,k,f,expected in [('NVDA',4,'FY',.385),('NVDA',3,'FY',.17),('KLAC',2,'Q',.912),('CRWD',2,'Q',.0275),('LRCX',4,'FY',3.275),('PANW',4,'FY',-.45),('NOW',4,'FY',.226)]:
            self.assertEqual(self.snapshot['stocks'][t][f][k]['values']['Diluted EPS'][0],expected)
    def test_conflict(self):
        x=copy.deepcopy(self.data['PANW'])
        x['Q'][0]['release']['reported']+=1000000
        r=quality('PANW',x)['Q'][0]
        self.assertNotIn('Free cash flow',r['values'])
        self.assertEqual(r['status'],'Review')
    def test_failed_build_preserves_output(self):
        x=copy.deepcopy(self.data)
        x['MSFT']['Q'][0]['values']['CapEx'][0]*=-1
        path=Path('public/index.html')
        before=path.read_bytes() if path.exists() else None
        with self.assertRaises(ValueError):publish(x,'2026-12-23')
        self.assertEqual(before,path.read_bytes() if path.exists() else None)
    def test_fallback(self):
        # Simulate unavailable EDGAR release and a saved investor HTML table.
        row=copy.deepcopy(self.data['PANW']['Q'][0])
        del row['values']['CapEx'],row['release']
        table=b'<table><tr><td>Net cash provided by operating activities</td><td>1,929</td></tr><tr><td>Less: purchases of property</td><td>87</td></tr><tr><td>Free cash flow</td><td>1,842</td></tr></table>'
        with patch.object(releases,'sec_release',return_value=[]),patch.object(releases,'ir_release',return_value=[('https://investors.paloaltonetworks.com/',table)]):
            releases.recover_spending('PANW','1327567',{},dict(Q=[row],FY=[]))
        self.assertEqual(row['values']['CapEx'][0],87000000)
        self.assertEqual(quality('PANW',dict(Q=[row],FY=[]))['Q'][0]['status'],'Review')
    def test_quality_coverage(self):
        from checks import metrics
        from history import compare,previous
        s=copy.deepcopy(self.snapshot)
        self.assertEqual(len(metrics),19)
        self.assertEqual(s['counts'],dict(Verified=3630,Calculated=2503,Review=16,Unavailable=26))
        compare(s,*previous(False))
        changes=s['comparison']['changes']
        self.assertEqual(len(changes),283)
        self.assertTrue(all(z[6]=='Recovered' for z in changes))
        for t,c in s['stocks'].items():
            for r in c['Q']+c['FY']:
                self.assertEqual(set(r['eligible']),{k for k in metrics if r['checks'][k]['state'] in ('Verified','Calculated')})
                for k in metrics:
                    if k not in r['eligible']:self.assertIn(t,('NVDA','ORCL'))
        newer=copy.deepcopy(s)
        newer['stocks']['AAPL']['FY'][0]['values']['Revenue'][0]+=10
        compare(newer,s,'test')
        self.assertEqual([z[6] for z in newer['comparison']['changes']],['Revised'])
    def test_source_and_dependency_gates(self):
        x=copy.deepcopy(self.data)
        r=x['MSFT']['Q'][0]
        r['links']['Current assets']=[]
        r['values']['Gross margin %'][0]+=0.1
        r['links']['Cash'][0][1]='https://www.sec.gov/Archives/edgar/data/1/wrong'
        r['values']['Operating income'][2][0][3]='2020-03-31'
        r['values']['Net income'][0]+=1
        y=render({'MSFT':x['MSFT']},'2026-12-23')['stocks']['MSFT']['Q'][0]
        self.assertEqual(y['checks']['Current assets']['state'],'Unverified')
        for k in ['Current assets','Current ratio','Gross margin %','Cash','Operating income','Operating margin %','Net income','Net margin %']:
            self.assertNotIn(k,y['eligible'])
        self.assertIn('Free cash flow',y['eligible'])
        self.assertEqual(y['checks']['Gross margin %']['state'],'Failed')
    def test_derived_gross_profit_gate(self):
        x=copy.deepcopy(self.data['GOOGL'])
        x['Q'][0]['links']['_cost']=[]
        r=render({'GOOGL':x},'2026-12-23')['stocks']['GOOGL']['Q'][0]
        self.assertNotIn('Gross profit',r['eligible'])
        self.assertNotIn('Gross margin %',r['eligible'])
        self.assertIn('Operating income',r['eligible'])
    def test_klac_and_cash(self):
        from checks import metrics
        for r in self.snapshot['stocks']['KLAC']['FY']:
            a=r['values']
            v=lambda k:a.get(k,[0])[0]
            self.assertEqual(r['eligible']['Operating income'],v('_pretax')+v('_interest')-v('_other')-v('_debtGain'))
        for r in self.snapshot['stocks']['NVDA']['Q']:
            if r['issues']:
                for k in ['Free cash flow','FCF margin %']:self.assertNotIn(k,r['eligible'])
                self.assertIn('Revenue',r['eligible'])
    def test_live_output_contract(self):
        if not Path('public/data.json').exists():return
        from checks import metrics,allowed
        result=json.loads(Path('public/data.json').read_text(encoding='utf8'))
        rows=[r for c in result['stocks'].values() for f in ('Q','FY') for r in c[f]]
        self.assertEqual(sum(result['counts'].values()),6175)
        for r in rows:
            for k in metrics:
                test=r['checks'][k]
                self.assertEqual(k in r['eligible'],test['state'] in allowed)
                if k in r['eligible']:
                    self.assertEqual(r['eligible'][k],r['values'][k][0])
                    for j in test['inputs']:self.assertIn(r['checks'][j]['state'],allowed)
    def test_outputs(self):
        if not Path('public/data.json').exists():return
        payload=Path('public/data.json').read_text(encoding='utf8')
        self.assertIn(payload,Path('public/index.html').read_text(encoding='utf8'))
        result=json.loads(payload)
        self.assertEqual(validate(result['stocks']),result['covered'])
        self.assertEqual(len(result['stocks']),25)
if __name__=='__main__':unittest.main()
