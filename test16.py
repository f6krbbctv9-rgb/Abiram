"""Cross-check the actual browser engine with separate present-value calculations.
All test quotes, dates and mutations stay in memory or a temporary directory.
"""
import json, math, os, shutil, subprocess, tempfile, unittest
from pathlib import Path
from build import engine16

JS = r"""
const assert=require('node:assert/strict');
const stocks=JSON.parse(require('fs').readFileSync('public/data.json')).stocks;
const data=[];
for(const [t,p] of Object.entries(V16.policy)){
 const c=stocks[t],s=V16.preset(t);
 assert.equal(s.mos,10);
 assert.equal([...p[0]].sort().join(''),'ENR');
 const run=(c1=c,params=s,fx=1.0678,price=276,day='2026-12-24')=>V16.calculate(t,c1,fx,price,params,day).rows;
 for(const i of [0,1,2]){
  const params=V16.preset(t,i);
  data.push([t,params,run(c,params)]);
 }
 for(const v of Object.values(run(c,s,null)))assert.equal(v.v,null);
 for(const v of Object.values(run(c,s,1,null)))assert.equal(v.up,null);
 const changed=structuredClone(c);changed.reports['10-Q'].acc='changed';
 for(const v of Object.values(run(changed)))assert.equal(v.v,null);
 assert.equal(run(c,s,1,1,'2099-01-01').S.v,null);
 for(const id of ['N','R']){
  assert.equal(run(c,{...s,rate:3,term:3})[id].v,null);
  assert.equal(run({...c,ttm:{...c.ttm,'Free cash flow':null}})[id].v,null);
  assert.equal(run({...c,extra:{}})[id].v,null);
 }
 const gap=structuredClone(c);
 delete gap.FY[1].eligible['Free cash flow'];
 assert.equal(run(gap).N.v,null);
 assert.equal(run(gap).R.v,null);
 const base=run();
 for(const id of 'NRE'){
  assert.equal(run(c,{...s,mos:20})[id].v,base[id].v);
  assert.equal(run(c,{...s,growth:null})[id].v,null);
 }
 if(t==='AMAT'&&base.N.v&&c.FY[0].end==='2026-10-25'){
  assert.equal(base.N.v.toFixed(2),'182.06');
  assert.equal(base.E.v.toFixed(2),'245.97');
  assert.equal(base.R.v.toFixed(2),'179.15');
  assert.ok(run(c,{...s,margin:30}).R.v>base.R.v);
 }
}
console.log(JSON.stringify(data))
"""

def flows(sales, margin, target, growth, rate, stable):
    # Work backwards, discounting the remaining business one year at a time.
    amounts=[]
    for year in range(1,11):
        fade=max(0,year-5)/5
        sales*=1+(1-fade)*growth+fade*stable
        weight=min(1,year/5)
        amounts.append(sales*(margin*(1-weight)+target*weight))
    value=amounts[-1]*(1+stable)/(rate-stable)
    for amount in reversed(amounts):
        value=(amount+value)/(1+rate)
    return value

class Valuation(unittest.TestCase):
    def test_scenarios(self):
        db=json.loads(Path('public/data.json').read_text())['stocks']
        rules=json.loads(Path('policy16.json').read_text())
        ref=json.loads(Path('sws16.json').read_text())
        self.assertEqual(set(db)-{'ADI'},set(rules))
        self.assertEqual(set(rules),set(ref))
        doc=Path('public/index.html').read_text()
        self.assertIn(engine16(),doc)
        subprocess.run(['node','--check'],input=doc.split('<script>')[1].split('</script>')[0],text=True,check=True)
        result=json.loads(subprocess.check_output(['node'],input=engine16()+JS,text=True))
        self.assertEqual(len(result),72)
        for t,s,rows in result:
            date,usd,url=ref[t]
            self.assertIn('-'+t.lower()+'/',url)
            self.assertTrue(url.startswith('https://simplywall.st/stocks/us/') and url.endswith('/valuation'))
            self.assertGreater(usd,0)
            company=db[t]
            years=company['FY'][:s['years']]
            cyc=rules[t][1]=='cycle'
            for key,row in rows.items():
                if row['v'] is None:
                    self.assertTrue(row['why'])
                    self.assertIsNone(row['entry'])
                    continue
                if key=='S':
                    value=usd
                else:
                    g,r,h=[s[x]/100 for x in ('growth','rate','term')]
                    if key=='E':
                        eps=[y['eligible']['Diluted EPS'] for y in years]
                        start=sum(eps)/len(eps) if cyc else eps[0]
                        value=start*(1+g)**5*s['pe']/(1+r)**5
                        if t=='AMAT':
                            value+=sum(2.05*(1+g)**i/(1+r)**i for i in range(1,6))
                    else:
                        total=sum(y['eligible']['Revenue'] for y in years)
                        ratio=sum(y['eligible']['Free cash flow'] for y in years)/total
                        a=company['ttm']
                        base=total/len(years) if cyc else a['Revenue']
                        initial=ratio if key=='N' else a['Free cash flow']/a['Revenue']
                        count=company['extra']['Shares outstanding'][0]+(21778000 if t=='MRVL' else 0)
                        value=flows(base,initial,ratio,g,r,h)/count
                self.assertAlmostEqual(row['v'],value/1.0678,places=7,msg=(t,key))
                self.assertAlmostEqual(row['entry'],row['v']*.9,places=7)
                self.assertAlmostEqual(row['up'],(row['v']/276-1)*100,places=7)

    def test_pages_browser(self):
        if not os.getenv('GITHUB_ACTIONS'):
            self.skipTest('Chrome smoke test runs on the Pages runner')
        browser=shutil.which('google-chrome') or shutil.which('chromium')
        self.assertTrue(browser)
        smoke="""<script>
        for (const t of tickers) {
          focusTicker=t;openView('valuation');
          if(Boolean($('models16'))!==(t!=='ADI'))throw Error(t);
          if(t==='ADI')continue;
          if(document.querySelectorAll('#numbers16 .line16').length!==5)throw Error('Missing rows');
          choose16(2);edit16('mos','12');choose16();
        }
        openView('list');document.querySelector('[data-sort=up16]').click();
        if(document.querySelectorAll('#watchTable tr').length!==26)throw Error('Watchlist');
        openView('compare');
        if(!$('research').textContent.includes('Intrinsic valuation'))throw Error('Compare');
        document.body.dataset.checked='complete';
        </script>"""
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'smoke.html'
            f.write_text(Path('public/index.html').read_text().replace('</html>',smoke+'</html>'))
            proc=subprocess.run([browser,'--headless','--disable-gpu','--no-sandbox','--disable-background-networking',
                                 '--user-data-dir='+tmp+'/profile','--dump-dom',f.as_uri()],
                                capture_output=True,timeout=60,check=True)
            self.assertTrue(b'data-checked="complete"' in proc.stdout,proc.stderr[-600:])

if __name__=='__main__':unittest.main()
