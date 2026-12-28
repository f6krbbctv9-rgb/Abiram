"""Release gates shared by financial builds and price-only publications."""
import json, gzip, math
from datetime import date, timedelta
from pathlib import Path
from evidence import check

RULES = json.loads(Path('policy16.json').read_text())
FIELDS = ('Revenue','Operating income','Net income','Operating cash flow','CapEx',
          'Free cash flow','Diluted EPS','Diluted shares','Total debt','Net debt')
# SEC Form 8-K items that require human review of capital structure / comparability.
ITEMS = {'1.03','2.01','2.04','2.06','3.01','3.02','3.03','4.02','5.01','5.03'}

# Only these individual filings have been classified. Future filings need their own evidence.
EVENT_NOTES = {
 '0001193125-26-438017':'Meta issued mandatory convertible preferred securities. Check preference claims and dilution.',
 '0001193125-26-462340':'AMD issued shares for World Labs after the reporting date. Reconcile the acquisition and share count.',
 '0001104659-26-138474':'Marvell and Lumentum proposed a combination. Standalone cash flows exclude the transaction.',
 '0001104659-26-133339':'Proposed CrowdStrike and Zscaler combination. Review transaction terms and dilution.',
 '0001713683-26-000269':'Proposed CrowdStrike and Zscaler combination. Review the consideration for shareholders.'
}

