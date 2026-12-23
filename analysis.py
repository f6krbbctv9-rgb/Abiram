"""Period-aware analytics. Only eligible core figures can be inputs."""
import math

def enrich(stocks):
    for ticker,company in stocks.items():
        for freq in ('FY','Q'):
            series=company[freq]
            for i,r in enumerate(series):
                result=r['analysis']={}
                def add(k,formula,refs,fn,guard=None):
                    # Only compute where the specified lookback is present.
                    record=result[k]=dict(formula=formula,refs=[list(z) for z in refs],value=None)
                    args=[]
                    for offset,name in refs:
                        if i+offset>=len(series):
                            record['why']='Earlier period outside the available history.'
                            return
                        row=series[i+offset]
                        if name not in row['eligible']:
                            record['why']=name+' excluded for '+row['end']+'.'
                            return
                        args.append(row['eligible'][name])
                    if guard:
                        reason=guard(*args)
                        if reason:
                            record['why']=reason
                            return
                    try:v=fn(*args)
                    except ZeroDivisionError:
                        record['why']='Zero denominator.'
                        return
                    if not math.isfinite(v):raise ValueError(ticker+' invalid '+k)
                    record['value']=v
                def frac(k,a,b,pct=False):
                    factor=100 if pct else 1
                    add(k,a+' ÷ '+b+(' × 100' if pct else ''),[(0,a),(0,b)],lambda x,y:x*factor/y,
                        lambda x,y: 'Positive '+b.lower()+' required.' if y<=0 else None)
                add('Working capital','Current assets − current liabilities',[(0,'Current assets'),(0,'Current liabilities')],lambda x,y:x-y)
                frac('Equity ratio %','Equity','Assets',True)
                frac('FCF / net income %','Free cash flow','Net income',True)
                frac('OCF / net income %','Operating cash flow','Net income',True)
                frac('CapEx / revenue %','CapEx','Revenue',True)
                frac('OCF / CapEx','Operating cash flow','CapEx')
                frac('FCF per share','Free cash flow','Diluted shares')
                frac('Revenue per share','Revenue','Diluted shares')
                if freq=='FY':
                    for k,b in [('ROA %','Assets'),('ROE %','Equity')]:
                        add(k,'Net income ÷ average opening and closing '+b.lower()+' × 100',[(0,'Net income'),(1,b),(0,b)],lambda n,x,y:200*n/(x+y),
                            lambda n,x,y:'Both balances must be positive.' if min(x,y)<=0 else ('Equity includes noncontrolling interests.' if b=='Equity' and ticker in ('AVGO','QCOM') else None))
                    add('Revenue CAGR %','(Revenue ÷ revenue three fiscal years ago) raised to ⅓, minus one, × 100',[(0,'Revenue'),(3,'Revenue')],lambda x,y:((x/y)**(1/3)-1)*100)
                def change(x,y):
                    if x>0 and y<=0:return 'Turned positive'
                    if x<0 and y>=0:return 'Turned negative'
                    if y==0:return 'Zero base'
                    if y<0:return 'Loss narrowed' if x>y else 'Loss widened' if x<y else 'Unchanged'
                lag=1 if freq=='FY' else 4
                for name in ['Revenue','Operating income','Net income','Diluted EPS','Free cash flow','Diluted shares','CapEx','Operating cash flow']:
                    add(name+' YoY %','('+name+' ÷ same period last year − 1) × 100',[(0,name),(lag,name)],lambda x,y:(x/y-1)*100,change)
