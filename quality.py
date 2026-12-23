from evidence import check
import math
# Only source filings predating each split need conversion. Later comparative
# disclosures already restate the share base. Never apply a factor by period alone.
splits={
 'NVDA':('2024-06-07',10,'1045810/000104581025000023/nvda-20250126.htm'),
 'LRCX':('2024-10-02',10,'707549/000070754924000123/lrcx_exx31xcertificatexofx.htm'),
 'KLAC':('2026-06-11',10,'319201/000031920126000027/klac-20260630.htm'),
 'CRWD':('2026-07-01',4,'1535527/000153552726000038/crwd-20261031.htm'),
 'NOW':('2025-12-17',5,'1373715/000137371526000007/now-20251231.htm'),
 'PANW':('2024-12-12',2,'1327567/000132756726000023/panw-20260731.htm')}
def normalize(t,r):
    a=r['values']
    if t not in splits:return
    day,n,url=splits[t]
    for k in ('Diluted EPS','Diluted shares'):
        if k not in a:continue
        v,tag,parts=a[k]
        if parts[0][1]>=day:continue
        r.setdefault('split',{'day':day,'factor':n,'url':'https://www.sec.gov/Archives/edgar/data/'+url,'original':{}})['original'][k]=v
        a[k]=[round(v/n,7) if k=='Diluted EPS' else v*n,tag+(' ÷ ' if k=='Diluted EPS' else ' × ')+str(n),parts]
def quality(t,c):
    for f in ('Q','FY'):
        for r in c[f]:
            from quarters import apply_pair
            apply_pair(t,r)
            normalize(t,r)
            a=r['values'];b=r.get('release',{})
            oc=a['Operating cash flow'][0];cap=a['CapEx'][0]
            r['definition']={'NVDA':'Equipment and intangible purchases','PANW':'Property, equipment and other assets','LRCX':'Capital expenditures and intangible assets','QCOM':'Capital expenditures','AMZN':'Gross property and equipment purchases'}.get(t,'Property and equipment cash expenditure')
            r['filingBridge']={'ocf':oc,'cap':cap}
            notes=[];issues=[]
            if r.get('fallback'):issues.append('Release only')
            if t=='META':
                if r.get('sample',{}).get('cash'):
                    b=r['release']=r['sample']['cash']
                r['definition']='Property and equipment purchases plus finance lease principal'
                if '_leasePrincipal' not in a:
                    issues.append('Missing lease payments')
                else:
                    principal=a['_leasePrincipal'][0]
                    r['principal']=principal
                    if principal<0 or b.get('principal',principal)!=principal:issues.append('Lease conflict')
                    if 'reported' in b and oc-cap-principal!=b['reported']:
                        notes.append('Cumulative inputs produce FCF of '+str((oc-cap-principal)/1e6)+'m USD. Direct release differs. Both held for review.')
            if t=='NVDA' and b:
                for k,short in [('Operating cash flow','ocf'),('CapEx','cap')]:
                    delta=b[short]-a[k][0]
                    if delta:
                        notes.append(f'{k} differs from cumulative subtraction by {delta/1e6:+g}m USD. Direct release used. Cause unconfirmed.')
                        issues.append('Quarterly difference')
                        a[k]=[b[short],'Direct quarter from release. Cumulative inputs shown below.',a[k][2]]
                if 'eps'in b:
                    for k,key in [('Diluted EPS','eps'),('Diluted shares','shares')]:
                        a[k]=[b[key],'Direct fourth quarter from earnings release',[]]
            oc=a['Operating cash flow'][0];cap=a['CapEx'][0]
            base=oc-cap
            r['base']=base
            cash=base
            formula='Operating cash flow − cash expenditure'
            if t=='NVDA':
                if b:
                    cash-=b['principal'];formula+=' − asset principal payments'
                else:issues.append('Missing principal disclosure')
            if t=='META' and 'principal' in r:
                cash-=r['principal'];formula+=' − finance lease principal'
            if t=='AMZN':
                proceeds=sorted(r.get('proceeds',[]))
                if r.get('fallback') and 'proceeds'in b:
                    r['plus']=b['proceeds'];cash+=b['proceeds'];formula+=' + proceeds and incentives'
                elif len(proceeds)==len(a['CapEx'][2]):
                    plus=int(proceeds[0][1]-(proceeds[1][1] if len(proceeds)>1 else 0))
                    cash+=plus;r['plus']=plus;formula+=' + proceeds and incentives'
                    if b.get('proceeds',plus)!=plus:issues.append('Proceeds conflict')
                else:issues.append('Missing proceeds')
            if t=='FTNT' and b.get('deduction'):
                cash-=b['deduction'];formula+=' − settlement / IP proceeds'
            if t=='FTNT' and not b:issues.append('Check exclusions')
            if 'reported' in b and cash!=b['reported']:issues.append('Reported FCF conflict')
            if 'ocf'in b and (oc!=b['ocf'] or cap!=b['cap']):issues.append('Input conflict')
            if cash<0:notes.append('Negative cash flow. Investigate the investment cycle and working capital.')
            if t in ('PANW','LRCX','NVDA'):notes.append('Combined spending line. The narrow equipment-only amount is unavailable.')
            r['notes']=notes;r['issues']=issues
            r['status']='Review' if issues else 'Reconciled' if 'reported' in b else 'Calculated'
            r['valuationCashFlow']=None
            if set(issues)-{'Quarterly difference','Release only'}:
                a.pop('Free cash flow',None);a.pop('FCF margin %',None)
            else:
                refs=a['Operating cash flow'][2]+a['CapEx'][2]
                a['Free cash flow']=[cash,formula,refs]
                a['FCF margin %']=[cash/a['Revenue'][0]*100,'Free cash flow ÷ revenue × 100',refs+a['Revenue'][2]]
    return c
