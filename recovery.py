"""Reviewed SEC statement columns. Only fill a gap on an exact source match."""
from decimal import Decimal
import json,re
from pathlib import Path

sources=json.loads(Path('sources162.json').read_text(encoding='utf8'))
D='Total debt'
G='Gross profit'
C='Current liabilities'

def usd(v):
    x=Decimal(str(v))*1000000
    if x<0 or x!=int(x):raise ValueError('Invalid USD amount')
    return int(x)

def same(c,r,k,url,i=0):
    root='https://www.sec.gov/Archives/edgar/data/'+str(int(c['cik']))+'/'
    return (url.startswith(root) and any(j==i and link.split('#')[0]==url
            for j,link,_ in r.get('links',{}).get(k,[])))

def recover(t,c,r,calculate,allowed):
    a=r['values']
    ok=lambda k:r['checks'].get(k,{}).get('state') in allowed
    def add(key,amount,deps,reason,proof):
        if not all(map(ok,deps)):return
        calculate(r,key,deps,lambda *vs:amount,reason)
        if ok(key):r['statementProof']=proof
    if t=='ORCL' and G not in a and all(map(ok,['Revenue','_op','Operating income'])):
        if a['Revenue'][0]-a['_op'][0]!=a['Operating income'][0]:return
        costs=0
        docs=[]
        for i,(_,_,start,end,value) in enumerate(a['_op'][2]):
            proof=sources['expenses'].get(start+'/'+end)
            if not proof or not same(c,r,'_op',proof['url'],i):return
            v=proof['lines_m']
            if len(v) not in (8,9) or sum(map(usd,v))!=value:return
            costs+=(-1 if i else 1)*sum(map(usd,v[:3]))
            docs.append(dict(url=proof['url'],period=start+' to '+end,
                 components=list(zip(['Cloud and software / license support','Hardware','Services'],map(usd,v[:3])))))
        if not docs or not 0<costs<=a['_op'][0]:return
        add(G,a['Revenue'][0]-costs,['Revenue','_op','Operating income'],
            'Calculated proxy. Revenue less the first three direct expense lines. Separate intangible amortization excluded. Full expense sum checked against operating income.',
            dict(key=G,docs=docs))
        return
    if r['checks'][D]['state']!='Unavailable' or D in a or r.get('unmappedDebt') or not ok(C):return
    end=r['end']
    f=sources['face'].get(t,{}).get(end)
    n=sources['notes'].get(t,{}).get(end)
    if not (f or n):return
    url=(f or n)['url']
    if not same(c,r,C,url) or not ok('Assets'):return
    tags=[k for k in a if k.startswith('_debt') and k!='_debtGain']
    if any(not ok(k) or not same(c,r,k,url) or a[k][0]<0 or k!='_debt'+a[k][1] for k in tags):return
    deps=tags+[C]
    if f:
        if tags!=[f['tag']] or not ok('_liab') or not same(c,r,'_liab',url):return
        deps.append('_liab')
        lines=f['current']+f['noncurrent']
        if any(type(x)!=int or x<0 for k,x in lines):return
        if sum(x for k,x in f['current'])!=a[C][0] or sum(x for k,x in lines)!=a['_liab'][0]:return
        debt=[(k,v) for k,v in lines if re.search('debt|convertible senior notes|borrowings|commercial paper',k,re.I)]
        if len(debt)!=1 or debt[0][1]!=a[tags[0]][0]:return
        amount=debt[0][1]
        reason='Single borrowing line on the reviewed consolidated balance sheet. Both liability subtotals reconcile. Separate lease lines excluded. Borrowings embedded in other lines may not be visible.'
        components=debt
        r['debtTerms']=tags
    else:
        if n['current']!=a[C][0]:return
        v=list(map(usd,n['components_m']))
        if t in ('GOOGL','AMZN','AMD'):
            face,cost,current,long,paper=v
            if face-cost!=current+long:return
            expected={'_debtLongTermDebtCurrent':current,'_debtLongTermDebtNoncurrent':long,
                      '_debtCommercialPaper':paper,'_debtDebtLongtermAndShorttermCombinedAmount':current+long}
            if t=='GOOGL' and end=='2022-12-31':expected['_debtLongTermDebtCurrent']=0
            if any(expected.get(k)!=a[k][0] for k in tags):return
            components=[('Current carrying portion',current),('Noncurrent carrying portion',long),('Commercial paper',paper)]
            reason='Debt note. Current plus noncurrent equals face less unamortized discount and issuance costs. Commercial paper added separately.'
            if t=='GOOGL' and end<'2023':reason+=' Includes finance leases and other amounts in the note. Current notes alone omit the current lease component.'
            if t=='AMZN' and end=='2022-12-31':reason+=' Approximate. Commercial paper reported to USD 0.1 billion.'
        elif t=='PANW' and not tags and v==[0,0]:
            components=[('2025 notes settled by June 2025',0),('Credit agreement undrawn',0)]
            reason='Debt note confirms conversion or settlement of all 2025 notes and no facility draw.'
        elif t=='FTNT' and not tags and len(v)==1:
            components=[('Long-term debt',v[0])]
            reason='Consolidated balance sheet and senior notes disclosure. Both series classified as long term.'
        else:return
        amount=sum(x for _,x in components)
        r['debtTerms']=[]
    if amount>a.get('_liab',a['Assets'])[0]:return
    add(D,amount,deps,reason,dict(key=D,docs=[dict(url=url,period=end,components=components)]))

