"""Offline rebuild by default. Pass --live to request a fresh SEC snapshot."""
import json,gzip,sys,csv,datetime as dt,random,copy,os
from pathlib import Path
from base import extract
from evidence import download,check,audit
from releases import capture,recover_spending
from quality import quality,validate
def oldrows(c):
    return {(f,r['end']):r for f in ('Q','FY') for r in c.get(f,[])}
def live(original,extras):
    out={}
    for t,name,c in csv.reader(Path('companies.csv').read_text(encoding='utf8').splitlines()):
        print('Checking',t,flush=True)
        data=json.loads(download(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{int(c):010d}.json',t+'-facts.json'))
        rr=json.loads(download(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json',t+'.json'))['filings']['recent']
        from reconciliation import events
        anchor=max(d['day'] for d in extras[t]['docs'].values())
        rows=extract(data,c,t)
        from overview18 import collect
        rows['overview18']=collect(t,data,rows)
        rows['events17'],rows['eventLinks17']=events(rr,anchor,c)
        latest=max(rr['reportDate'][i] for i,m in enumerate(rr['form']) if m in ['10-Q','10-K'])
        check(rows['Q'][0]['end']==latest,t+' newer filing detected')
        recover_spending(t,c,rr,rows)
        past=oldrows(original.get(t,{}))
        # Re-read changed filings and a rotating spot sample. Preserve references
        # only when every underlying fact, accession and date still agrees.
        todo={'Q':[],'FY':[]}
        rng=random.Random(t+str(dt.date.today()))
        for f in todo:
            sample=rng.randrange(len(rows[f]))
            for i,r in enumerate(rows[f]):
                ref=past.get((f,r['end']))
                if i==sample or not ref or any(r[k]!=ref[k] for k in ('start','values')):todo[f].append(r)
                else:
                    for key in ('links','proceeds','conflicts','termTolerance'):
                        if key in ref:r[key]=ref[key]
        audit(t,c,rr,todo)
        capture(t,c,rr,rows,past)
        from quarters import q4,comparative
        comparative(t,rows,past)
        q4(t,c,rr,rows,past)
        from sampling import sample
        sample(t,c,rr,rows,past)
        from extension import supplement
        try:
            extras[t]=supplement(t,c,rr,data,rows)
        except Exception as exc:
            extras.pop(t,None)
            print('Excluded supplementary inputs',t,type(exc).__name__)
        out[t]=dict(name=name,issuer=data['entityName'],cik=c,**rows)
    check(set(out)==set(original),'Issuer universe changed. Review mappings before onboarding.')
    return out
def render(data,stamp):
    db={t:quality(t,copy.deepcopy(c)) for t,c in data.items()}
    n=validate(db)
    from checks import universal
    audit=universal(db)
    from analysis import enrich
    enrich(db)
    return dict(date=stamp,stocks=db,covered=n,version='1.4',**audit)
def publish(data,stamp,extras=None,online=False):
    result=render(data,stamp)
    from history import compare,previous
    from extension import extend
    extend(result['stocks'],extras or {})
    prior,label=previous(online,comparison=True)
    compare(result,prior,label)
    if online:check(label=='Previous Pages build' or bool(prior.get('market',{}).get('prices')),'Previous prices unavailable. Retain prior publication.')
    markets(result,prior,online)

def markets(result,prior,online):
    from quotes.market import update,listing
    result['market']=update(prior.get('market')) if online else dict(listing=listing,prices={},fx=None,files=0)
    from reconciliation import certify
    certify(result,render)
    write(result)
def engine16():
    script=Path('valuation16.js').read_text(encoding='utf8')
    for key,path in [('__POLICY16__','policy16.json'),('__SWS16__','sws16.json'),('__CONSENSUS171__','consensus171.json')]:
        raw=json.loads(Path(path).read_text(encoding='utf8'))
        script=script.replace(key,json.dumps(raw,allow_nan=False).replace('<',r'\u003c'))
    return script

def write(result):
    insights=json.loads(Path('insights18.json').read_text())
    check(set(insights)==set(result['stocks']) and all(len(v)==6 for v in insights.values()),'Overview coverage')
    payload=json.dumps(result,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    doc=Path('template.html').read_text(encoding='utf8')
    doc=doc.replace('__STYLE18__',Path('style18.css').read_text()).replace('__APP18__',Path('app18.js').read_text().replace('__NOTES18__',json.dumps(insights)))
    check(doc.count('__ENGINE16__')==doc.count('__REVIEWS161__')==1,'Valuation template error')
    doc=doc.replace('__ENGINE16__',engine16()).replace('__REVIEWS161__',Path('review161.js').read_text(encoding='utf8'))
    check(doc.count('__DATA__')==1,'Template error')
    folder=Path('public');folder.mkdir(exist_ok=True)
    for k,body in [('data.json',payload),('index.html',doc.replace('__DATA__',payload))]:
        dest=folder/k
        tmp=dest.with_suffix('.tmp')
        tmp.write_text(body,encoding='utf8');os.replace(tmp,dest)
    print(result['covered'],'FCF values. Dashboard ready.')
if __name__=='__main__':
    if '--prices' in sys.argv:
        from history import previous
        result,label=previous(True)
        check(label=='Previous Pages build' and result['version']=='1.4','No current verified build to refresh')
        validate(result['stocks'])
        markets(result,result,True)
        sys.exit(0)
    original=json.load(gzip.open('inputs.json.gz'))
    extras=json.load(gzip.open('extra.json.gz'))
    online='--live' in sys.argv
    publish(live(original,extras) if online else original,str(dt.date.today()) if online else '2026-12-23',extras,online)
