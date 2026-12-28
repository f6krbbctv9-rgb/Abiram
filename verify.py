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
        self.assertEqual(self.snapshot['covered'],311)
        for t,v in dict(AMZN=-33456000000,NVDA=43777000000,QCOM=1824000000,LRCX=3239955000,PANW=1842000000,FTNT=864800000).items():
            self.assertEqual(self.snapshot['stocks'][t]['Q'][0]['values']['Free cash flow'][0],v)
        rows=[r for c in self.snapshot['stocks'].values() for f in ('FY','Q') for r in c[f]]
        self.assertEqual(sum(r['status']=='Review' for r in rows),6)
        self.assertEqual(sum('split'in r for r in rows),22)
        self.assertEqual(sum('release'in r for r in rows),89)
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
        self.assertEqual(len(metrics),21)
        self.assertEqual(s['counts'],{'Verified':3481,'Calculated':2992,'Calculated & Reconciled':60,'Review':18,'Unavailable':1})
        compare(s,*previous(False))
        changes=s['comparison']['changes']
        self.assertEqual(sum(z[6]=='Recovered' for z in changes),305)
        self.assertTrue(all(z[0]=='META' and z[3] in ('Free cash flow','FCF margin %') for z in changes if z[6] in ('Revised','Removed')))
        for t,c in s['stocks'].items():
            for r in c['Q']+c['FY']:
                self.assertEqual(set(r['eligible']),{k for k in metrics if r['checks'][k]['state'] in ('Verified','Calculated','Calculated & Reconciled')})
                for k in metrics[:19]:
                    if k not in r['eligible']:self.assertIn(t,('NVDA','ORCL','META'))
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
        self.assertEqual(sum(result['counts'].values()),6552)
        for r in rows:
            for k in metrics:
                test=r['checks'][k]
                self.assertEqual(k in r['eligible'],test['state'] in allowed)
                if k in r['eligible']:
                    self.assertEqual(r['eligible'][k],r['values'][k][0])
                    for j in test['inputs']:self.assertIn(r['checks'][j]['state'],allowed)
    def test_disjoint_debt(self):
        for t,expected in dict(MSFT=35481,GOOGL=126118,AMZN=180332,META=83669,
                               ORCL=134851,NVDA=32371,AAPL=80111,QCOM=15112).items():
            r=self.snapshot['stocks'][t]['Q'][0]
            self.assertEqual(r['eligible']['Total debt'],expected*1e6)
            self.assertEqual(r['eligible']['Net debt'],expected*1e6-r['eligible']['Cash'])
        for t,expected in dict(KLAC=5723289000,CRWD=746588000,ZS=1696705000).items():
            r=self.snapshot['stocks'][t]['Q'][0]
            self.assertEqual(r['eligible']['Total debt'],expected)
            self.assertEqual(r['eligible']['Net debt'],expected-r['eligible']['Cash'])
    def test_statement_recoveries(self):
        # Independent expected numbers in USD millions. Inputs remain in sources162.json.
        from extension import extend
        data=copy.deepcopy(self.snapshot['stocks'])
        extend(data,json.load(gzip.open('extra.json.gz')))
        self.assertEqual(len(data),24)
        self.assertEqual(set(data),{row[0] for row in csv.reader(Path('companies.csv').read_text().splitlines())})
        expected={
           'GOOGL':[79499,14999,14930],'AMD':[3218],'QCOM':[14817],
           'AMZN':[66808,76949,50960],'META':[58748,28834,28832,28829,0],
           'FTNT':[992.3,990.4,988.4],'PANW':[0,0,0,383.2,533.8,963.9,1991.5,3676.8],
           'NOW':[1491,1491,1490,1490,1489,1488,1486],
           'KLAC':[5723.289,5887.415,5887.063,5886.128,5885.193],
           'CRWD':[746.588,746.216,745.843,745.471,745.099,744.727,744.355,743.983,742.494,741.005,739.517],
           'ZS':[1696.705,1696.355,1699.636,1702.718,1699.871,1700.727,1148.881,1147.513,968.674]}
        for t,values in expected.items():
            rows=data[t]['Q']+data[t]['FY']
            series={r['end']:r['eligible']['Total debt']/1e6 for r in rows if 'statementProof' in r}
            self.assertEqual([series[k] for k in sorted(series,reverse=True)],values,t)
        # Gross profit cross-check from operating income plus the other expense categories.
        for r in data['ORCL']['Q']+data['ORCL']['FY']:
            from recovery import sources
            v=r['eligible']['Operating income']
            for i,(_,_,start,end,_) in enumerate(r['values']['_op'][2]):
                v+=(-1 if i else 1)*sum(sources['expenses'][start+'/'+end]['lines_m'][3:])*10**6
            self.assertEqual(v,r['eligible']['Gross profit'])
            self.assertAlmostEqual(r['eligible']['Gross margin %'],v*100/r['eligible']['Revenue'])
        self.assertEqual([r['eligible']['Gross profit']/1e6 for r in data['ORCL']['Q']],
                         [12969,11612,12513,11098,10684,10042,11162,9935])
        for k,vals in [('D&A',dict(AMD=3046,MSFT=42500,ORCL=13119,CRWD=363.137,INTC=12619,TXN=2263,MRVL=1258.6)),
                       ('Current securities',dict(NVDA=68642,MU=8911,INTC=32159,KLAC=3209.241,ORCL=854,CRM=702,NOW=2214,FTNT=1048.4,ZS=2695.915))]:
            for t,v in vals.items():self.assertEqual(data[t]['extra'][k][0]/1e6,v,t)
        self.assertNotIn('D&A',data['GOOGL']['extra'])
        self.assertEqual(data['GOOGL']['secondary']['end'],data['GOOGL']['Q'][0]['end'])
        for t in ['AVGO','MRVL','LRCX','CRWD']:self.assertNotIn('Current securities',data[t]['extra'])

    def test_recovery_guards(self):
        import recovery
        for t,k in [('CRWD','_liab'),('AMZN','Current liabilities'),('ORCL','_op')]:
            c=copy.deepcopy(self.data[t])
            for r in c['Q']+c['FY']:r['links'][k]=[]
            rows=render({t:c},'2026-12-23')['stocks'][t]
            for r in rows['Q']+rows['FY']:
                old=next(x for x in self.snapshot['stocks'][t]['FY']+self.snapshot['stocks'][t]['Q'] if x['start']==r['start'] and x['end']==r['end'])
                if not old.get('statementProof'):continue
                for field in (['Gross profit','Gross margin %'] if t=='ORCL' else ['Total debt','Net debt']):
                    self.assertNotIn(field,r['eligible'])
        d=copy.deepcopy(recovery.sources)
        d['face']['CRWD']['2026-10-31']['current'][0][1]+=1
        d['expenses']['2026-09-01/2026-11-30']['lines_m'][0]+=1
        with patch.object(recovery,'sources',d):
            bad=render(self.data,'2026-12-23')['stocks']
            self.assertNotIn('Gross profit',bad['ORCL']['Q'][0]['eligible'])
            self.assertNotIn('Total debt',bad['CRWD']['Q'][0]['eligible'])
        from extension import extend
        data=copy.deepcopy(self.snapshot['stocks'])
        extras=json.load(gzip.open('extra.json.gz'))
        for t in ['MSFT','NVDA','GOOGL']:extras[t]['docs']['10-Q']['url']+='?changed'
        extend(data,extras)
        self.assertNotIn('D&A',data['MSFT']['extra'])
        self.assertNotIn('Current securities',data['NVDA']['extra'])
        self.assertNotIn('secondary',data['GOOGL'])

    def test_live_recovery(self):
        data=json.loads(Path('public/data.json').read_text())
        self.assertEqual(set(data['stocks']),set(self.snapshot['stocks']))
        self.assertNotIn('Analog Devices',str(data))
        count=0
        for t,c in data['stocks'].items():
            for freq in ('FY','Q'):
                for r in c[freq]:
                    old=next((x for x in self.snapshot['stocks'][t][freq] if x['end']==r['end']),None)
                    if (old and old.get('statementProof') and all(old['values'].get(k)==r['values'].get(k) and old['links'].get(k)==r['links'].get(k) for k in old['checks'][old['statementProof']['key']]['inputs'])):
                        for k in [old['statementProof']['key']]:
                            self.assertEqual(old['eligible'][k],r['eligible'].get(k),(t,r['end'],k))
                    if 'statementProof' in r:
                        count+=1
                        for doc in r['statementProof']['docs']:
                            self.assertTrue(doc['url'].startswith('https://www.sec.gov/Archives/edgar/data/'+str(c['cik'])+'/'))
            self.assertFalse('secondary' in c and 'D&A' in c['extra'])
        print('Published checks',data['counts'],'statement recoveries',count)
        for key in ['D&A','Current securities']:
            print('Excluded',key,[t for t,c in data['stocks'].items() if key not in c['extra']])

    def test_quarantine(self):
        for kind in ('conflict','unmapped','absent','broken','mixed'):
            x=copy.deepcopy(self.data['AAPL'])
            r=x['FY'][0]
            k='_debtLongTermDebtCurrent'
            if kind=='absent':del r['values'][k]
            if kind=='conflict':
                r['values'][k][0]+=5000000000
                r['values'][k][2][0][-1]+=5000000000
            if kind=='unmapped':r['unmappedDebt']=['New notes']
            if kind=='broken':r['links'][k]=[]
            if kind=='mixed':
                r['values'][k]=x['FY'][1]['values'][k]
                r['links'][k]=x['FY'][1]['links'][k]
            y=render({'AAPL':x},'2026-12-23')['stocks']['AAPL']['FY'][0]
            self.assertNotIn('Total debt',y['eligible'])
            self.assertNotIn('Net debt',y['eligible'])
            self.assertIn('Cash',y['eligible'])
    def test_reconciled(self):
        c=self.snapshot['stocks']['META']
        a=c['FY'][0]
        self.assertEqual(a['base'],46109000000)
        self.assertEqual(a['eligible']['Free cash flow'],43585000000)
        self.assertEqual(a['checks']['Free cash flow']['state'],'Calculated & Reconciled')
        self.assertEqual(a['release']['reported'],a['eligible']['Free cash flow'])
        z=c['Q'][0]
        self.assertEqual(z['filingBridge']['ocf']-z['release']['ocf'],-1000000)
        self.assertNotIn('Free cash flow',z['eligible'])
        self.assertIsNone(z['analysis']['FCF per share']['value'])
        self.assertIsNone(z['analysis']['OCF / CapEx']['value'])
        self.assertIsNotNone(z['analysis']['Revenue per share']['value'])
        x=copy.deepcopy(self.data['META'])
        x['FY'][0]['sample']['checks']['Operating margin %'][0]+=10
        x['FY'][0]['links']['_leasePrincipal']=[]
        r=render({'META':x},'2026-12-23')['stocks']['META']['FY'][0]
        for k in ('Operating margin %','Free cash flow','FCF margin %'):self.assertNotIn(k,r['eligible'])
    def test_analysis(self):
        from analysis import enrich
        a=self.snapshot['stocks']['META']['FY']
        v=a[0]['analysis']
        self.assertAlmostEqual(v['ROE %']['value'],30.23807142142643)
        self.assertAlmostEqual(v['Revenue CAGR %']['value'],19.89383144293926)
        self.assertAlmostEqual(v['Diluted shares YoY %']['value'],(2574/2614-1)*100)
        self.assertIsNone(a[-1]['analysis']['ROA %']['value'])
        x=copy.deepcopy(self.snapshot['stocks']['MSFT'])
        x['FY'][1]['eligible'].update({'Equity':-1,'Net income':-1})
        x['FY'][0]['eligible']['CapEx']=0
        enrich({'MSFT':x})
        w=x['FY'][0]['analysis']
        for k in ('ROE %','Net income YoY %','OCF / CapEx'):self.assertIsNone(w[k]['value'])
        self.assertEqual(w['Net income YoY %']['why'],'Turned positive')
    def test_analytics_dependencies(self):
        obj=json.loads(Path('public/data.json').read_text(encoding='utf8')) if Path('public/data.json').exists() else self.snapshot
        for c in obj['stocks'].values():
            for f in ('Q','FY'):
                for i,r in enumerate(c[f]):
                    for k,a in r['analysis'].items():
                        if a['value'] is None:
                            self.assertTrue(a.get('why'))
                            continue
                        for offset,name in a['refs']:self.assertIn(name,c[f][i+offset]['eligible'])
                    if 'Total debt' in r['eligible']:
                        self.assertGreaterEqual(r['eligible']['Total debt'],0)
                    if 'Net debt' in r['eligible']:
                        self.assertEqual(r['eligible']['Net debt'],r['eligible']['Total debt']-r['eligible']['Cash'])
    def test_outputs(self):
        if not Path('public/data.json').exists():return
        payload=Path('public/data.json').read_text(encoding='utf8')
        self.assertIn(payload,Path('public/index.html').read_text(encoding='utf8'))
        result=json.loads(payload)
        self.assertEqual(validate(result['stocks']),result['covered'])
        self.assertEqual(len(result['stocks']),24)
from test16 import Valuation
from test17 import Release17
if __name__=='__main__':unittest.main()
