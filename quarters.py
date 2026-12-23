"""Conservative fourth-quarter per-share extraction from GAAP tables."""
from lxml import html
from releases import sec_release,number
import re
def parse_pair(t,r,src,raw,filing,acc):
    col=1 if t in ('GOOGL','AMZN') else 0
    scale=1000 if t in ('AAPL','LRCX','KLAC','ADI','CRWD','ZS') else 1000000
    eps=None
    for tr in html.fromstring(raw).xpath('//tr'):
        cells=[' '.join(x.text_content().split()) for x in tr.xpath('./td|./th') if x.text_content().strip() not in ('','$','%')]
        if len(cells)<max(3,col+2):continue
        label=cells[0].lower()
        if 'dilut' not in label or any(u in label for u in ('non-gaap','adjusted','guidance','range','continuing','discontinued','expected','impact','effect')):continue
        try:v=number(cells[1+col])
        except ValueError:continue
        if eps is None:
            if abs(v)<100 and ('share' in label or 'eps' in label or label=='diluted') and 'weighted' not in label:
                eps=v;first=cells[0]
            continue
        if v<100 or ('share' not in label and label!='diluted'):continue
        shares=round(v*scale)
        if abs(r['values']['Net income'][0]/shares-eps)>max(.02,abs(eps)*.05):continue
        return dict(eps=eps,shares=shares,url=src,acc=acc,date=filing,labels=[first,cells[0]],column=col+1)
def q4(t,c,rr,rows,past):
    for r in rows['Q']:
        if r['end'] not in {a['end'] for a in rows['FY']} or 'Diluted EPS' in r['values'] or t=='NVDA':continue
        old=past.get(('Q',r['end']),{})
        if 'pair' in old and old['values']==r['values']:
            r['pair']=old['pair'];continue
        for src,raw in sec_release(t,c,rr,r['end']):
            j=next(i for i,v in enumerate(rr['accessionNumber']) if '/'+v.replace('-','')+'/' in src)
            p=parse_pair(t,r,src,raw,rr['filingDate'][j],rr['accessionNumber'][j])
            if p:r['pair']=p;break
def apply_pair(t,r):
    p=r.get('pair')
    if not p:return
    for j,(k,key) in enumerate([('Diluted EPS','eps'),('Diluted shares','shares')]):
        if k in r['values'] or key not in p:continue
        r['values'][k]=[p[key],'GAAP earnings exhibit · '+p['labels'][j],[[p['acc'],p['date'],r['start'],r['end'],p[key]]]]
        r['links'][k]=[[0,p['url'],p['labels'][j]+' · numeric column '+str(p['column'])]]

def comparative(t,rows,past):
    # Alphabet printed the split-adjusted 2021 denominator in its FY22 exhibit.
    if t!='GOOGL':return
    for r in rows['FY']:
        if r['end']!='2021-12-31' or 'Diluted shares' in r['values']:continue
        ref=past.get(('FY',r['end']),{})
        if 'pair' in ref and ref['start']==r['start']:
            r['pair']=ref['pair'];continue
        from evidence import download,check
        from releases import tables
        url='https://www.sec.gov/Archives/edgar/data/1652044/000165204423000013/googexhibit991q42022.htm'
        acc='0001652044-23-000013'
        key='number of shares used in diluted earnings per share calculation'
        v=tables(download(url,acc+'.ex'))[key][0][2]
        check(v==13553,'GOOGL comparative shares')
        r['pair']=dict(shares=int(v*1e6),url=url,acc=acc,date='2023-02-02',labels=['',key],column=3)
