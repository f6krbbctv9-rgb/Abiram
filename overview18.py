"""Supplemental FY evidence, separate from the valuation inputs."""
from datetime import date
from quality import normalize
from base import tags

def collect(t, data, rows):
    facts = data['facts']['us-gaap']
    latest, oldest = rows['FY'][0], rows['FY'][-1]
    result = {'end': latest['end'], 'facts': {}}
    def pick(label, names, unit='USD', annual=False):
        candidates = []
        for name in names.split():
            for x in facts.get(name, {}).get('units', {}).get(unit, []):
                if x['form'] not in ('10-K', '10-K/A') or not x.get('start') or x['filed'] > str(date.today()):
                    continue
                if annual:
                    if (x['start'], x['end']) != (latest['start'],latest['end']):continue
                    if x['accn'] != latest['values']['Revenue'][2][0][0]:continue
                else:
                    if (date.fromisoformat(oldest['start'])-date.fromisoformat(x['end'])).days != 1:continue
                    if not 350 <= (date.fromisoformat(x['end'])-date.fromisoformat(x['start'])).days+1 <= 380:continue
                candidates.append((x['filed'], x['accn'], name, x))
        if not candidates:return
        filed, acc, tag, x = max(candidates,key=lambda y:y[:2])
        if len({r['val'] for d,a,_,r in candidates if a==acc})!=1:return
        if not annual and result.get('start',x['start'])!=x['start']:return
        if not annual:result.update(start=x['start'],base=x['end'])
        result['facts'][label]=[x['val'],tag,[[acc,filed,x['start'],x['end'],x['val']]]]
    pick('tax','IncomeTaxExpenseBenefit',annual=True)
    pick('before','IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments',annual=True)
    for k,u in [('Revenue','USD'),('Diluted EPS','USD/shares'),('Diluted shares','shares'),('Operating cash flow','USD')]:
        pick(k,tags[k],u)
    if t not in ('AMZN','NVDA','FTNT'):
        pick('CapEx','PaymentsToAcquireProductiveAssets' if t in ('QCOM','PANW','LRCX') else tags['CapEx'])
    if t=='META':pick('principal','FinanceLeasePrincipalPayments')
    tmp={'values':result['facts']}
    normalize(t,tmp)
    # Earlier filings may precede additional stock splits outside the five displayed years.
    for symbol,day,factor in [('GOOGL','2022-07-18',20),('AMZN','2022-06-06',20),('AVGO','2024-07-15',10),('NVDA','2021-07-20',4),('PANW','2022-09-14',3)]:
        if symbol==t:
            for k in ('Diluted EPS','Diluted shares'):
                v=result['facts'].get(k)
                if v and v[2][0][1]<day:
                    v[0]*=factor if k=='Diluted shares' else 1/factor
                    v[1]+=' · split '+str(factor)
    return result