def supplement(t,c):
    out=c['extra']
    q=c['Q'][0]
    end=q['end']
    fy=c['FY'][0]
    docs=c['reports']
    if not docs:return
    if not all(d['url'].startswith('https://www.sec.gov/Archives/edgar/data/'+str(int(c['cik']))+'/'+d['acc'].replace('-','')+'/') for d in docs.values()):return
    urls=[docs[k]['url'] for k in ('10-K','10-Q')]
    a=sources['assets'].get(t)
    if a and a['end']==end and a['url']==urls[1] and 'Current securities' not in out:
        cash=usd(a['cash_m'])
        parts=list(map(usd,a['securities_m']))
        total=cash+sum(parts)+sum(map(usd,a['other_lines_m']))
        if (cash==q['eligible'].get('Cash') and total==q['eligible'].get('Current assets')
            and all(same(c,q,k,a['url']) for k in ('Cash','Current assets'))):
            labels=['Marketable debt securities','Marketable equity securities'] if t=='NVDA' else ['Current marketable securities / short-term investments']
            out['Current securities']=[sum(parts),[[v,'',end,k,a['url'],'Current assets reconciled to the filed total.'] for k,v in zip(labels,parts,strict=True)]]
            c.setdefault('bridges',{})['Current securities']='SEC balance sheet. Cash and all current asset lines reconcile. No noncurrent investments included.'
    d=sources['flows'].get(t)
    ends=[fy['end'],end,c['Q'][4]['end']]
    if (d and d['ends']==ends and d['urls']==urls and 'D&A' not in out and docs['10-K']['end']==ends[0] and docs['10-Q']['end']==end):
        from datetime import date,timedelta
        starts=[fy['start'],str(date.fromisoformat(fy['end'])+timedelta(days=1)),fy['start']]
        refs=[]
        for i,(x,y) in enumerate(d['components_m']):
            refs.append([usd(x)+usd(y),starts[i],ends[i],d['label'],urls[min(i,1)],f'{x} + {y} million USD'])
        v=refs[0][0]+refs[1][0]-refs[2][0]
        if v>0:
            out['D&A']=[v,refs]
            c.setdefault('bridges',{})['D&A']='Calculated using SEC statements and notes. FY + current year to date − prior year to date. Definitions and reporting precision vary.'
    x=sources['external']
    if (t==x['t'] and 'D&A' not in out and x['urls']==urls and end==x['end']
        and c['ttm'].get('Net income')==x['net'] and x['value']>0):
        c['secondary']=x
    if t=='MSFT' and end=='2026-09-30' and out.get('D&A',[None])[0]==42500000000:
        c['secondaryCheck']=dict(end=end,value=42500000000,checked='2026-12-27',
             url='https://stockanalysis.com/stocks/msft/financials/cash-flow-statement/?p=quarterly')
