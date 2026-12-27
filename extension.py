"""Reconcile supplementary SEC inputs to the filed inline XBRL contexts."""
from evidence import ix, download, url, ET, check
from datetime import date,timedelta
from pathlib import Path
import json, gzip
from collections import Counter

flows={
 'D&A':['DepreciationDepletionAndAmortization','DepreciationAndAmortization'],
 'Stock compensation':['ShareBasedCompensation'],
 'Income tax expense':['IncomeTaxExpenseBenefit'],
 'Pre-tax income':['IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest'],
 'Cash dividends':['PaymentsOfDividends','PaymentsOfDividendsCommonStock'],
 'Buybacks':['PaymentsForRepurchaseOfCommonStock'],
 'Operating capital increase':['IncreaseDecreaseInOperatingCapital','IncreaseDecreaseInOperatingAssetsAndLiabilities'],
 'Receivables increase':['IncreaseDecreaseInAccountsReceivable'],
 'Inventory increase':['IncreaseDecreaseInInventories'],
 'Payables increase':['IncreaseDecreaseInAccountsPayable']
}
points={'Current securities':['MarketableSecuritiesCurrent','ShortTermInvestments'],'Noncurrent securities':['MarketableSecuritiesNoncurrent']}
def cover(raw,cik):
    # Meta cover page reports each class separately, excluded from Company Facts.
    doc=ET.fromstring(raw,ET.XMLParser(recover=True,resolve_entities=False,no_network=True,huge_tree=True))
    ctx={};values={};dates=set()
    units={x.get('id') for x in doc.iter('{*}unit') if [i.text for i in x.iter('{*}measure')]==['xbrli:shares']}
    for x in doc.iter('{*}context'):
        dims=list(x.iter('{*}explicitMember'))
        if len(dims)!=1 or dims[0].get('dimension')!='us-gaap:StatementClassOfStockAxis':continue
        if int(x.find('.//{*}identifier').text)!=int(cik):continue
        ctx[x.get('id')]=(dims[0].text,x.findtext('.//{*}instant'))
    for x in doc.iter('{*}nonFraction'):
        if x.get('name')!='dei:EntityCommonStockSharesOutstanding':continue
        cls,day=ctx[x.get('contextRef')]
        check(cls not in values and x.get('unitRef') in units and x.get('scale','0')=='0' and not x.get('sign'),'share class conflict')
        values[cls]=(int(''.join(x.itertext()).replace(',','')),x.get('id'))
        dates.add(day)
    check(set(values)=={'us-gaap:CommonClassAMember','us-gaap:CommonClassBMember'} and len(dates)==1,'class coverage')
    return dates.pop(),values

def supplement(t,c,rr,data,rows):
    fy,q=rows['FY'][0],rows['Q'][0]
    end=q['end'];facts=data['facts'];docs={}
    for form in ('10-K','10-Q'):
        i=rr['form'].index(form);a=rr['accessionNumber'][i]
        docs[form]=dict(acc=a,day=rr['filingDate'][i],end=rr['reportDate'][i],url=url(c,a,rr['primaryDocument'][i]))
    latest=docs['10-K' if end==fy['end'] else '10-Q']
    check(latest['end']==end and docs['10-K']['end']==fy['end'],'report dates')
    raw={d['acc']:download(d['url'],d['acc']+'.html') for d in [docs['10-K'],latest]}
    tags={a:ix(b,c) for a,b in raw.items()}
    def fact(d,tag,start,finish,ns='us-gaap',unit='USD'):
        a=d['acc'];records=facts[ns].get(tag,{}).get('units',{}).get(unit,[])
        value={x['val'] for x in records if x['accn']==a and x.get('start','')==start and x['end']==finish and x['filed']==d['day']}
        hits=tags[a].get((start,finish,ns+':'+tag,(unit,)),[])
        if len(value)==1 and value=={x[0] for x in hits} and hits[0][1]:
            return [value.pop(),start,finish,tag,d['url']+'#'+hits[0][1],hits[0][2]]
    terms=[(docs['10-K'],fy['start'],fy['end'])]
    if end!=fy['end']:
        terms.extend([(latest,str(date.fromisoformat(fy['end'])+timedelta(days=1)),end),(latest,fy['start'],rows['Q'][4]['end'])])
    out={}
    for name,choices in {**points,**flows}.items():
        candidates=[]
        for tag in choices:
            refs=[fact(d,tag,s,e) for d,s,e in (terms if name in flows else [(latest,'',end)])]
            if all(refs):
                v=sum(z[0]*(-1 if i==2 else 1) for i,z in enumerate(refs))
                if (name in points or name in ('D&A','Cash dividends','Buybacks')) and v<0:continue
                candidates.append([v,refs])
        if len({a[0] for a in candidates})==1:out[name]=candidates[0]
    if t=='META':
        day,vals=cover(raw[latest['acc']],c)
        refs=[[v,'',day,'EntityCommonStockSharesOutstanding',latest['url']+'#'+key,k] for k,(v,key) in vals.items()]
    else:
        days={e for start,e,k,u in tags[latest['acc']] if k=='dei:EntityCommonStockSharesOutstanding' and end<=e<=latest['day']}
        item=fact(latest,'EntityCommonStockSharesOutstanding','',days.pop(),'dei','shares') if len(days)==1 else None
        refs=[item or fact(latest,'CommonStockSharesOutstanding','',end,'us-gaap','shares')]
    if all(refs) and all(z[0]>0 and end<=z[2]<=latest['day'] for z in refs):
        out['Shares outstanding']=[sum(z[0] for z in refs),refs]
    return dict(docs=docs,inputs=out)

