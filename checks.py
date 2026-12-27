"""One audit trail and eligibility policy for all published measures."""
from datetime import date
from collections import Counter
import math
from base import tags
from debt import DEBT,NET,LEASE,assess
MATCH='Calculated & Reconciled'

G='Gross profit'
O='Operating income'
N='Net income'
R='Revenue'
C='Operating cash flow'
F='Free cash flow'
ratios={'Gross margin %':(G,R),'Operating margin %':(O,R),'Net margin %':(N,R),
        'FCF margin %':(F,R),'Current ratio':('Current assets','Current liabilities')}
metrics=[*tags,F,*ratios,DEBT,NET]
allowed={'Verified','Calculated',MATCH}
instant={'Cash','Current assets','Current liabilities','Assets','Equity','_total','_liab','_allEquity','_cashTotal'}

def mark(r,k,state,reason,inputs=()):
    r['checks'][k]=dict(state=state,reason=reason,inputs=list(inputs))

def hold(r,k,why):
    if r['checks'][k]['state'] in allowed:
        mark(r,k,'Review',why,r['checks'][k]['inputs'])

def evidence(t,c,r,k):
    a=r['values']
    if k not in a:
        reason='No matching consolidated disclosure for this period.'
        if t=='ORCL' and k==G:
            reason='Oracle reports several expense categories. No comparable gross profit or single matching cost line was confirmed. No estimate used.'
        return mark(r,k,'Unavailable',reason)
    x,tag,p=a[k]
    b=r.get('release',{})
    root='https://www.sec.gov/Archives/edgar/data/'+str(int(c['cik']))+'/'
    if k in r.get('conflicts',{}):return mark(r,k,'Failed','Filing fact is ambiguous or conflicts with the feed.')
    if k=='CapEx' and r.get('fallback'):return mark(r,k,'Review','Release-only spending. Filing confirmation required.')
    if not p and t=='NVDA' and k in ('Diluted EPS','Diluted shares') and b.get('url','').startswith(root) and b.get('eps' if k=='Diluted EPS' else 'shares')==x:
        return mark(r,k,'Verified','Direct fourth-quarter GAAP earnings exhibit. EPS and share basis checked against net income.')
    links=r.get('links',{}).get(k,[])
    if not p or len(p)!=len(links):return mark(r,k,'Unverified','Incomplete filing evidence.')
    if not all(j==i and u.startswith(root+str(p[i][0]).replace('-','')+'/') for i,(j,u,label) in enumerate(links)):
        return mark(r,k,'Failed','Source does not match company or accession.')
    valid=len(p)==1 and p[0][2]==('' if k in instant or (k.startswith("_debt") and k!="_debtGain") else r['start'])
    if len(p)==2 and k not in instant|{'Diluted EPS','Diluted shares'}:
        valid=p[0][2]==p[1][2] and p[0][2]<r['start'] and (date.fromisoformat(r['start'])-date.fromisoformat(p[1][3])).days==1
    if not valid or p[0][3]!=r['end'] or any(z[1]<z[3] for z in p):return mark(r,k,'Failed','Period or filing date mismatch.')
    raw=p[0][4]-sum(z[4] for z in p[1:])
    split=r.get('split',{})
    if k in split.get('original',{}):
        if raw!=split['original'][k]:return mark(r,k,'Failed','Split basis mismatch.')
        raw=round(raw/split['factor'],7) if k=='Diluted EPS' else raw*split['factor']
    if k in (C,'CapEx') and (x!=raw or x!=b.get('ocf' if k==C else 'cap',x)):
        return mark(r,k,'Review','Earnings release and filing inputs differ. See the cash flow bridge.')
    if x!=raw or not math.isfinite(x):return mark(r,k,'Failed','Source arithmetic mismatch.')
    state='Calculated' if len(p)==2 or k in split.get('original',{}) else 'Verified'
    why='Consolidated filing fact matched by issuer, tag, period, unit and amount.'
    if len(p)==2:why='Quarter calculated from two matching cumulative filing facts.'
    if 'GAAP earnings exhibit' in tag:why='GAAP earnings exhibit. Per-share basis checked against net income.'
    if k in split.get('original',{}):why+=' Converted to the post-split basis.'
    if k=='Equity' and 'Noncontrolling' in tag:why+=' Includes noncontrolling interests.'
    if k=='Cash' and 'RestrictedCash' in tag:why+=' Combined cash tag. Check the original cash definition.'
    mark(r,k,state,why)
    if (k in ('Cash','Current assets','Current liabilities','Assets','Diluted shares') and x<0) or (k in ('Assets','Diluted shares') and not x):
        hold(r,k,'Unexpected sign or zero. Check the source scale.')

