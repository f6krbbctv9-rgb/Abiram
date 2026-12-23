import os,csv,json,time,datetime as dt,urllib.request as web
from pathlib import Path
day=dt.date.fromisoformat
tags={
'Revenue':'RevenueFromContractWithCustomerExcludingAssessedTax Revenues SalesRevenueNet RevenueFromContractWithCustomerIncludingAssessedTax',
'Gross profit':'GrossProfit','Operating income':'OperatingIncomeLoss','Net income':'NetIncomeLoss ProfitLoss',
'Operating cash flow':'NetCashProvidedByUsedInOperatingActivities',
'CapEx':'PaymentsToAcquirePropertyPlantAndEquipment',
'Diluted EPS':'EarningsPerShareDiluted','Diluted shares':'WeightedAverageNumberOfDilutedSharesOutstanding',
'Cash':'CashAndCashEquivalentsAtCarryingValue','Assets':'Assets','Equity':'StockholdersEquity',
'Current assets':'AssetsCurrent','Current liabilities':'LiabilitiesCurrent'}
def extract(data,cik,t):
    tags=dict(globals()['tags'])
    if t in ['NVDA','QCOM','AMZN','PANW','LRCX','FTNT']:
        tags['CapEx']='PaymentsToAcquireProductiveAssets'
        if t=='FTNT': tags['CapEx']+=' PaymentsToAcquirePropertyPlantAndEquipment'

    if t in ('AVGO','QCOM'):tags['Equity']='StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest'
    if t=='INTC':tags['Cash']+=' CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents'
    tags.update({'_cost':'CostOfRevenue CostOfGoodsAndServicesSold','_liab':'Liabilities','_total':'LiabilitiesAndStockholdersEquity','_allEquity':'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest','_op':'CostsAndExpenses','_cashTotal':'CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents','_movement':'CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsPeriodIncreaseDecreaseIncludingExchangeRateEffect'})
    if t=='KLAC':
        tags.update({'_pretax':'IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest','_other':'OtherNonoperatingIncomeExpense','_interest':'InterestExpenseNonoperating','_debtGain':'GainsLossesOnExtinguishmentOfDebt','_rd':'ResearchAndDevelopmentExpense','_sga':'SellingGeneralAndAdministrativeExpense','_impair':'GoodwillAndIntangibleAssetImpairment AssetImpairmentCharges'})
    if int(data['cik'])!=int(cik):raise ValueError('Issuer mismatch')
    instant={'Cash','Assets','Equity','Current assets','Current liabilities','_liab','_total','_allEquity','_cashTotal'}
    from debt import columns,LEASE
    tags.update(columns(t))
    instant.update(columns(t))
    if t=='META':tags[LEASE]='FinanceLeasePrincipalPayments'
    facts=data['facts']['us-gaap']
    from debt import unexpected
    other_debt=unexpected(t,facts)
    index={}
    for i,(name,choices) in enumerate(tags.items()):
        index[name]={}
        for tag in choices.split():
            for x in facts.get(tag,{}).get('units',{}).get(['USD/shares','shares'][i-6] if i in (6,7) else 'USD',[]):
                if x['form'].rstrip('/A') not in ('10-K','10-Q') or x['filed']>str(dt.date.today()):continue
                end=x['end']; start=x.get('start','')
                if t=='FTNT' and name=='CapEx':
                    if (start<'2026-01-01') != (tag=='PaymentsToAcquireProductiveAssets'):continue
                if name=='Cash' and tag.startswith('CashCash') and end not in ('2021-12-25','2022-12-31','2023-12-30','2024-12-28','2025-03-29'):continue
                if bool(start)==(name in instant):continue
                key=(end,start)
                old=index[name].get(key)
                if not old or x['filed']>old['filed']:index[name][key]=dict(x,tag=tag)
    def span(e,s):return (day(e)-day(s)).days+1
    periods={}
    for e,s in index['Revenue']:
        days=span(e,s)
        if 75<=days<=105:periods['Q',e]=s
        if 350<=days<=380:periods['FY',e]=s
    def prior(e,s):
        return next((d for d,b in index['Revenue'] if b==s and 75<=span(e,d)<=105),None)
    for (p,e),s in list(periods.items()):
        if p=='FY' and prior(e,s):periods.setdefault(('Q',e),str(day(prior(e,s))+dt.timedelta(days=1)))
    def row(p,e):
        s=periods[p,e]; out={}
        for i,(name,idx) in enumerate(index.items()):
            x=idx.get((e,s if name not in instant else ''))
            parts=[x] if x else []
            if not x and p=='Q' and name not in instant and i not in (6,7):
                d=str(day(s)-dt.timedelta(days=1))
                for end,b in idx:
                    if end==e and (d,b) in idx and 150<=span(e,b)<=380 and idx[e,b]['tag']==idx[d,b]['tag']:
                        parts=[idx[e,b],idx[d,b]];break
            if parts:
                v=parts[0]['val']-(parts[1]['val'] if len(parts)>1 else 0)
                out[name]=[v, ' − '.join(a['tag'] for a in parts),[[a['accn'],a['filed'],a.get('start',''),a['end'],a['val']] for a in parts]]
        # Debt components must come from the same statement vintage.
        if 'Assets' in out:
            acc=out['Assets'][2][0][0]
            for k in columns(t):
                if k in out and out[k][2][0][0]!=acc:del out[k]
        def calc(name,a,b,op='÷'):
            if a in out and b in out:
                x,y=out[a][0],out[b][0]
                if op=='÷' and not y:return
                out[name]=[x-y if op=='−' else x/y*(100 if '%' in name else 1),a+' '+op+' '+b,out[a][2]+out[b][2]]
        calc('Free cash flow','Operating cash flow','CapEx','−')
        for k,m in [('Gross profit','Gross'),('Operating income','Operating'),('Net income','Net'),('Free cash flow','FCF')]:calc(m+' margin %',k,'Revenue')
        calc('Current ratio','Current assets','Current liabilities')
        assert out['Revenue'][0]>0
        result=dict(start=s,end=e,values=out)
        if 'Assets' in out:
            other=sorted(k for accession,end,k in other_debt if accession==acc and end==e)
            if other:result['unmappedDebt']=other
        return result
    return {p:[row(p,e) for e in sorted((e for typ,e in periods if typ==p),reverse=True)[:n]] for p,n in [('FY',5),('Q',8)]}
