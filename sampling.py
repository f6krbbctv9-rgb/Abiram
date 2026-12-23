"""Reconcile selected calculations against separately issued earnings exhibits."""
from releases import sec_release,tables
from evidence import download
from datetime import date
import random

def parse_sample(t,f,r,src,raw):
    d=tables(raw)
    j=2 if f=='FY' else 0
    def line(k,i=j):return round(d[k][0][i]*1000000)
    a=r['values']
    if t=='META':
        if line('total revenue')!=a['Revenue'][0]:return
        o=line('net cash provided by operating activities')
        c=-line('purchases of property and equipment')
        p=-line('principal payments on finance leases')
        z=line('free cash flow')
        if o-c-p!=z or min(c,p)<0:return
        return dict(url=src,checks={'Operating margin %':[d['operating margin'][0][j],.5]},
                    cash=dict(ocf=o,cap=c,principal=p,reported=z,url=src))
    if t=='NVDA' and f=='Q':
        if line('revenue')!=a['Revenue'][0]:return
        return dict(url=src,checks={'Gross margin %':[d['gross margin'][0][0],.05]})
    if t in ('AAPL','MSFT'):
        if line('total net sales' if t=='AAPL' else 'total revenue')!=a['Revenue'][0]:return
        return dict(url=src,checks={'Gross profit':[line('gross margin'),0]})

def sample(t,c,rr,rows,past):
    if t not in ('META','NVDA','AAPL','MSFT'):return
    fresh=[]
    for f in ('Q','FY'):
        if t=='NVDA' and f=='FY':continue
        for i,r in enumerate(rows[f]):
            old=past.get((f,r['end']),{})
            if old.get('sample') and old['values']==r['values']:
                r['sample']=old['sample']
                fresh.append((f,r))
                continue
            if i>0 and old:continue
            try:
                for url,raw in sec_release(t,c,rr,r['end']):
                    try:result=parse_sample(t,f,r,url,raw)
                    except (IndexError,KeyError,ValueError):continue
                    if result:
                        r['sample']=result
                        break
            except (OSError,ValueError):continue
    if fresh:
        f,r=random.Random(t+date.today().isoformat()).choice(fresh)
        url=r['sample']['url']
        if not url.startswith('https://www.sec.gov/Archives/edgar/data/'+str(c)+'/'):raise ValueError('Invalid sample source')
        raw=download(url,t+'-spot-'+r['end']+'.ex',True)
        if raw and parse_sample(t,f,r,url,raw)!=r['sample']:raise ValueError('Changed exhibit for '+t+' '+r['end'])