def extend(db,extras):
    profiles=json.loads(Path('business.json').read_text())
    for t,c in db.items():
        q=c['Q'][:4]; fy=c['FY'][0];end=q[0]['end'];e=extras.get(t,{})
        check(all((date.fromisoformat(q[i]['start'])-date.fromisoformat(q[i+1]['end'])).days==1 for i in range(3)),t+' fiscal gap')
        check(350<=(date.fromisoformat(end)-date.fromisoformat(q[-1]['start'])).days<=375,t+' fiscal length')
        x={}
        for k in ('Revenue','Gross profit','Operating income','Net income','Operating cash flow','CapEx','Free cash flow'):
            if all(k in r['eligible'] for r in q):x[k]=sum(r['eligible'][k] for r in q)
        c['ttmCheck']={}
        if end==fy['end']:
            for k,v in list(x.items()):
                annual=fy['eligible'].get(k)
                if annual is None or v==annual:continue
                delta=v-annual
                c['ttmCheck'][k]=dict(annual=annual,difference=delta)
                if abs(delta)>min(2000000,abs(annual)*.001):x.pop(k)
        for k,label in [('Gross profit','Gross'),('Operating income','Operating'),('Net income','Net'),('Free cash flow','FCF')]:
            if k in x and x.get('Revenue',0)>0:x[label+' margin %']=100*x[k]/x['Revenue']
        docs=e.get('docs',{})
        if docs and max(d['end'] for d in docs.values())!=end:e={};docs={}
        inputs=e.get('inputs',{})
        for name,(v,refs) in inputs.items():
            check(v==sum(z[0]*(-1 if i==2 else 1) for i,z in enumerate(refs)),t+' '+name)
            check(all(z[4].startswith('https://www.sec.gov/Archives/edgar/data/'+str(c['cik'])+'/') for z in refs),t+' evidence')
        sh=inputs.get('Shares outstanding',[None])[0];dil=q[0]['eligible'].get('Diluted shares')
        if sh and (not dil or not .8<sh/dil<1.2):inputs.pop('Shares outstanding')
        p=profiles[t]
        if all(docs.get(f,{}).get('acc')==p['reports'][f] for f in ('10-K','10-Q')):
            for group,key in [('mix','Revenue'),('geo','Revenue'),('profit','Operating income')]:
                for j in range(len(p.get(group,[[0]])[0])-1):
                    check(sum(r[j+1] for r in p[group])==c['FY'][j]['eligible'][key],t+' '+group)
            c['business']=p
        c.update(ttm=x,extra=inputs,reports=docs)
        from recovery import supplement as recover_extra
        recover_extra(t,c)
    print('Supplementary coverage',Counter(k for c in db.values() for k in c['extra']))
