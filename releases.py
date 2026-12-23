"""Conservative earnings release readers. A new layout never replaces a filing silently."""
from evidence import *
from urllib.parse import urljoin,urlsplit
from datetime import date
def number(x):
    x=x.strip().replace(',','').replace(' ','').replace('$','')
    if x in ('—','–','-'):return 0
    return float(x.replace('(','-').replace(')',''))
def tables(raw):
    doc=html.fromstring(raw)
    lines=defaultdict(list)
    for tr in doc.xpath('//tr'):
        a=[' '.join(x.text_content().split()) for x in tr.xpath('./td|./th') if x.text_content().strip() not in ('','$',')','(','%')]
        if len(a)<2:continue
        label=a[0].lower().replace('’',"'")
        if len(label)>140:continue
        v=[]
        for x in a[1:]:
            try:v.append(number(x))
            except ValueError:break
        if v:lines[label].append(v)
    return lines
def parse(t,r,f,raw,src):
    annual=f=='FY'
    d=tables(raw)
    def line(key,i=0,pos=-1):
        a=next(v for k,v in d.items() if k.startswith(key))
        return round(a[pos][i]*scale)
    scale=1000000
    oc='net cash provided by operating activities'
    ocf=r['values']['Operating cash flow'][0];cap=r['values']['CapEx'][0]
    b={'url':src}
    if t=='NVDA':
        j=3 if annual else 0
        o=line('gaap net cash provided by operating activities',j)
        p=abs(line('purchases related to property and equipment',j))
        cost=abs(line('principal payments on property',j))
        val=line('free cash flow',j)
        check(o-p-cost==val,'NVIDIA release reconciliation')
        check(max(abs(o-ocf),abs(p-cap))<=2000000,'NVIDIA period or amount')
        b.update(ocf=o,cap=p,principal=cost,reported=val)
        if not annual and 'Diluted EPS' not in r['values'] and len(d['diluted'])>=2:
            eps,shares=d['diluted'][0][0],round(d['diluted'][1][0]*scale)
            if shares and abs(r['values']['Net income'][0]/shares-eps)<0.006:b.update(eps=eps,shares=shares)
    elif t=='AMZN':
        if annual:
            v=line('free cash flow -- ttm',5)
            b.update(reported=v)
        else:
            o=line('net cash provided by (used in) operating activities',1)
            p=abs(line('purchases of property and equipment',1))
            plus=line('proceeds from property',1)
            check((o,p)==(ocf,cap),'Amazon quarter')
            b.update(ocf=o,cap=p,proceeds=plus)
    elif t in ('PANW','FTNT'):
        j=2 if annual else 0
        o=line(oc,j);p=abs(line('less: purchases of property',j))
        val=line('free cash flow',j)
        check((o,p)==(ocf,cap),'Period mismatch')
        adj=sum(abs(v[-1][j])*scale for k,v in d.items() if k.startswith('less: proceeds from'))
        check(o-p-round(adj)==val,'Unmapped adjustment')
        b.update(ocf=o,cap=p,reported=val,deduction=round(adj))
        if 'adjusted free cash flow' in d:b['adjusted']=line('adjusted free cash flow',j)
    elif t=='LRCX' and not annual:
        scale=1000
        o=line(oc);p=abs(line('capital expenditures and intangible'))
        check((o,p)==(ocf,cap),'Lam period')
        b.update(ocf=o,cap=p)
    elif t=='QCOM' and annual:
        o=line(oc);p=abs(line('capital expenditures'))
        check((o,p)==(ocf,cap),'Qualcomm year')
        b.update(ocf=o,cap=p)
    else:
        # A match requires both components in a single column. Never infer a company FCF.
        for key,vs in d.items():
            if not key.startswith(('purchases of property','capital expenditures','payments for acquisition of property','additions to property')):continue
            for v in vs:
                for a in d.get(oc,[]):
                    for j,(o,p) in enumerate(zip(a,v)):
                        for mult in (1000,1000000):
                            if (round(o*mult),round(abs(p)*mult))==(ocf,cap):
                                return dict(url=src,ocf=ocf,cap=cap)
        return None
    return b
def sec_release(t,c,rr,end):
    for j,s in enumerate(rr['items']):
        lag=(date.fromisoformat(rr['filingDate'][j])-date.fromisoformat(end)).days
        if '2.02' not in s or not 1<=lag<=84:continue
        a=rr['accessionNumber'][j]
        if seed:
            if t=='NVDA':
                for p in cache.glob('ex*.url'):
                    if a.replace('-','') in p.read_text():yield p.read_text(),p.with_suffix('.htm').read_bytes()
            elif (cache/(a+'.ex')).exists():yield (cache/(a+'.url')).read_text(),(cache/(a+'.ex')).read_bytes()
            continue
        raw=download(url(c,a,rr['primaryDocument'][j]),a+'.8k',True)
        if not raw:continue
        links=html.fromstring(raw).xpath('//a/@href')
        for l in dict.fromkeys(links):
            if not re.fullmatch('[A-Za-z0-9._-]+[.]htm[l]?',l) or not re.search('99[_x.-]?1|pr[.]htm|exhibit99|ex99',l,re.I):continue
            src=url(c,a,l)
            body=download(src,a+'-'+l+'.ex',True)
            if body:yield src,body
