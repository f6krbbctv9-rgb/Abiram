"""Public, delayed, non-commercial Xetra data. Never retain signed URLs."""
from urllib.request import urlopen
import json,gzip,re,time
from pathlib import Path
from datetime import datetime,timezone,timedelta
from xml.etree import ElementTree as ET
ROOT='https://mfs.deutsche-boerse.com/api/'
FX='https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml'
listing=json.loads(Path('xetra.json').read_text())
def fetch(url):
    with urlopen(url,timeout=12) as res:return res.read(12000000)
def minute_files():
    files=json.loads(fetch(ROOT+'DETR-posttrade'))['CurrentFiles']
    return sorted((f for f in files if re.fullmatch(r'DETR-posttrade-\d{4}-\d\d-\d\dT\d\d_\d\d.json.gz',f)),reverse=True)
def trades(f):
    b=gzip.decompress(fetch(ROOT+'download/'+f)).decode('utf-8-sig')
    if b.startswith('['):return json.loads(b)
    return [json.loads(line) for line in b.splitlines() if line.strip()]
def rate():
    doc=ET.fromstring(fetch(FX))
    day=doc.find('.//{*}Cube[@time]')
    return dict(day=day.attrib['time'],usd=float(day.find('{*}Cube[@currency="USD"]').attrib['rate']))
from zoneinfo import ZoneInfo
from math import isfinite
by_isin={v[1]:k for k,v in listing.items()}
def valid(n):return type(n) in (int,float) and isfinite(n) and n>0
def utc(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def select(rows,now,prices,blocked):
    for r in rows:
        t=by_isin.get(r.get('instrumentIdentificationCode'))
        if not t or t in blocked:continue
        flags=str(r.get('flags',''))
        if 'CANC' in flags or 'AMND' in flags:
            prices.pop(t,None);blocked.add(t);continue
        if r.get('priceCurrency')!='EUR' or r.get('priceNotation')!='MONE' or r.get('venueOfExecution') not in ('XETA','XETB') or r.get('tradingSystem')!='CLOB':continue
        if not valid(r.get('price')) or not valid(r.get('quantity')) or flags.strip() not in ('','ALGO','None'):continue
        stamp=r.get('tradingDateAndTime','')
        if not stamp.endswith('Z'):continue
        try:d=utc(stamp)
        except ValueError:continue
        if not timedelta(minutes=15)<=now-d<timedelta(days=5):continue
        old=prices.get(t)
        if old and utc(old['time'])==d and r['price']!=old['eur'] and stamp==old['time']:
            prices.pop(t);blocked.add(t);continue
        if not old or stamp>old['time']:
            prices[t]=dict(time=stamp,eur=r['price'],venue=r['venueOfExecution'],isin=listing[t][1])
def update(prior=None):
    now=datetime.now(timezone.utc)
    past=prior or {};quotes={};blocked=set();fx=None
    for t,p in past.get('prices',{}).items():
        if t in listing and p.get('isin')==listing[t][1] and valid(p.get('eur')) and p.get('venue') in ('XETA','XETB') and timedelta(minutes=15)<=now-utc(p['time']):quotes[t]=p
    try:fx=rate()
    except Exception as e:
        print('ECB unavailable',type(e).__name__);fx=past.get('fx')
    def usable(x):
        return x and valid(x.get('usd')) and datetime.fromisoformat(x['day']).date()<=now.date()
    last=past.get('fx')
    if usable(last) and (not usable(fx) or fx['day']<last['day']):fx=last
    if not usable(fx):fx=None
    count=0;failed=False;fx_failed=fx is None or fx is last or (now.date()-datetime.fromisoformat(fx["day"]).date()).days>5
    try:
        # Check recent files first, then include the closing auction for thin listings.
        files=minute_files()
        if not files:raise ValueError('Empty Xetra directory')
        berlin=ZoneInfo('Europe/Berlin')
        recent=[];closing=[];earlier=[];opening=[];sample=[]
        for f in files:
            minute=datetime.strptime(f[15:31],'%Y-%m-%dT%H_%M').replace(tzinfo=timezone.utc)
            local=minute.astimezone(berlin)
            if 8<=local.hour<22 and now-minute<timedelta(hours=2):recent.append(f)
            if local.hour==17 and local.minute in (35,36,37):closing.append(f)
            if local.hour==17 and local.minute in (29,28,27,26,25,24,23,22):earlier.append(f)
            if local.hour==9 and local.minute<=5 or local.hour==13 and 0<=local.minute<=5:opening.append(f)
            # Vary historical minutes across runs for infrequently traded shares.
            if 9<=local.hour<=16 and local.minute%10==now.hour%10:sample.append(f)
        # Keep requests below 30/min. Sample auction minutes before a longer
        # backfill. Never discard newer verified trades on sparse instruments.
        offhours=now.astimezone(berlin).hour not in range(8,22)
        plan=list(dict.fromkeys(recent[:3]+closing[:3]+recent[3:6 if offhours else 18]+earlier[:8]+opening[:12]+sample[:48]+closing[3:]+opening[12:]))
        # Do not keep downloading full historical windows after the session.
        # Rotate a small batch while a symbol still lacks a qualifying trade.
        if offhours and quotes:
            plan=list(dict.fromkeys(recent[:2]+closing[:3]+sample[1::6][:8]))
        for f in plan:
            if f not in recent and f not in closing and len(quotes)==len(listing) and all(utc(p['time']).strftime('%Y-%m-%dT%H_%M')>=f[15:31] for p in quotes.values()):
                continue
            if (f in sample or f in opening) and len(quotes)==len(listing) and f not in recent and all(p['time'][:10]>=f[15:25] for p in quotes.values()):
                continue
            try:
                rows=trades(f)
                select(rows,now,quotes,blocked)
                count+=1
                if len(quotes)==len(listing) and all(now-utc(p['time'])<timedelta(hours=1) for p in quotes.values()) and f in recent:break
            except Exception as e:
                failed=True
                code=getattr(e,'code',None)
                print('Skipped',f,code or type(e).__name__)
                if code==429:break
            time.sleep(2.1)
    except Exception as e:
        failed=True; print('Feed unavailable',type(e).__name__)
    fresh=sum(now-utc(p['time'])<timedelta(hours=2) for p in quotes.values())
    print('Xetra files',count,'quotes',len(quotes),'within 2h',fresh,'missing',sorted(set(listing)-set(quotes)),'ECB',fx)
    if not past.get('prices') and len(quotes)<len(listing) and prior is None:
        raise RuntimeError('No previous prices and incomplete market. Previous publication retained.')
    if failed and not count:
        raise RuntimeError('Xetra retrieval failed. Previous publication retained.')
    if fx is None:raise RuntimeError('No valid ECB rate. Previous publication retained.')
    state='Partial retrieval' if failed else 'No files sampled' if not count else 'Files checked'
    if failed or not count or fx_failed or len(quotes)!=len(listing):
        print('::warning::',state,'ECB fallback',fx_failed,'missing quotes',len(listing)-len(quotes))
    return dict(asof=now.isoformat(),prices=quotes,fx=fx,files=count,listing=listing,
                status=state,fxFallback=fx_failed,missing=sorted(set(listing)-set(quotes)))
if __name__=='__main__':
    m=update()
    if not m['files'] or not m['fx']:raise SystemExit('Check feed availability')
