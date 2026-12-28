"""Independent, fixed filing controls and rollover / outage / external-input tests."""
import copy, gzip, json, subprocess, unittest
from unittest.mock import patch
from pathlib import Path
from datetime import datetime, timezone
from build import engine16, render
from extension import extend
from reconciliation import validate17, rollover, events, RULES, standalone
from quotes import market

class Release17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with gzip.open('inputs.json.gz') as f:cls.db=render(json.load(f),'2026-12-23')['stocks']
        with gzip.open('extra.json.gz') as f:cls.anchors=json.load(f)
        extend(cls.db,cls.anchors)

    def test_sec_controls(self):
        # Independent controls read from the specific SEC statements linked in METHOD.md.
        # They test the archived specimen only. New-period amounts never inherit these numbers.
        db=self.db
        validate17(db)
        def quarter(t):
            c=db[t]
            self.assertEqual(c['reports']['10-Q']['acc'],RULES[t][4])
            return c['Q'][0]
        m=10**6
        ms=quarter('MSFT')['eligible']
        self.assertEqual((ms['Operating cash flow'],ms['CapEx'],ms['Free cash flow']),(58000*m,39367*m,18633*m))
        self.assertEqual(db['MSFT']['extra']['Shares outstanding'][0],7426194552)
        meta=quarter('META')
        self.assertEqual(meta['principal'],(2769-1805)*m)
        self.assertEqual(meta['filingBridge']['ocf'],(96873-64088)*m)
        self.assertEqual(meta['release']['reported'],(32786-33942-964)*m)
        self.assertEqual(meta['checks']['Free cash flow']['state'],'Review')
        self.assertNotIn('Free cash flow',db['META']['ttm'])
        self.assertEqual(db['META']['extra']['Shares outstanding'][0],2214472367+341768886)
        self.assertEqual(quarter('ORCL')['eligible']['Total debt'],(9924+124927)*m)
        mu=quarter('MU')['eligible']
        self.assertEqual((mu['Free cash flow'],mu['Diluted EPS']),((48248-13210)*m,41.19))
        quarter('CRM')
        self.assertEqual(db['CRM']['extra']['Stock compensation'][0],(3509+2753-2426)*m)
        mrv=quarter('MRVL')['eligible']
        self.assertEqual(mrv['Diluted shares'],922300000)
        self.assertEqual(db['MRVL']['extra']['Shares outstanding'][0],878200000)
        self.assertEqual(mrv['Free cash flow'],594000000)

    def test_mutations(self):
        for fn in (lambda c:c['ttm'].update({'Free cash flow':1}),
                   lambda c:c['extra']['Stock compensation'][1][0].__setitem__(1,'2000-01-01'),
                   lambda c:c['extra']['Shares outstanding'].__setitem__(0,42),
                   lambda c:c['Q'][0]['eligible'].update({'Total debt':1})):
            db={**self.db,'MSFT':copy.deepcopy(self.db['MSFT'])}
            fn(db['MSFT'])
            with self.assertRaises(ValueError):validate17(db)

    def test_quarter_gate(self):
        t='MSFT'
        c=copy.deepcopy(self.db[t])
        def result():return rollover(t,c,self.anchors[t],self.db[t])
        self.assertEqual(result(),'Reviewed filing')
        doc=c['reports']['10-Q']
        doc.update(acc='synthetic',day='2027-01-28',end='2026-12-31')
        row=copy.deepcopy(c['Q'][0])
        row.update(start='2026-10-01',end=doc['end'])
        for key in ('Revenue','Diluted shares','Diluted EPS'):row['values'][key][2][0][0]=doc['acc']
        c['Q']=[row]+c['Q'][:-1]
        c['events17']=[]
        self.assertEqual(result(),'Routine quarter')
        c['events17'],links=events(dict(form=['8-K'],filingDate=['2027-01-01'],items=['2.01,9.01'],accessionNumber=['synthetic']),'2026-10-28',789019)
        self.assertNotEqual(result(),'Routine quarter')
        c['events17']=[]
        c['Q'][1]['eligible']['Net income']+=1
        self.assertNotEqual(result(),'Routine quarter')
        c['Q'][1]['eligible']['Net income']-=1
        row['eligible']['Diluted shares']*=1.2
        self.assertNotEqual(result(),'Routine quarter')

    def test_accession_specific_decision(self):
        rr=dict(form=['8-K/A'],filingDate=['2026-12-01'],items=['5.02'],accessionNumber=['0000796343-26-000175'])
        self.assertEqual(events(rr,'2026-09-01',796343),([],[]))
        rr['accessionNumber'][0]='new-filing'
        self.assertEqual(events(rr,'2026-09-01',796343)[0],['8-K/A'])

    def test_standalone_communications(self):
        rr=dict(form=['425'],filingDate=['2026-12-02'],items=[''],accessionNumber=['0001104659-26-133756'])
        flags,links=events(rr,'2026-12-01',1535527)
        c=dict(events17=flags,eventLinks17=links,cik='1535527')
        self.assertTrue(standalone('CRWD',c))
        self.assertFalse(standalone('CRWD',{**c,'events17':['425','10-Q/A']}))
        self.assertFalse(standalone('CRWD',{**c,'cik':'789019'}))
        self.assertFalse(standalone('CRWD',{**c,'eventLinks17':[]}))
        self.assertFalse(standalone('MSFT',c))

    def test_closed_market(self):
        quote=dict(isin=market.listing['MSFT'][1],time='2020-01-01T10:00:00Z',eur=75,venue='XETA')
        prior={'prices':{'MSFT':quote},'fx':{'day':'2020-01-01','usd':1.2}}
        with patch.object(market,'minute_files',return_value=['DETR-posttrade-2020-01-01T01_00.json.gz']),patch.object(market,'rate',side_effect=OSError):
            updated=market.update(prior)
            self.assertEqual(updated['prices'],prior['prices'])
            self.assertEqual(updated['fx'],prior['fx'])
            self.assertTrue(updated['fxFallback'])

    def test_market_outages(self):
        prior={'fx':{'day':datetime.now(timezone.utc).date().isoformat(),'usd':1.1}}
        with patch.object(market,'rate',side_effect=OSError),patch.object(market,'minute_files',side_effect=OSError):
            with self.assertRaises(RuntimeError):market.update(prior)
        with patch('builtins.print'),patch.object(market,'rate',side_effect=OSError),patch.object(market,'minute_files',return_value=['DETR-posttrade-2026-01-20T01_00.json.gz']):
            self.assertTrue(market.update(prior)['fxFallback'])
            with self.assertRaises(RuntimeError):market.update()

    def test_forward_and_scenario_controls(self):
        script=r"""
        const assert=require('node:assert/strict');
        assert.equal(Object.keys(V16.consensus.rows).length,24);
        for(const t of Object.keys(V16.policy)){
          const f=V16.forward(t,1.2,75);
          assert(f.pe>0&&f.peg>0);
          assert.equal(f.pe,90/f.eps);
          assert.equal(f.peg,f.pe/f.growth);
          assert.equal(V16.forward(t,1,null).peg,null);
        }
        const v=V16.forward('MRVL',1,160.61);
        assert.equal(v.pe.toFixed(2),'18.59');
        assert.equal(v.peg.toFixed(2),'0.26');
        const db=JSON.parse(require('fs').readFileSync('public/data.json'));
        assert.equal(db.release,'1.7.1');
        for(const [t,c] of Object.entries(db.stocks)){
          const vals=[0,1,2].map(i=>V16.calculate(t,c,1,1,V16.preset(t,i,c),'2026-12-28'));
          for(const k of 'NER'){
           const v=vals.map(x=>x.rows[k].v);
           if(v.every(Number.isFinite))assert(v[0]<=v[1]&&v[1]<=v[2],t+k);
          }
          if(t==='MRVL'&&c.reports['10-Q']?.acc==='0001835632-26-000034'&&c.extra['Shares outstanding'])assert.equal(vals[1].shares,922300000);
          if(c.gate17.status==='Reviewed filing'&&t!=='INTC'){
           const s=V16.preset(t,1,c);
           const altered={...c,gate17:{...c.gate17,status:'Review'}};
           assert(Object.values(V16.calculate(t,altered,1,1,s).rows).every(r=>!r.v));
          }
        }
        """
        subprocess.run(['node'],input=engine16()+script,text=True,check=True)
