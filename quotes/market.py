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
if __name__=='__main__':
    print('ECB',rate())
    files=minute_files()
    for f in [n for n in files if n[26:31] in ('16_35','16_36','14_00','14_01')][:4] or files[:4]:
        try:
            rows=trades(f)
            print(f,len(rows),str(rows[:1])[:900])
        except Exception as e: print(f,type(e).__name__)
