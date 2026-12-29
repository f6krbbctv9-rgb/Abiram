"""Cross-check the actual browser engine with separate present-value calculations.
All test quotes, dates and mutations stay in memory or a temporary directory.
"""
import re, json, math, os, shutil, subprocess, tempfile, unittest
from pathlib import Path
from build import engine16

JS = r"""
const assert=require('node:assert/strict');
const stocks=JSON.parse(require('fs').readFileSync('public/data.json')).stocks;
const data=[];
for(const [t,p] of Object.entries(V16.policy)){
 const c=stocks[t],s=V16.preset(t,1,c);
 assert.equal(s.mos,10);
 assert.equal([...p[0]].sort().join(''),'ENR');
 const run=(c1=c,params=s,fx=1.0678,price=276,day='2026-12-24')=>V16.calculate(t,c1,fx,price,params,day).rows;
 for(const i of [0,1,2]){
  const params=V16.preset(t,i,c);
  data.push([t,params,run(c,params)]);
 }
 for(const v of Object.values(run(c,s,null)))assert.equal(v.v,null);
 for(const v of Object.values(run(c,s,1,null)))assert.equal(v.up,null);
 const changed=structuredClone(c);changed.reports['10-Q'].acc='changed';
 for(const v of Object.values(run(changed)))assert.equal(v.v,null);
 assert.equal(V16.forward(t,null,10).pe,null);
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
 if(base.R.v&&s.margin===null&&s.scenario===1){
  assert.ok(run(c,{...s,margin:99}).R.v>base.R.v);
 }
 const noSBC=structuredClone(c);delete noSBC.extra['Stock compensation'];
 for(const id of 'NR')assert.equal(run(noSBC)[id].v,null);
 if(t==='MRVL')assert.equal(base.E.v,null);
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
        self.assertEqual(set(db),set(rules))
        self.assertEqual(set(rules),set(ref))
        doc=Path('public/index.html').read_text()
        self.assertIn(engine16(),doc)
        subprocess.run(['node','--check'],input=doc.split('<script>')[1].split('</script>')[0],text=True,check=True)
        result=json.loads(subprocess.check_output(['node'],input=engine16()+JS,text=True))
        self.assertEqual(len(result),72)
        for t,s,rows in result:
            url=ref[t]
            self.assertIn('-'+t.lower()+'/',url)
            self.assertTrue(url.startswith('https://simplywall.st/stocks/us/') and url.endswith('/valuation'))

            company=db[t]
            years=company['FY'][:s['years']]
            cyc=rules[t][1]=='cycle'
            for key,row in rows.items():
                if row['v'] is None:
                    self.assertTrue(row['why'])
                    self.assertIsNone(row['entry'])
                    continue
                self.assertIn(key,'ENR')
                if key in 'ENR':
                    g,r,h=[s[x]/100 for x in ('growth','rate','term')]
                    if key=='E':
                        eps=[y['eligible']['Diluted EPS'] for y in years]
                        start=sum(eps)/len(eps) if cyc else eps[0]
                        if t=='INTC':
                            margin=sorted(y['eligible']['Net income']/y['eligible']['Revenue'] for y in years)[2]
                            start=margin*company['ttm']['Revenue']/max(company['extra']['Shares outstanding'][0],company['Q'][0]['eligible']['Diluted shares'])
                        value=start*(1+g)**5*s['pe']/(1+r)**5
                    else:
                        total=sum(y['eligible']['Revenue'] for y in years)
                        ratio=sum(y['eligible']['Free cash flow'] for y in years)/total
                        a=company['ttm']
                        base=total/len(years) if cyc else a['Revenue']
                        sbc=company['extra']['Stock compensation'][0]/a['Revenue']
                        initial=(ratio if key=='N' else a['Free cash flow']/a['Revenue'])-sbc
                        margins=[y['eligible']['Free cash flow']/y['eligible']['Revenue'] for y in years]
                        if key=='R' and s['scenario']!=1:
                            ratio=(ratio+(min if s['scenario']==0 else max)(margins))/2
                        ratio-=sbc
                        count=max(company['Q'][0]['eligible']['Diluted shares'],company['extra']['Shares outstanding'][0]+(21778000 if t=='MRVL' else 0))
                        value=flows(base,initial,ratio,g,r,h)/count
                self.assertAlmostEqual(row['v'],value/1.0678,places=7,msg=(t,key))
                self.assertAlmostEqual(row['entry'],row['v']*.9,places=7)
                self.assertAlmostEqual(row['up'],(row['v']/276-1)*100,places=7)

    def test_reverse_and_peg(self):
        script=r"""
        const assert=require('node:assert/strict');
        const stocks=JSON.parse(require('fs').readFileSync('public/data.json')).stocks;
        const annual=[1.331,1.21,1.1,1].map((x,i)=>({start:(2025-i)+'-01-01',end:(2025-i)+'-12-31',eligible:{'Diluted EPS':x}}));
        const peg=()=>V16.peg({FY:annual},20).value;
        assert(Math.abs(peg()-2)<1e-10);
        assert.equal(V16.peg({FY:annual},null).value,null);
        for(const x of [1,.8,0,null]){annual[0].eligible['Diluted EPS']=x;assert.equal(peg(),null)}
        annual[0].eligible['Diluted EPS']=2;annual[1].start='2024-01-02';
        assert.equal(peg(),null);
        const results=[];
        for(const t of Object.keys(V16.policy)){
          const c=stocks[t],s=V16.preset(t,1,c);
          const run=(price,fx=1.0678)=>V16.expectations(t,c,s,fx,price,'2026-12-24');
          assert(!run(276,null).id);
          const a=run(276);
          if(!a.id){assert(a.why);continue}
          assert.equal(run(null).required,null);
          assert.equal(run(null).safe,null);
          assert.deepEqual(a.sensitivity.map(x=>x.g),[0,1,2].map(i=>V16.preset(t,i,c).growth));
          for(const row of a.sensitivity){
            if(row.v===null){assert.equal(row.entry,null);continue}
            assert(Math.abs(run(row.v).required-row.g)<1e-6);
            assert(Math.abs(run(row.entry).safe-row.g)<1e-6);
          }
          results.push([t,s,a]);
        }
        console.log(JSON.stringify(results));
        """
        results=json.loads(subprocess.check_output(['node'],input=engine16()+script,text=True))
        db=json.loads(Path('public/data.json').read_text())['stocks']
        rules=json.loads(Path('policy16.json').read_text())
        for t,s,a in results:
            c=db[t]
            years=c['FY'][:s['years']]
            sales=sum(y['eligible']['Revenue'] for y in years)
            target=sum(y['eligible']['Free cash flow'] for y in years)/sales
            base=sales/len(years) if rules[t][1]=='cycle' else c['ttm']['Revenue']
            cost=c['extra']['Stock compensation'][0]/c['ttm']['Revenue']
            target-=cost
            start=target if a['id']=='N' else c['ttm']['Free cash flow']/c['ttm']['Revenue']-cost
            count=max(c['Q'][0]['eligible']['Diluted shares'],c['extra']['Shares outstanding'][0]+(21778000 if t=='MRVL' else 0))
            def value(g):
                return flows(base,start,target,g/100,s['rate']/100,s['term']/100)/count/1.0678
            for key,price in [('required',276),('safe',276/.9)]:
                if a[key] is not None:
                    self.assertAlmostEqual(value(a[key]),price,places=7,msg=t)
                else:
                    self.assertFalse(value(-50)<=price<=value(50),t)
            for x in a['sensitivity']:
                v=value(x['g'])
                if v>0:
                    self.assertAlmostEqual(v,x['v'],places=7)
                    self.assertAlmostEqual(v*.9,x['entry'],places=7)
                else:
                    self.assertIsNone(x['v'])

    def test_local_review(self):
        script=r"""
        const assert=require('node:assert/strict'),fs=require('fs');
        const db=JSON.parse(fs.readFileSync('public/data.json')),saved=new Map();
        const restore=()=>{const copy=structuredClone(db);return [copy,Reviews.restore(copy,()=>({getItem:k=>saved.get(k)}))]};
        for(const t of ['NVDA','META']){
          const c=db.stocks[t],alt=Reviews.releaseBasis(t,c);
          if(!alt.releaseBasis)continue;
          assert.equal(alt.ttm['Free cash flow'],c.Q.slice(0,4).reduce((a,r)=>a+r.release.reported,0));
          const bad=structuredClone(c);bad.Q[0].release.reported++;
          assert(!Reviews.releaseBasis(t,bad).releaseBasis);
        }
        const [raw,items]=restore();
        assert.deepEqual(raw,db);
        for(const item of items){
          const {t,j,r,stamp,key}=item;
          saved.set(key,JSON.stringify({stamp,date:'2026-12-24'}));
          const test=structuredClone(r);
          test.release.reported+=1;
          assert.equal(Reviews.candidate(t,db.stocks[t],test),null);
          const bad=structuredClone(r);
          bad.checks['Free cash flow'].state='Failed';
          assert.equal(Reviews.candidate(t,db.stocks[t],bad),null);
        }
        const [approved,rows]=restore();
        for(const {t,j,r,changed} of rows){
          const b=r.release;
          for(const k of changed)assert.equal(r.checks[k].state,'Reviewed');
          assert.equal(r.eligible['Free cash flow'],b.ocf-b.cap-b.principal);
          const c=approved.stocks[t],q=c.Q.slice(0,4);
          if(j<4&&q.every(x=>Number.isFinite(x.eligible['Free cash flow']))&&q[0].end!==c.FY[0].end)
            assert.equal(c.ttm['Free cash flow'],q.reduce((n,x)=>n+x.eligible['Free cash flow'],0));
          const stale=structuredClone(db);
          stale.stocks[t].Q[j].release.url+='?revision=2';
          Reviews.restore(stale,()=>({getItem:k=>saved.get(k)}));
          assert.equal(stale.stocks[t].Q[j].status,'Review');
        }
        saved.clear();assert.deepEqual(restore()[0],db);
        """
        subprocess.run(['node'],input=Path('review161.js').read_text()+script,text=True,check=True)

    def test_pages_browser(self):
        if not os.getenv('GITHUB_ACTIONS'):
            self.skipTest('Chrome smoke test runs on the Pages runner')
        browser=shutil.which('google-chrome') or shutil.which('chromium')
        self.assertTrue(browser)
        smoke="""<script>
        function checkOrder(){
          const content=$('research').textContent;
          if(!content.includes('PEG · 3Y historical')||!content.includes('Valuation multiples')||
             content.indexOf('Valuation multiples')>=content.indexOf('Intrinsic valuation'))throw Error('Multiples');
        }
        const coverage={prices:0,forward:0,base:0,fullRange:0,pe:0,pfcf:0,yield:0,evEbit:0,evEbitda:0,standalone:0};
        window.onerror=(message,url,line)=>{document.body.dataset.problem=message+' at '+line};
        for (const t of tickers) {
          focusTicker=t;openView('valuation');
          if(!$('models16'))throw Error(t);
          checkOrder();
          if(!$('research').textContent.includes('Reverse DCF')||$('research').textContent.includes('Financial inputs'))throw Error(t+' layout');
          if(document.querySelectorAll('#numbers16 .case17:not(.titles17)').length!==3)throw Error('Missing rows');
          if(document.querySelector('#research input')||document.querySelectorAll('#all171 tr').length!==25)throw Error(t+' controls');
          const a=calc14(t),d=result16(t),k=best171(d);
          if(a.p){
            if(!a.price||!document.querySelector('.trade171')||!$('research').textContent.includes(localTime(a.p.time)))throw Error(t+' trade');
            coverage.prices++;
            if(!a.forward.pe||!a.forward.peg||[...document.querySelectorAll('.forecast18 strong')].map(e=>e.textContent).join()!==[a.forward.pe,a.forward.peg].map(ratio171).join())throw Error(t+' forward');
            coverage.forward++;
          }
          if(a.rt&&stocks[t].gate17.status==='Standalone'&&!d.rows[k].v)throw Error(t+' missing standalone range');
          if(a.rt&&['CRWD','ZS'].includes(t)&&stocks[t].events17?.join()==='425'&&
            stocks[t].reports['10-Q'].acc===V16.policy[t][4]&&stocks[t].reports['10-K'].acc===V16.policy[t][3]&&
            stocks[t].gate17.status!=='Standalone')throw Error(t+' communication hid filing');
          if(d.rows[k].v){
            if(!document.querySelector('.plot17').textContent.includes(cash16(d.rows[k].v)))throw Error(t+' base');
            coverage.base++;
          }
          if(document.querySelector('.band17'))coverage.fullRange++;
          if(stocks[t].gate17.status==='Standalone')coverage.standalone++;
          for(const [i,name] of [[0,'pe'],[1,'pfcf'],[2,'yield'],[4,'evEbit'],[5,'evEbitda']])if(a.ratios[i]!=null)coverage[name]++;
          if(document.querySelectorAll('.ext171 a').length!==2)throw Error(t+' research');
          for(const id of 'NRE')pick17(id);
          choose16(2);choose16();
        }
        document.body.dataset.coverage=Object.entries(coverage).map(x=>x.join('=')).join(' ');
        const prev171=db.market.prices.MSFT;
        db.market.prices.MSFT={time:'2020-01-01T10:00:00Z',venue:'XETA',isin:db.market.listing.MSFT[1],eur:75};
        focusTicker='MSFT';openView('valuation');
        if(calc14('MSFT').price!==75||!document.querySelector('.trade171'))throw Error('Holiday price');
        db.market.prices.MSFT=prev171;
        if($('listTab'))throw Error('Removed tab');
        openView('compare');checkOrder();
        home();queueFor();
        if(reviewItems.length){
          reviewDialog(0);$('decide161').click();
          if(!reviewItems[0].r.reviewDate)throw Error('Approval');
          reviewDialog(0);$('decide161').click();
          if(reviewItems[0].r.reviewDate)throw Error('Undo');
        }
        if(tickers.length!==24)throw Error('Universe');
        if(secondaryDecision()&&calc14('GOOGL').ratios[5]!=null)throw Error('Unverified EBITDA');
        for(const [t,k] of [['ORCL','Gross profit'],['CRWD','Total debt']]){
          if(stocks[t].Q[0].statementProof){
            inspect(t,'Q',0,keys.indexOf(k));
            if(!$('detail').textContent.includes('SEC statement calculation'))throw Error('Evidence '+t);
            $('proof').close();
          }
        }
        document.body.dataset.checked='complete';
        </script>"""
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'smoke.html'
            f.write_text(Path('public/index.html').read_text().replace('</html>',smoke+'</html>'))
            for width in (390,1280):
                proc=subprocess.run([browser,f'--window-size={width},950','--headless','--disable-gpu','--no-sandbox','--disable-background-networking',
                                 '--user-data-dir='+tmp+'/profile','--dump-dom',f.as_uri()],
                                capture_output=True,timeout=60,check=True)
                print('Rendered',width,re.findall(rb'data-(?:coverage|problem)="[^"]*"',proc.stdout))
                self.assertTrue(b'data-checked="complete"' in proc.stdout,proc.stderr[-600:])

if __name__=='__main__':unittest.main()