def validate(db):
    n=0
    for t,c in db.items():
        check(len(c['Q'])==8 and len(c['FY'])==5,t+' period count')
        for f in ('Q','FY'):
            prev=None
            for r in c[f]:
                a=r['values'];why=t+' '+f+' '+r['end']
                if prev:
                    from datetime import date
                    check((date.fromisoformat(prev['start'])-date.fromisoformat(r['end'])).days==1,why+' gap')
                prev=r
                for k in ('Revenue','Operating cash flow','CapEx'):
                    v,tag,parts=a[k];links=r['links'][k]
                    check(len(links)==len(parts)>0 and all((x[1].startswith('https://www.sec.gov/') or (k=='CapEx' and r.get('fallback')==x[1] and x[1].startswith('https://'))) for x in links),why+' source')
                    check(parts[0][3]==r['end'],why+' wrong period')
                    if len(parts)==1:check(parts[0][2]==r['start'],why+' wrong start')
                    else:
                        from datetime import date
                        check(len(parts)==2 and parts[0][2]==parts[1][2] and (date.fromisoformat(r['start'])-date.fromisoformat(parts[1][3])).days==1,why+' subtraction period')
                    z=parts[0][-1]-sum(x[-1] for x in parts[1:])
                    if k=='Revenue':check(z==v and z>0,why+' revenue')
                    else:
                        short='cap' if k=='CapEx' else 'ocf'
                        check(z==r['filingBridge'][short],why+' raw cash inputs')
                        if z!=v:check('Quarterly difference' in r['issues'] and v==r['release'][short],why+' release')
                check(a['CapEx'][0]>=0,why+' CapEx sign')
                check(r['base']==a['Operating cash flow'][0]-a['CapEx'][0],why+' baseline')
                if 'Free cash flow'in a:
                    n+=1
                    cash=a['Free cash flow'][0];b=r.get('release',{})
                    check(cash==r['base']+r.get('plus',0)-r.get('principal',b.get('principal',0))-b.get('deduction',0),why+' FCF')
                    check(b.get('reported',cash)==cash,why+' company definition')
                    check(math.isclose(cash/a['Revenue'][0]*100,a['FCF margin %'][0]),why+' margin')
                if 'Diluted EPS'in a and 'Diluted shares'in a and 'Net income'in a:
                    eps=a['Diluted EPS'][0]
                    check(abs(eps-a['Net income'][0]/a['Diluted shares'][0])<=max(.02,abs(eps)*.1),why+' EPS basis')
                check(r['valuationCashFlow'] is None,why+' valuation gate')
        shares=sorted((r['end'],r['values']['Diluted shares'][0]) for r in c['Q']+c['FY'] if 'Diluted shares'in r['values'])
        for (_,x),(d,y) in zip(shares,shares[1:]):check(.65<y/x<1.6,t+' check split '+d)
        for year in c['FY']:
            q=[r for r in c['Q'] if year['start']<=r['end']<=year['end']]
            if len(q)==4:
                for k in ['cap','ocf']:
                    check(sum(r['filingBridge'][k] for r in q)==year['filingBridge'][k],t+' cumulative '+k)
                for k in ['Revenue','Operating income','Net income','Gross profit']:
                    if all(k in r['values'] for r in q+[year]):
                        check(abs(year['values'][k][0]-sum(x['values'][k][0] for x in q))<=1e6,t+' annual '+k)
    return n