def calculate(r,k,deps,fn,why):
    a=r['values']
    if any(r['checks'][j]['state'] not in allowed for j in deps):
        bad=[j for j in deps if r['checks'][j]['state'] not in allowed]
        return mark(r,k,'Review' if k in a else 'Unavailable','Blocked by '+', '.join(bad)+'.',deps)
    try:x=fn(*(a[j][0] for j in deps))
    except ZeroDivisionError:return mark(r,k,'Unavailable','Zero denominator.',deps)
    if not math.isfinite(x) or (k in a and not math.isclose(x,a[k][0],rel_tol=1e-12,abs_tol=1e-10)):
        return mark(r,k,'Failed','Independent calculation differs.',deps)
    a.setdefault(k,[x,why,[]])
    mark(r,k,'Calculated',why,deps)

def universal(db):
    summary=Counter()
    tests=Counter()
    for t,c in db.items():
        def reconcile(name,items,diff,tol=1e6):
            if not all(k in r['checks'] and r['checks'][k]['state'] in allowed for r,k in items):return
            tests[name]+=1
            if abs(diff)>tol:
                for r,k in items:hold(r,k,name+' differs beyond tolerance. Inspect the filing.')
        for freq in ('Q','FY'):
            for r in c[freq]:
                a=r['values']
                v=lambda k:a.get(k,[0])[0]
                r['checks']={}
                for k in [*tags,*(j for j in a if j.startswith('_'))]:evidence(t,c,r,k)
                assess(t,r,calculate,mark,allowed)
                from recovery import recover
                recover(t,c,r,calculate,allowed)
                if G not in a and t in ('GOOGL','AMZN','META','QCOM','KLAC') and '_cost'in a:
                    calculate(r,G,[R,'_cost'],lambda x,y:x-y,'Revenue − cost of revenue')
                elif '_cost' in a:
                    reconcile('Gross profit',[(r,k) for k in (G,R,'_cost')],v(R)-v('_cost')-v(G))
                if O not in a and t=='KLAC' and all(k in a for k in ('_pretax','_interest','_other','_rd','_sga')):
                    # KLA FY24 and FY25 face statements show a dash in the FY22 and FY23 comparative columns. The footnote impairments are not separate expenses.
                    loss=['_impair'] if r['end'] not in ('2022-06-30','2023-06-30') and '_impair'in a and (freq=='Q' or 'GoodwillAndIntangible' in a['_impair'][1]) else []
                    gain=['_debtGain'] if '_debtGain'in a else []
                    deps=[G,'_rd','_sga']+loss+['_pretax','_interest','_other']+gain
                    calculate(r,O,deps,lambda x,y,z,*rest:x-y-z-(rest[0] if loss else 0),
                              'Gross profit − R&D − selling, general and administrative costs − applicable impairment. Cross-check from pretax income, interest, other income and debt extinguishment.')
                    if O in a:
                        reconcile('Operating income bridge',[(r,O)],v(O)-v('_pretax')-v('_interest')+v('_other')+v('_debtGain'),0)
                if '_op'in a:
                    start=G if t=='MRVL' else R
                    reconcile('Operating expenses',[(r,k) for k in (start,'_op',O)],v(start)-v('_op')-v(O))
                reconcile('Balance sheet totals',[(r,'Assets'),(r,'_total')],v('Assets')-v('_total'))
                eq='_allEquity' if '_allEquity'in a else 'Equity'
                reconcile('Liabilities plus equity',[(r,k) for k in ('Assets','_liab',eq)],v('Assets')-v('_liab')-v(eq))
                for k in ('Current assets','Cash'):
                    if v(k)>v('Assets')>0:hold(r,k,'Amount exceeds total assets.')
                if v('Diluted shares') and 'Diluted EPS' in a and N in a:
                    reconcile('EPS basis',[(r,k) for k in ('Diluted EPS','Diluted shares',N)],v('Diluted EPS')-v(N)/v('Diluted shares'),max(.02,abs(v('Diluted EPS'))*.1))
            for r,p in zip(c[freq],c[freq][1:]):
                if '_movement'in r['values'] and all('_cashTotal'in z['values'] for z in (r,p)):
                    diff=r['values']['_cashTotal'][0]-p['values']['_cashTotal'][0]-r['values']['_movement'][0]
                    reconcile('Cash roll-forward',[(r,'_cashTotal'),(p,'_cashTotal'),(r,'_movement')],diff)
                    if abs(diff)>1e6:hold(r,'Cash','Cash roll-forward needs review. Compare restricted cash.')
        for y in c['FY']:
            q=[r for r in c['Q'] if y['start']<=r['start'] and r['end']<=y['end']]
            if len(q)==4:
                for k in (R,G,O,N,C,'CapEx'):
                    if all(k in r['values'] for r in q+[y]):
                        reconcile('Four quarters vs year',[(r,k) for r in q+[y]],y['values'][k][0]-sum(r['values'][k][0] for r in q))
        for r in c['Q']+c['FY']:
            a=r['values'];b=r.get('release',{})
            for k,h in list(r['checks'].items()):
                for j in h['inputs']:
                    if r['checks'][j]['state'] not in allowed:hold(r,k,'Blocked by '+j+'.')
            cashdeps=[C,'CapEx']+([LEASE] if t=='META' and LEASE in a else [])
            if r['issues'] or F not in a:
                mark(r,F,'Review',' · '.join(r['issues']) or 'Check cash flow inputs.',cashdeps)
            else:
                calculate(r,F,cashdeps,lambda x,y,*lease:x-y+r.get('plus',0)-(lease[0] if lease else b.get('principal',0))-b.get('deduction',0),a[F][1])
                if r['checks'][F]['state']=='Calculated' and b.get('reported')==a[F][0] and b.get('url','').startswith('https://'):
                    mark(r,F,MATCH,a[F][1]+'. Matches the company release.',cashdeps)
                    tests['Reported FCF comparisons']+=1
            calculate(r,NET,[DEBT,'Cash'],lambda x,y:x-y,'Total debt − cash and equivalents. Negative means net cash. Marketable securities excluded.')
            for k,(x,y) in ratios.items():
                pct=k.endswith('%')
                calculate(r,k,[x,y],lambda m,n:m*(100 if pct else 1)/n,x+' ÷ '+y+(' × 100' if pct else ''))
            sample=r.get('sample',{})
            for k,(published,tolerance) in sample.get('checks',{}).items():
                if k not in a or r['checks'][k]['state'] not in allowed:continue
                tests['Additional earnings exhibit comparisons']+=1
                item=r['checks'][k]
                item['exhibit']=sample['url']
                if abs(a[k][0]-published)>tolerance+1e-8:
                    hold(r,k,'Earnings exhibit comparison differs beyond rounding.')
                else:
                    item['reason']+=' Matches the earnings exhibit at published precision.'
                    if item['state']=='Calculated':item['state']=MATCH
            for k,h in r['checks'].items():
                for j in h['inputs']:
                    if r['checks'][j]['state'] not in allowed:hold(r,k,'Blocked by '+j+'.')
            r['eligible']={k:a[k][0] for k in metrics if r['checks'][k]['state'] in allowed}
            summary.update(r['checks'][k]['state'] for k in metrics)
    return dict(metrics=metrics,counts=dict(summary),tests=dict(tests))
