"""Regression cases for coverage and price selection. Artificial trades stay in memory."""
import unittest,json
from pathlib import Path
from quotes.market import select,listing,utc
class Test(unittest.TestCase):
    def test_published(self):
        db=json.loads(Path('public/data.json').read_text())
        self.assertEqual(db['version'],'1.4')
        self.assertEqual(set(db['stocks']),set(listing))
        self.assertEqual(len(set(x[1] for x in listing.values())),25)
        for t,c in db['stocks'].items():
            for k in ('Revenue','Operating income','Net income','Free cash flow'):
                vals=[q['eligible'].get(k) for q in c['Q'][:4]]
                d=c['ttmCheck'].get(k)
                blocked=d and abs(d['difference'])>min(2000000,abs(d['annual'])*.001)
                self.assertEqual(c['ttm'].get(k),sum(vals) if None not in vals and not blocked else None)
            for k,(v,refs) in c['extra'].items():
                self.assertTrue(all(z[4].startswith('https://www.sec.gov/Archives/edgar/data/'+str(c['cik'])+'/') for z in refs))
                self.assertEqual(v,sum(z[0]*(-1 if i==2 else 1) for i,z in enumerate(refs)))
                if k=='Shares outstanding':
                    self.assertTrue(v>0)
                    if t=='META':self.assertEqual(len(refs),2)
            p=c.get('business')
            if p:
                self.assertEqual(len(p['scores']),5)
                self.assertTrue(all(0<=v<=5 for v in p['scores']))
                self.assertEqual(len(p['factors']),5)
                self.assertTrue(all(p['terms']))
                for j in range(3):self.assertEqual(sum(r[1+j] for r in p['mix']),c['FY'][j]['eligible']['Revenue'])
        for t,r in db['market']['prices'].items():
            self.assertEqual(r['isin'],listing[t][1])
            self.assertGreater(r['eur'],0)
            self.assertIn(r['venue'],('XETA','XETB'))
    def test_trade_filter(self):
        d=utc('2026-12-23T12:00:00Z')
        good=dict(price=123.5,quantity=3,instrumentIdentificationCode=listing['META'][1],priceCurrency='EUR',priceNotation='MONE',venueOfExecution='XETB',tradingSystem='CLOB',flags='ALGO',tradingDateAndTime='2026-12-23T11:40:00Z')
        p={};bad=set()
        for k,v in [('price',-1),('priceCurrency','USD'),('quantity',0),('venueOfExecution','XFRA'),('instrumentIdentificationCode','US02079K1079'),('tradingDateAndTime','2026-12-23T11:59:00Z')]:
            select([{**good,k:v}],d,p,bad)
            self.assertFalse(p)
        select([good,{**good,'price':1,'tradingDateAndTime':'2026-12-23T11:30:00Z'}],d,p,bad)
        self.assertEqual(p['META']['eur'],123.5)
        select([{**good,'flags':'CANC'},good],d,p,bad)
        self.assertFalse(p)
if __name__=='__main__':unittest.main()
