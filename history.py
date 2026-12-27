"""Public Pages snapshots are comparison data only, never source facts."""
from pathlib import Path
from urllib.request import urlopen
import json,gzip,math
from checks import metrics
from datetime import date

def previous(online,comparison=False):
    from quotes.market import listing

    if online:
        try:
            with urlopen('https://f6krbbctv9-rgb.github.io/Abiram/data.json',timeout=15) as f:
                obj=json.loads(f.read(16000000))
                if comparison and set(listing)<set(obj['stocks']):
                    obj['stocks']={t:obj['stocks'][t] for t in listing}
                    obj['trend']=[]
                if set(obj['stocks'])==set(listing) and date.fromisoformat(obj['date'])<=date.today():
                    return obj,'Previous Pages build'
        except (ValueError,TypeError,KeyError,OSError):pass
        try:
            obj=json.loads(Path('public/data.json').read_text(encoding='utf8'))
            if set(obj['stocks'])==set(listing):return obj,'Previous local build'
        except (ValueError,TypeError,KeyError,OSError):pass
    with gzip.open('baseline.json.gz') as f:return json.load(f),'V1.1 reference snapshot'

def compare(result,prior,label):
    changes=[]
    for t,c in result['stocks'].items():
        for freq in ['Q','FY']:
            old={r['end']:r for r in prior['stocks'][t][freq]}
            for r in c[freq]:
                p=old.get(r['end'])
                if p is None:continue
                for k in metrics:
                    a=p['values'].get(k,[None])[0]
                    b=r['values'].get(k,[None])[0]
                    before=p.get('checks',{}).get(k,{}).get('state')
                    after=r['checks'][k]['state']
                    if a is not None and not (isinstance(a,(float,int)) and math.isfinite(a)):continue
                    kind='New metric' if k not in prior.get('metrics',metrics[:19]) and b is not None else 'Recovered' if a is None and b is not None else 'Removed' if b is None and a is not None else 'Revised' if a!=b else 'Status' if before and before!=after else ''
                    if kind:changes.append([t,freq,r['end'],k,a,b,kind,before,after])
    result['comparison']=dict(source=label,date=str(date.fromisoformat(prior['date'])),changes=changes)
    trend=[]
    for day,n,m in prior.get('trend',[])[-30:]:
        if isinstance(n,int) and isinstance(m,int) and date.fromisoformat(day)<date.fromisoformat(result['date']):trend.append([day,n,m])
    cnt=result['counts']
    result['trend']=trend[-29:]+[[result['date'],cnt.get('Verified',0)+cnt.get('Calculated',0)+cnt.get('Calculated & Reconciled',0),sum(cnt.values())]]