def events(rr, since, cik):
    flags = set()
    links = []
    for form, day, items, acc in zip(rr['form'], rr['filingDate'], rr['items'],rr['accessionNumber'],strict=True):
        if day <= since: continue
        if (str(cik)=='796343' and form=='8-K/A' and acc=='0000796343-26-000175'
                and day=='2026-12-01' and items.strip()=='5.02'):
            continue  # CEO compensation terms only. No restatement of the model inputs.
        codes=set()
        if form in ('10-Q/A','10-K/A','8-K/A','S-4','S-4/A','425','SC 13E3'):
            codes.add(form)
        if form == '8-K':
            codes.update('8-K '+x.strip() for x in items.split(',') if x.strip() in ITEMS)
        if codes:
            flags.update(codes)
            links.append(dict(day=day,form=form,note=EVENT_NOTES.get(acc,''),
                url=f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace("-","")}/{acc}-index.htm'))
    return sorted(flags),links

def rollover(t,c,anchor,baseline):
    # A new annual filing, missing evidence or a different share basis stays blocked.
    docs=c['reports']
    if set(docs)!={'10-K','10-Q'}:return 'No complete filing evidence'
    k,q=docs['10-K'],docs['10-Q']
    if k['acc']!=RULES[t][3] or k['end']!=c['FY'][0]['end']:return 'Review annual filing'
    if q['acc']==RULES[t][4]:
        return 'Reviewed filing'
    if t in ('MRVL','INTC') or 'events17' not in c:return 'Review capital structure'
    if c['events17']:return 'Review '+', '.join(c['events17'])
    old=anchor['docs']
    if old['10-K']['acc']!=k['acc'] or old['10-Q']['acc']!=RULES[t][4]:return 'No matched review anchor'
    new=c['Q'][0]
    if not (new['end']==q['end']>max(old['10-Q']['end'],k['end']) and q['day']>old['10-Q']['day']):
        return 'Check fiscal period'
    original={r['end']:r for r in baseline['Q']}
    if max(original) not in [r['end'] for r in c['Q'][:4]]:return 'Review elapsed period'
    for f in ('Q','FY'):
        prior={r['end']:r for r in baseline[f]}
        for r in c[f]:
            if r['end'] in prior:
                if r['start']!=prior[r['end']]['start'] or any(r['eligible'].get(key)!=prior[r['end']]['eligible'].get(key) for key in FIELDS):
                    return 'Review changed comparative data'
            elif (f!='Q' or r['end']<=max(original) or r.get('split') or r.get('issues') or
                  r.get('fallback') or r.get('conflicts') or r.get('unmappedDebt') or
                  any(key not in r['eligible'] for key in FIELDS)):
                return 'Review changed basis or exclusions'
            elif any(r['values'][key][2][0][0]!=q['acc'] for key in ('Revenue','Diluted shares','Diluted EPS')) and r is new:
                return 'Review filing evidence'
    old=baseline['Q'][0]['eligible']; a=new['eligible']
    sh=c['extra'].get('Shares outstanding',[0])[0]
    ref=anchor['inputs'].get('Shares outstanding',[0])[0]
    if not (ref and .95<=sh/ref<=1.05 and .95<=a['Diluted shares']/old['Diluted shares']<=1.05):
        return 'Review share change'
    if any(key not in old for key in ('Total debt','Net debt','Free cash flow')) or not c['extra'].get('Stock compensation'):
        return 'Review financing or cash flow'
    if any(abs(a[key]-old[key])>0.1*old['Revenue'] for key in ('Total debt','Net debt')):
        return 'Review financing change'
    for key in ('Free cash flow','Operating income'):
        if abs(a[key]/a['Revenue']-old[key]/old['Revenue'])>.1:return 'Review margin change'
    if not .75<=a['Revenue']/old['Revenue']<=1.25 or new['definition']!=baseline['Q'][0]['definition']:
        return 'Review sales or cash definition'
    return 'Routine quarter'

def validate17(db):
    check(set(db)==set(RULES),'Valuation universe mismatch')
    for t,c in db.items():
        rows=c['Q'][:4]
        for r in c['Q']+c['FY']:
            a=r['eligible']
            for key in FIELDS:
                if key in a:
                    check(math.isfinite(a[key]) and a[key]==r['values'][key][0] and
                          r['checks'][key]['state'] in ('Verified','Calculated','Calculated & Reconciled'),t+' ineligible '+key)
            if 'Net debt' in a:check(a['Net debt']==a['Total debt']-a['Cash'],t+' net debt mismatch')
        for key in FIELDS[:6]:
            if key in c['ttm']:
                check(all(key in r['eligible'] for r in rows) and
                      c['ttm'][key]==sum(r['eligible'][key] for r in rows),t+' inconsistent TTM '+key)
        for key in ('Shares outstanding','Stock compensation'):
            if key not in c['extra']:continue
            val,refs=c['extra'][key]
            check(refs and math.isfinite(val) and val==sum(z[0]*(-1 if i==2 else 1) for i,z in enumerate(refs)),t+' '+key)
            docs=c['reports'];fy=c['FY'][0];last=docs['10-K' if rows[0]['end']==fy['end'] else '10-Q']
            if key=='Shares outstanding':
                check(val>0 and len(refs)==(2 if t=='META' else 1) and len({z[2] for z in refs})==1 and
                      all(rows[0]['end']<=z[2]<=last['day'] and z[4].startswith(last['url']+'#') for z in refs),t+' share evidence')
            else:
                required=[(fy['start'],fy['end'],docs['10-K']['url'])]
                if rows[0]['end']!=fy['end']:
                    required.extend([(str(date.fromisoformat(fy['end'])+timedelta(days=1)),rows[0]['end'],last['url']),
                                     (fy['start'],c['Q'][4]['end'],last['url'])])
                check(len(refs)==len(required) and all(z[1:3]==[s,e] and z[3]=='ShareBasedCompensation' and
                      z[4].startswith(url+'#') for z,(s,e,url) in zip(refs,required)),t+' SBC period')

# Preserve only the original reviewed statements for these known post-period events.
STANDALONE = {
    'META': ['8-K 3.03','8-K 5.03'], 'AMD': ['8-K 5.03','8-K/A'],
    'MRVL': ['425','S-4/A'], 'CRWD': ['425'], 'ZS': ['425']
}

def standalone(t,c):
    flags=c.get('events17')
    links=c.get('eventLinks17') or []
    if not flags or not links or STANDALONE.get(t)!=flags:return False
    # A Form 425 communication alone does not revise the historical statements.
    if flags==['425']:
        return all(e['form']=='425' and e['url'].startswith(
            f"https://www.sec.gov/Archives/edgar/data/{int(c['cik'])}/") for e in links)
    return any(e['note'] for e in links)

def certify(result,render):
    validate17(result['stocks'])
    with gzip.open('extra.json.gz') as f:anchors=json.load(f)
    with gzip.open('inputs.json.gz') as f:base=render(json.load(f),'2026-12-23')['stocks']
    for t,c in result['stocks'].items():
        status=rollover(t,c,anchors[t],base[t])
        if c.get('events17') and status=='Reviewed filing':
            known = standalone(t,c)
            status='Standalone' if known else 'Review '+', '.join(c['events17'])
        c['gate17']={'status':status,'reports':{k:v['acc'] for k,v in c['reports'].items()}}
        if status not in ('Reviewed filing','Routine quarter'):print('::warning::',t,status)
    result['release']='1.7.1'