def ir_release(t,end,config):
    if t not in config:return
    cfg=config[t];home=cfg['news'];links=list(cfg['pages'].get(end,[]))
    local=Path('releases')/(t+'-'+end+'.html')
    stamp=date.fromisoformat(end).strftime('%B %d, %Y').replace(' 0',' ').lower()
    if local.is_file() and links:
        body=local.read_bytes()
        if stamp in ' '.join(html.fromstring(body).text_content().split()).lower():
            yield links[0],body
    if not links:
        raw=download(home,'ir-'+t,True)
        if raw:
            for a in html.fromstring(raw).xpath('//a[@href]'):
                link=urljoin(home,a.get('href'))
                if re.search('quarter|financial.results|earnings.release',link+' '+a.text_content(),re.I):links.append(link)
    for i,link in enumerate(list(dict.fromkeys(links))[:5]):
        if urlsplit(link).hostname!=urlsplit(home).hostname or not link.startswith('https://'):continue
        body=download(link,'ir-'+t+end+str(i),True)
        if not body or body.startswith(b'%PDF'):continue
        txt=' '.join(html.fromstring(body).text_content().split()).lower()
        stamp=date.fromisoformat(end).strftime('%B %d, %Y').replace(' 0',' ').lower()
        if stamp in txt:yield link,body
def capture(t,c,rr,rows,baseline):
    config=json.loads(Path('ir.json').read_text(encoding='utf8'))
    for f in ('Q','FY'):
        for i,r in enumerate(rows[f]):
            past=baseline.get((f,r['end']))
            if past and past['values']==r['values'] and past.get('release'):
                r['release']=past['release'];continue
            if t not in ('NVDA','QCOM','AMZN','PANW','LRCX','FTNT') and i>0:continue
            if (t=='QCOM' and f=='Q' and r['end'] in [y['end'] for y in rows['FY']]):continue
            sources=[lambda:sec_release(t,c,rr,r['end'])]
            if i==0 or config.get(t,{}).get('pages',{}).get(r['end']):sources.append(lambda:ir_release(t,r['end'],config))
            for provider in sources:
                try:
                    for src,raw in provider():
                        try:
                            result=parse(t,r,f,raw,src)
                            if result:r['release']=result;break
                        except (ValueError,KeyError,StopIteration,IndexError,TypeError,OverflowError):continue
                except (OSError,ValueError,ET.ParserError):continue
                if 'release' in r:break

def recover_spending(t,c,rr,rows):
    # Only recover a missing line from a period-specific layout with matching
    # operating cash flow. A release-only input remains under review.
    config=json.loads(Path('ir.json').read_text(encoding='utf8'))
    for f in ('Q','FY'):
        for r in rows[f]:
            if 'CapEx' in r['values'] or 'Operating cash flow' not in r['values']:continue
            oc=r['values']['Operating cash flow'][0]
            rules={
                'NVDA':('gaap net cash provided by operating activities','purchases related to property and equipment',3 if f=='FY' else 0,1e6),
                'FTNT':('net cash provided by operating activities','less: purchases of property',2 if f=='FY' else 0,1e6),
                'LRCX':('net cash provided by operating activities','capital expenditures and intangible',0,1e3),
                'QCOM':('net cash provided by operating activities','capital expenditures',0,1e6),
                'AMZN':('net cash provided by (used in) operating activities','purchases of property and equipment',1,1e6),
                'PANW':('net cash provided by operating activities','less: purchases of property',2 if f=='FY' else 0,1e6)}
            if t not in rules or (t in ('AMZN','LRCX') and f=='FY') or (t=='QCOM' and f=='Q'):continue
            op,tag,j,m=rules[t]
            for source in (sec_release(t,c,rr,r['end']),ir_release(t,r['end'],config)):
                for src,raw in source:
                    try:
                        lines=tables(raw)
                        amount=round(abs(next(v[-1][j] for k,v in lines.items() if k.startswith(tag)))*m)
                        if round(lines[op][-1][j]*m)!=oc:continue
                        candidate={**r,'values':dict(r['values'],CapEx=[amount])}
                        rel=parse(t,candidate,f,raw,src)
                        if not rel:continue
                        r['release']=rel
                        r['fallback']=src
                        r['values']['CapEx']=[amount,tag,[['release','release',r['start'],r['end'],amount]]]
                        break
                    except (KeyError,StopIteration,IndexError,ValueError,TypeError):continue
                if r.get('fallback'):break
