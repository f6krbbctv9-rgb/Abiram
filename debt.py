"""Issuer-specific carrying amounts. Never use asset securities, principal
maturity schedules, or total liabilities as a proxy for borrowing."""
DEBT='Total debt'
NET='Net debt'
LEASE='_leasePrincipal'
C='LongTermDebtCurrent'
L='LongTermDebtNoncurrent'
T='LongTermDebt'
D='DebtCurrent'
S='ShortTermBorrowings'
P='CommercialPaper'
LC='LongTermDebtAndCapitalLeaseObligationsCurrent'
LN='LongTermDebtAndCapitalLeaseObligations'
B='DebtLongtermAndShorttermCombinedAmount'
CL='ConvertibleLongTermNotesPayable'
CC='ConvertibleDebtCurrent'
CN='ConvertibleDebtNoncurrent'
VC='ConvertibleNotesPayableCurrent'
MU='DebtAndCapitalLeaseObligations'
# First pair selects current and noncurrent items. No implicit zeros.
# Additional fields are specific to issuer presentation and verification.
rules={
'MSFT':(C,L,P,T),'AAPL':(C,L,P,T),'GOOGL':(C,L,P),'META':(C,L,T),
'AMZN':(C,L,S),'NVDA':(D,L,T),'AVGO':(D,LN,LC,T),'AMD':(C,L,S,B),
'MRVL':(S,L,'OtherLongTermDebtNoncurrent',T),'MU':(D,LN,MU),
'QCOM':(D,T),'TXN':(C,L,P,T),'INTC':(D,L),'AMAT':(S,L),
'LRCX':(LC,LN),'KLAC':(C,T,B),'ADI':(C,L,P),
'ORCL':('NotesPayableCurrent','LongTermNotesAndLoans'),
'CRM':(C,L,T),'ADBE':(D,T),'NOW':(S,T,C,CL),'CRWD':(C,L,T),
'PANW':(CC,CN),'FTNT':(C,L),'ZS':(VC,CL)}
def key(tag):return '_debt'+tag
def columns(t):
    return {key(k):k for k in rules[t]}

def select(t,r):
    a=r['values']
    x,y,*_=rules[t]
    has=lambda k:key(k) in a
    if t=='AMD' and not has(C):x=S
    if t=='AVGO' and not has(D):x=LC
    if t=='MRVL' and not has(L):y='OtherLongTermDebtNoncurrent'
    if t=='NOW' and not has(T):x,y=C,CL
    terms=[x,y]
    # Carrying-value checks. Never add a subtotal to its own components.
    total={'MSFT':T,'AAPL':T,'TXN':T,'CRM':T,'META':T,'NVDA':T,
           'MRVL':T,'AMD':B,'MU':MU,'KLAC':B,'AVGO':T}.get(t)
    if t=='AMD' and has(B) and r['links'].get(key(B)) and r['links'][key(B)][0][2].lower().startswith('total long-term debt'):
        # This note excludes short-term borrowings. Do not equate it with all debt.
        total=None
    extra=[]
    if t in ('GOOGL','AAPL','ADI') or (t in ('MSFT','TXN') and has(P)):extra=[P]
    if t=='AMZN':extra=[S]
    if not has(x) and total and has(total) and has(y) and t in ('NVDA','META','AMD','KLAC'):
        # The consolidated carrying total must equal the noncurrent line.
        terms=[total]
    return terms,extra,total if total and has(total) else None,y

def assess(t,r,calculate,mark,allowed):
    a=r['values']
    terms,extra,total,long=select(t,r)
    expected=terms+extra
    fields=list(dict.fromkeys(expected+([total,long] if total else [])))
    missing=[k for k in fields if key(k) not in a]
    deps=[key(k) for k in fields if key(k) in a]
    if r.get('unmappedDebt'):
        return mark(r,DEBT,'Review','Additional borrowing concepts require mapping. '+', '.join(r['unmappedDebt']),deps)
    if missing:
        return mark(r,DEBT,'Unavailable','Incomplete borrowing breakdown. Missing '+' and '.join(missing)+'. No zero assumed.',deps)
    def val(k):return a[key(k)][0]
    def review(msg):mark(r,DEBT,'Review',msg,deps)
    if any(r['checks'][k]['state'] not in allowed or a[k][0]<0 or key(a[k][1])!=k for k in deps):
        return review('Debt input failed a source, sign or tag check.')
    if len({a[k][2][0][0] for k in deps})!=1:
        return review('Debt components come from different filings.')
    tolerance=0
    if t=='AAPL' and total==T and r.get('termTolerance')==50000000:
        tolerance=50000000
    if total and (abs(sum(map(val,terms))-val(total))>tolerance or (len(terms)==1 and val(long)!=val(total))):
        return review('Debt components disagree with the carrying amount in the debt note.')
    if long==T:
        label=r['links'][key(T)][0][2].lower()
        if 'long-term debt' not in label and not (t=='ADBE' and label.startswith('debt')):
            return review('Cannot confirm that the debt line excludes the current portion.')
    amount=sum(map(val,expected))
    if ('Current liabilities' in a and len(terms)>1 and amount-val(long)>a['Current liabilities'][0]) or ('_liab' in a and amount>a['_liab'][0]):
        return review('Debt exceeds the corresponding liability balance.')
    r['debtTerms']=[key(k) for k in expected]
    why='Sum of the borrowing lines below at their carrying amounts.' if len(expected)>1 else 'Reported carrying total checked against the noncurrent balance.'

    if total and len(expected)>1:why+=' A separate subtotal from the same filing checks the calculation.'
    if tolerance:why+=' Term debt note is rounded to USD 0.1 billion.'
    if t in ('MU','LRCX','AVGO'):why+=' Combined debt tag may include finance leases.'
    if t in ('PANW','ZS'):why+=' Convertible notes.'
    if t in ('MSFT','TXN') and not extra:why+=' No separate commercial paper line selected.'
    calculate(r,DEBT,deps,lambda *vs:sum(vs[:len(expected)]),why)

# These supplementary facts can overlap amounts already in the balance-sheet
# mapping (e.g. principal vs carrying value). Their presence is never additive.
overlap={
 'GOOGL':{T,LN},'AMZN':{T},'NVDA':{C},'AVGO':{B,C,P,L},'MRVL':{C},
 'MU':{T},'QCOM':{B,C,P,L},'INTC':{T,P,C},'AMAT':{C},'LRCX':{L,T,C,'OtherLongTermDebt'},
 'ADI':{S},'ORCL':{'LongTermNotesPayable',D,B},'CRM':{CC},'ADBE':{C},
 'NOW':{P},'PANW':{T},'ZS':{T}}
def unexpected(t,facts):
    """Quarantine unfamiliar combinations of known debt concepts."""
    watch=set().union(*rules.values(),{'DebtNoncurrent','ShortTermDebt','ShortTermNotesPayable',
                           'LineOfCreditFacilityAmountOutstanding','UnsecuredDebt'})
    return {(x['accn'],x['end'],tag) for tag in watch-set(rules[t])-overlap.get(t,set())
            for x in facts.get(tag,{}).get('units',{}).get('USD',[])
            if 'start' not in x and x['val']!=0}
