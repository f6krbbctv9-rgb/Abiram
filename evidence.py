"""Re-read financial facts in inline XBRL. Ignore segment contexts."""
from lxml import etree as ET, html
from decimal import Decimal
from pathlib import Path
import re, json, datetime as dt,time,urllib.request as web,os
from functools import lru_cache
from collections import defaultdict
from base import extract
cache=Path(os.environ.get('AB_CACHE','.cache'))
seed=os.environ.get('SEED')
def check(ok,why):
    if not ok: raise ValueError(why)
def download(url,key,optional=False):
    p=cache/key
    if p.exists() and (seed or key.endswith(('.html','.8k','.ex'))):return p.read_bytes()
    if seed:return None
    email=os.getenv('SEC_EMAIL','')
    check('@' in email,'Set SEC_EMAIL before refreshing')
    cache.mkdir(exist_ok=True)
    for i in range(3):
        time.sleep(.26+3*i)
        try:
            req=web.Request(url,headers={'User-Agent':'Abiram Research '+email if 'sec.gov/' in url else 'Mozilla/5.0 (compatible; Abiram research)'})
            with web.urlopen(req,timeout=35) as f:data=f.read()
            if key.endswith('.json'):json.loads(data)
            if len(data)<500:raise ValueError('Short response')
            p.write_bytes(data)
            return data
        except (OSError,ValueError):
            if i==2 and not optional:raise
def url(c,id,doc):
    return f'https://www.sec.gov/Archives/edgar/data/{c}/{id.replace("-","")}/{doc}'
def ix(data,c):
    doc=ET.fromstring(data,ET.XMLParser(recover=True,resolve_entities=False,no_network=True,huge_tree=True))
    ctx={};unit={};nums=defaultdict(list)
    for x in doc.iter('{*}context'):
        m={y.tag.split('}')[-1]:y.text for y in x.iter() if isinstance(y.tag,str)}
        if 'segment' in m or 'scenario' in m or str(int(m['identifier']))!=str(c):continue
        ctx[x.get('id')]=(m.get('startDate',''),m.get('endDate',m.get('instant')))
    for x in doc.iter('{*}unit'):
        unit[x.get('id')]=tuple(y.text.split(':')[-1] for y in x.iter('{*}measure'))
    for x in doc.iter('{*}nonFraction'):
        context=ctx.get(x.get('contextRef'))
        if not context:continue
        v=''.join(x.itertext()).strip().replace(',','').replace(' ','')
        if x.get('format','').endswith(':fixed-zero') or v in ['—','–','-']:v='0'
        try:n=Decimal(v)*Decimal(10)**int(x.get('scale',0))*(-1 if x.get('sign')=='-' else 1)
        except:continue
        if not n.is_finite():continue
        k=x.get('name')
        row=next(x.iterancestors('{*}tr'),None)
        label=' '.join(''.join(row.itertext()).split())[:110] if row is not None else ''
        amount=[float(n),x.get('id') or '',label]
        dec=x.get('decimals','INF')
        if dec.lstrip('-').isdigit() and -15<=int(dec)<0:
            amount.append(10**(-int(dec))/2)
        nums[(*context,k,unit[x.get('unitRef')])].append(amount)
    return nums
def audit(t,c,rr,rows):
    docs=dict(zip(rr['accessionNumber'],rr['primaryDocument']))
    docs.setdefault('0001326801-24-000012','meta-20231231.htm')
    docs.update({'0001652044-23-000016':'goog-20221231.htm','0001326801-23-000013':'meta-20221231.htm','0001108524-23-000011':'crm-20230131.htm'})
    todo=defaultdict(list)
    for f in ('Q','FY'):
        for r in rows[f]:
            r['links']={}
            for k in r['values']:
                if k in ('Free cash flow','Current ratio') or '%' in k:continue
                if k not in r['values']:continue
                if k=='CapEx' and r.get('fallback'):
                    r['links'][k]=[[0,r['fallback'],'Earnings release only']]
                    continue
                _,tags,refs=r['values'][k]
                r['links'][k]=[]
                for j,(id,date,s,e,val) in enumerate(refs):
                    todo[id].append((s,e,tags.split(' − ')[j],k,val,r,j))
    for id,requests in todo.items():
        doc=docs.get(id)
        if not doc:
            for a in json.loads(download(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json',t+'.json'))['filings']['files']:
                rr2=json.loads(download('https://data.sec.gov/submissions/'+a['name'],a['name']))
                if id in rr2['accessionNumber']:
                    doc=rr2['primaryDocument'][rr2['accessionNumber'].index(id)];break
        check(doc,'Missing accession '+id)
        src=url(c,id,doc)
        raw=download(src,id+'.html')
        check(raw,'Missing filing '+id)
        facts=ix(raw,c)
        for s,e,tag,k,val,r,j in requests:
            unit={'Diluted EPS':('USD','shares'),'Diluted shares':('shares',)}.get(k,('USD',))
            hits=facts.get((s,e,'us-gaap:'+tag,unit),[])
            # Textual notes often round the precise balance-sheet number.
            # Require an exact occurrence and agreement at each occurrence's
            # own declared precision. Do not tolerate competing exact amounts.
            if k.startswith('_debt') and k!='_debtGain':
                if all(abs(h[0]-val)<=(h[3] if len(h)>3 else 0) for h in hits):
                    hits=[h for h in hits if h[0]==val]
            if k=='Diluted shares' and t=='ADBE' and all(abs(x[0]-val)<=500000 for x in hits):hits=[x for x in hits if x[0]==val]
            if {x[0] for x in hits}!={val}:
                print('Conflict',t,id,k,s,e,val,hits[:2],flush=True)
                if k in ('Operating cash flow','CapEx','Revenue'):raise ValueError('Core source mismatch')
                r.setdefault('conflicts',{})[k]=src
                continue
            if t=='AAPL' and k=='_debtLongTermDebt' and len(hits[0])>3:
                r['termTolerance']=hits[0][3]
            _,anchor,label=hits[0][:3]
            r['links'][k].append([j,src+('#'+anchor if anchor else ''),label])
            if t=='AMZN' and k=='CapEx':
                extra=[v[0] for (b,d,concept,u),v in facts.items() if b==s and d==e and u==('USD',) and concept.lower().startswith('amzn:proceedsfromproperty')]
                if extra:r.setdefault('proceeds',[]).append([j,*extra[0][:3],src])
    for f in ('Q','FY'):
        for r in rows[f]:
            for a in r['links'].values():a.sort()
