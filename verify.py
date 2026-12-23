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
        self.assertEqual(sum('split'in r for r in rows),18)
        self.assertEqual(sum('release'in r for r in rows),72)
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
    def test_outputs(self):
        if not Path('public/data.json').exists():return
        payload=Path('public/data.json').read_text(encoding='utf8')
        self.assertIn(payload,Path('public/index.html').read_text(encoding='utf8'))
        result=json.loads(payload)
        self.assertEqual(validate(result['stocks']),result['covered'])
        self.assertEqual(len(result['stocks']),25)
if __name__=='__main__':unittest.main()
