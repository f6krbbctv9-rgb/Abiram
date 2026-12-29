const insights18=__NOTES18__;
const annual18=t=>{
 const c=stocks[t],r=c.FY[0],prior=c.FY[1],x=c.overview18?.end===r.end?c.overview18.facts:{};
 const get=(k,name)=>x[k]?.[0]??c.extra[name]?.[1]?.find(v=>v[1]===r.start&&v[2]===r.end)?.[0];
 const tax=get('tax','Income tax expense'),pre=get('before','Pre-tax income');
 const capital=y=>Number.isFinite(y.eligible.Equity)&&Number.isFinite(y.eligible[nd])?y.eligible.Equity+y.eligible[nd]:NaN;
 const start=capital(prior),end=capital(r),rate=tax/pre;
 const roic=start>0&&end>0&&pre>0&&Number.isFinite(rate)&&rate<1&&Number.isFinite(r.eligible[op])?200*r.eligible[op]*(1-rate)/(start+end):null;
 const growth=k=>{
  let old=x[k]?.[0],latest=value(r,k);
  if(k===per){
   const lease=t==='META'?x.principal?.[0]:0;
   old=x[shares]?.[0]>0?(x[ocf]?.[0]-x[capex]?.[0]-lease)/x[shares][0]:null
  }
  const years=Number.isFinite(old)?5:3;
  if(years===3)old=value(c.FY[3],k);
  return [years,old>0&&latest>0?100*(Math.pow(latest/old,1/years)-1):null]
 };
 return {roic,tax,pre,start,end,growth}
};
function annualProof18(t){
 const c=stocks[t],a=annual18(t),x=c.overview18;
 const dollars=n=>Number.isFinite(n)?money(n):'—';
 return '<h3>'+esc(c.name)+' · '+c.FY[0].end+'</h3><p>USD millions · '+link(c.reports['10-K'].url,'Annual filing ↗')+'</p>'+
 '<p>ROIC = operating income × (1 − tax expense / pre-tax profit) ÷ average invested capital. Capital = equity + total debt − cash. Includes reported tax effects. A positive capital base and a meaningful tax rate are required.</p>'+
 sheet(['Operating income','Tax','Pre-tax','Opening capital','Closing capital','ROIC'],[[... [c.FY[0].eligible[op],a.tax,a.pre,a.start,a.end].map(dollars),pct16(a.roic)]])+
 '<p>Annual compound growth uses positive endpoints and diluted shares. A 3Y label means comparable five-year inputs were unavailable. ROE measures return on equity separately.</p>'+
 (x?sheet(['SEC fact','Period','Value · raw units','Filing'],Object.entries(x.facts).map(([k,[v,tag,[[acc,,s,e]]]])=>[esc(k),s+' – '+e,fmt(v,6),link('https://www.sec.gov/Archives/edgar/data/'+Number(c.cik)+'/'+acc.replaceAll('-','')+'/'+acc+'-index.html',esc(tag))])):'')
}
function top18(t,d,id,cases){
 const a=calc14(t),base=cases[1].rows[id],p=a.price;
 const gap=p&&base.v!=null?100*(base.v/p-1):null;
 return '<div class="kpi headline18">'+box('Xetra · '+db.market.listing[t][0],cash16(p),p?localTime(a.p.time)+' Berlin · delayed':'Trade unavailable')+
 box('Base fair value',cash16(base.v),V16.methods[id])+box('Entry price',cash16(base.entry),fmt(d.s.mos,1)+' % margin of safety')+
 box(gap<0?'Downside to base':'Upside to base','<span class="'+(gap==null?'':gap<0?'low18':'high18')+'">'+pct16(gap)+'</span>','From market price')+'</div><div class="surface plot17">'+plot17(t,d,cases,id)+privateNote18(t)+'</div>'
}
function overview18(){
 const t=focusTicker,c=stocks[t],p=c.business,a=calc14(t),r=c.FY[0],d=result16(t),cases=all17(t,d),id=best171(cases[1]),m=annual18(t);
 let h=intro(t,'Overview')+filingNotice17(t);
 if(p){
  const n=p.scores.reduce((a,b)=>a+b);
  h+='<p class=lead14>'+esc(p.what)+'</p><p class=traits18>Moat · '+(n>=18?'Wide':n>=10?'Narrow':'None')+' '+n+'/25 &nbsp; / &nbsp; Life cycle · '+(t==='INTC'?'Turnaround · uncertain':stages[p.stage]+' · '+p.stage+'/6')+' <small> · Assessment</small></p>'
 }
 h+=top18(t,d,id,cases);
 const growth=(k,title)=>{let [y,v]=m.growth(k);return box(title+' CAGR · '+y+'Y',pct16(v))};
 h+='<div class=cap><h2>Growth & profitability</h2><small>FY ended '+r.end+'</small></div><div class="kpi five18">'+growth(rev,'Revenue')+growth(eps,'Diluted EPS')+growth(per,'FCF/share')+box('Operating margin',metricText(r,om))+box('FCF margin',metricText(r,fm))+'</div>';
 h+='<div class=cap><h2>Returns & valuation</h2><small>TTM to '+c.Q[0].end+' · '+date171()+'</small></div><div class="kpi five18">'+
 (m.roic!=null?box('ROIC · FY',pct16(m.roic),m.tax<0?'Includes tax benefit':m.tax/m.pre>.5?'High effective tax rate':''):box('ROE · FY',metricText(r,roc),'ROIC unavailable'))+box('P/FCF',multiple(t,1))+box('Trailing P/E',multiple(t,0))+forecast18(a)+'</div>';
 if(p)h+='<div class=notes18>'+['Business strengths','Investment risks'].map((name,i)=>'<div class=surface><h2>'+name+'</h2><ul>'+insights18[t].slice(i*3,i*3+3).map(x=>'<li>'+esc(x)+'.</li>').join('')+'</ul></div>').join('')+'</div><small>Research assessments · '+link(c.reports['10-K'].url,'10-K · '+r.end+' ↗')+' · '+link(c.reports['10-Q'].url,'10-Q · '+c.Q[0].end+' ↗')+' · See Business for supporting evidence.</small>';
 else h+='<p>Business assessments pending filing review.</p>';
 $('research').innerHTML=h
}
const forecast18=a=>'<div class=forecast18>'+box('Forward P/E',ratio171(a.forward.pe))+box('Forward PEG',ratio171(a.forward.peg))+'</div>';
function multiples18(t){
 const a=calc14(t),c=stocks[t];
 const item=i=>box(metrics14[i],multiple(t,i),a.ratios[i]!=null?'':!a.price?'Price unavailable':i===1?'Positive FCF required':i===0?'Positive earnings required':'Inputs unavailable');
 return '<div class=surface><div class=cap><h2>Valuation multiples</h2><small>TTM to '+c.Q[0].end+' · '+link(finviz171(t),'Finviz ↗')+' · '+date171()+'</small></div><div class="kpi seven18">'+item(0)+forecast18(a)+[1,3,4,5].map(item).join('')+'</div>'+
 '<small>Market cap '+bn(a.cap)+' &nbsp; · &nbsp; FCF yield '+multiple(t,2)+' &nbsp; · &nbsp; PEG · 3Y historical '+multiple(t,6)+(a.filedEPS?' · * FY diluted EPS':'')+(valuationStocks[t].releaseBasis?' · FCF from four company releases':'')+'</small>'+
 (c.secondary?'<p>Alphabet D&A · '+secondaryButton()+'</p>':'')+'</div>'
}
const cohorts18=['MSFT ORCL CRM ADBE NOW','GOOGL META','NVDA AMD MRVL AVGO QCOM','TXN','AMAT LRCX KLAC','CRWD PANW FTNT ZS','AAPL','AMZN','MU','INTC'];
function rank18(ts,metric,vals,market=false){
 const blank=ts.map(()=>''),growth=[yoy(rev),yoy(eps),yoy(fcf),yoy(net),yoy(op),cagr];
 if(!market&&![om,fm,gm,nm,roc,roa,'ROIC',...growth].includes(metric))return blank;
 let usable=vals.map((n,i)=>Number.isFinite(n)&&(!market||n>0)?i:-1).filter(i=>i>=0);
 if(usable.length<2)return blank;
 const peersByBusiness=cohorts18.map(g=>usable.filter(i=>g.split(' ').includes(ts[i]))).find(group=>group.length>1);
 if(!peersByBusiness)return blank;
 usable=peersByBusiness;
 const set=usable.map(i=>ts[i]),dates=set.map(t=>Date.parse((market?stocks[t].Q[0]:current(t)).end));
 if(Math.max(...dates)-Math.min(...dates)>45*86400000||!cohorts18.some(g=>set.every(t=>g.split(' ').includes(t))))return blank;
 if([fm,yoy(fcf),'P/FCF','FCF yield'].includes(metric)&&new Set(set.map(t=>(market?stocks[t].Q[0]:current(t)).definition+!!valuationStocks[t].releaseBasis)).size>1)return blank;
 if(market&&['Trailing P/E','PEG · 3Y historical'].includes(metric)&&new Set(set.map(t=>!!calc14(t).filedEPS)).size>1)return blank;
 const numbers=usable.map(i=>vals[i]),min=Math.min(...numbers),max=Math.max(...numbers),lower=market&&metric!=='FCF yield';
 const close=(a,b)=>Math.abs(a-b)<=(market&&metric!=='FCF yield'?.05*Math.min(a,b):metric==='FCF yield'?.25:1);
 if(close(min,max))return blank;
 return vals.map((v,i)=>{
  if(!usable.includes(i)||close(v,min)&&close(v,max))return '';
  return close(v,lower?min:max)?'high18':close(v,lower?max:min)?'low18':'mid18'
 })
}
function colour18(ts){
 for(const tr of $('research').querySelectorAll('tr')){
  const m=tr.cells[0]?.textContent,idx=metrics14.indexOf(m),key=tr.querySelector('[data-key]')?.dataset.key;
  if(m==='ROIC · FY'){
   const vals=ts.map(t=>{const a=annual18(t);return a.tax<0||a.tax/a.pre>.5?null:a.roic});
   rank18(ts,'ROIC',vals).forEach((cl,i)=>{if(cl){tr.cells[i+1].classList.add(cl);tr.cells[i+1].prepend(cl==='high18'?'▲ ':cl==='low18'?'▼ ':'◆ ')}});continue
  }
  if(key==null&&idx<0&&!['Forward P/E','Forward PEG'].includes(m))continue;
  const vals=ts.map(t=>key!=null?value(current(t),allKeys[key]):idx>=0?calc14(t).ratios[idx]:calc14(t).forward[m==='Forward PEG'?'peg':'pe']);
  rank18(ts,key!=null?allKeys[key]:m,vals,key==null).forEach((cl,i)=>{
   if(!cl)return;
   const td=tr.cells[i+1];td.classList.add(cl);td.title=cl==='high18'?'Relatively favourable':cl==='low18'?'Relatively unfavourable':'Intermediate';
   td.insertAdjacentHTML('afterbegin','<span aria-label="'+td.title+'">'+(cl==='high18'?'▲':cl==='low18'?'▼':'◆')+' </span>')
  })
 }
}
function methodology18(){
 const t=focusTicker,c=stocks[t],a=calc14(t);
 $('basis18').innerHTML=annualProof18(t)+'<h3>Market inputs</h3>'+forward17(t)+pegText(t,a)+
 '<p>EV adds debt to market capitalisation and subtracts cash and current securities. EBIT uses operating income. EBITDA adds depreciation and amortisation. P/FCF uses eligible trailing cash flow. Market capitalisation uses the latest eligible outstanding shares. Colours compare peers within business groups and 45 days of period end. Multiples within 5% and margins within one point are treated as similar. Unmatched peers stay neutral.</p>'+
 '<p>Delayed Xetra trades retain the original timestamp through holidays and outages. Last market check · '+(db.market.asof?localTime(db.market.asof):'Offline')+'</p>'+
 (valuationStocks[t].releaseBasis?'<p>FCF from four company releases · '+c.Q.slice(0,4).map(q=>link(q.release.url,q.end+' · $'+money(q.release.reported)+'m')).join(' · ')+'</p>':'')+
 '<h3>Source figures · '+freq+'</h3><div class=scroll><table>'+historyTable(t,availableKeys())+'</table></div>';
 $('privateState18').textContent=Object.keys(vault18).length+' companies stored in this browser'
}
const vaultKey18='abiram.private.usd.v18';
let vault18={};
try{vault18=JSON.parse(localStorage.getItem(vaultKey18)||'{}')}catch{}
function privateNote18(t){
 const v=vault18[t];
 if(!v)return '';
 return '<small>Private USD references · '+['SWS','Morningstar'].filter(k=>v[k]).map(k=>(v[k].url?link(v[k].url,k+' ↗'):k)+' $'+fmt(v[k].usd,2)+' · '+esc(v[k].date)).join(' / ')+' · Check share splits before comparing.</small>'
}
function save18(data){
 const next=structuredClone(vault18);let changed=0;
 for(const t of tickers)for(const k of ['SWS','Morningstar']){
  const v=data[t]?.[k];if(!v)continue;
  if(!Number.isFinite(v.usd)||v.usd<=0||!/^\d{4}-\d\d-\d\d$/.test(v.date)||new Date(v.date).toISOString().slice(0,10)!==v.date||v.date>today17())throw Error('Invalid value');
  if(next[t]?.[k]?.date>=v.date)continue;
  next[t]??={};next[t][k]={date:v.date,usd:v.usd,url:v.url?.startsWith(k==='SWS'?'https://simplywall.st/':'https://www.morningstar.com/')?v.url:null};changed++
 }
 if(changed){localStorage.setItem(vaultKey18,JSON.stringify(next));vault18=next}
 return changed
}
async function import18(file){
 if(!file)return;
 try{
  if(file.size>1000000)throw Error();
  const raw=await file.text();let data={};
  if(raw.trim().startsWith('{')){
   const enc=JSON.parse(raw),bytes=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
   const pass=prompt('Private snapshot passphrase');
   if(!pass)return;
   const secret=await crypto.subtle.importKey('raw',new TextEncoder().encode(pass),'PBKDF2',false,['deriveKey']);
   const key=await crypto.subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',salt:bytes(enc.salt),iterations:600000},secret,{name:'AES-GCM',length:256},false,['decrypt']);
   data=JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes(enc.iv)},key,bytes(enc.body))))
  }else{
   const tpl=document.createElement('template');tpl.innerHTML=raw;
   if(!/28 December 2026/.test(tpl.content.textContent)||!raw.includes('Morningstar')||!raw.includes('SWS'))throw Error();
   for(const row of tpl.content.querySelectorAll('tr')){
    const cells=[...row.cells].map(x=>x.textContent.trim()),t=tickers.find(s=>cells[0]?.startsWith(s));
    if(!t)continue;
    const numbers=cells.slice(1).filter(x=>x.includes('$')).map(x=>Number(x.replace(/[$,\s]/g,'')));
    if(numbers.length!==2)throw Error();
    data[t]={SWS:{usd:numbers[0],date:'2026-12-24',url:row.cells[1].querySelector('a')?.href},Morningstar:{usd:numbers[1],date:'2026-12-28',url:row.cells[2].querySelector('a')?.href}}
   }
   if(Object.keys(data).length!==24)throw Error()
  }
  const n=save18(data);
  $('privateState18').textContent=n+' updated · '+Object.keys(vault18).length+' companies saved on this browser';
 }catch{$('privateState18').textContent='Import unsuccessful. Check file, passphrase or browser storage. Previous figures retained.'}
 $('file18').value=''
}
$('file18').onchange=e=>import18(e.target.files[0]);
$('fx18').textContent=db.market.fx?'1 EUR = '+fmt(db.market.fx.usd,5)+' USD · '+db.market.fx.day:'ECB rate unavailable';
