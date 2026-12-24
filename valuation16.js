// Inputs are whole USD and individual shares. Only the presentation converts to EUR.
const V16 = (() => {
 const policy=__POLICY16__, external=__SWS16__;
 const methods={N:'Normalized DCF',E:'Earnings & exit P/E',R:'Revenue & margin DCF',S:'Simply Wall St DCF'};
 const groups={mature:[3,6,9,9],established:[5,10,15,10],high:[8,15,22,11],cycle:[2,6,10,11],review:[null,null,null,null]};
 const finite=Number.isFinite, positive=x=>finite(x)&&x>0;
 const within=(x,min,max)=>finite(x)&&x>=min&&x<=max;
 function preset(t,scenario=1){
  const [,group]=policy[t],p=groups[group];
  return {scenario,growth:p[scenario],rate:p[3],term:2.5,pe:20,mos:10,
          years:group==='cycle'||['AMZN','ORCL','INTC'].includes(t)?5:3,margin:null};
 }
 function history(c,n){
  const rows=c.FY.slice(0,n), vals=k=>rows.map(r=>r.eligible[k]);
  const rev=vals('Revenue'),flow=vals('Free cash flow'),eps=vals('Diluted EPS');
  const sum=a=>a.reduce((x,y)=>x+y,0);
  const complete=rows.length===n&&rows.every((r,i)=>{
   const days=(Date.parse(r.end)-Date.parse(r.start))/86400000+1;
   return days>=350&&days<=380&&(!i||Date.parse(rows[i-1].start)-Date.parse(r.end)===86400000)
  });
  const sales=complete&&rev.every(positive)?sum(rev):null;
  return {sales,margin:sales&&flow.every(finite)?sum(flow)/sales:null,
          eps:complete&&eps.every(finite)?sum(eps)/n:null};
 }
 function discounted(start,g,r,h,initialMargin,targetMargin){
  let pv=0,cf,series=[];
  for(let y=1;y<=10;y++){
   start*=1+(y<=5?g:g+(h-g)*(y-5)/5);
   cf=start*(initialMargin+(targetMargin-initialMargin)*Math.min(y/5,1));
   series.push(cf);
   pv+=cf/(1+r)**y;
  }
  const terminal=cf*(1+h)/(r-h)/(1+r)**10;
  return {total:pv+terminal,terminal,series};
 }
 function calculate(t,c,fx,price,s,today){
  const [rank,group,note,k,q]=policy[t],a=c.ttm,f=c.FY[0],hist=history(c,s.years);
  const T=a.Revenue,F=a['Free cash flow'],sh=c.extra['Shares outstanding']?.[0];
  const shares=positive(sh)?sh+(t==='MRVL'?21778000:0):null;
  const cyclic=group==='cycle', base=cyclic&&hist.sales?hist.sales/s.years:T;
  const eps=cyclic?hist.eps:f.eligible['Diluted EPS'];
  const div=t==='AMAT'&&k==='0001628280-26-078645'?2.05:null;
  const start=positive(T)&&finite(F)?F/T:null;
  const target=s.margin==null?(group==='review'?null:hist.margin):s.margin/100;
  const g=s.growth/100,r=s.rate/100,h=s.term/100;
  const current=c.reports['10-K']?.acc===k&&c.reports['10-Q']?.acc===q&&
    c.Q[0].end===[c.reports['10-Q'].end,c.reports['10-K'].end].sort()[1]&&f.end===c.reports['10-K'].end;
  const common=!current?'Filing changed · review assumptions and share classes':
   !positive(fx)?'Current ECB rate required':!positive(shares)?'Verified share count required':
   !within(s.growth,-50,50)||!within(s.rate,1,30)?'Enter growth and required return':null;
  const rows={};
  function block(id,why){rows[id]={v:null,entry:null,up:null,why}}
  function add(id,usd,info={}){
   const v=usd/fx;
   if(!positive(v))return block(id,'No positive present value under these assumptions');
   rows[id]={v,entry:within(s.mos,0,80)?v*(1-s.mos/100):null,
    up:positive(price)?100*(v/price-1):null,...info};
  }
  for(const id of rank){
   if(common){block(id,common);continue}
   if(id==='E'){
    if(!positive(eps)||!positive(a['Net income'])||c.Q.slice(0,4).some(x=>x.values['Net income']?.[1]?.includes('ProfitLoss'))){
     block(id,'Requires positive eligible EPS and attributable trailing profit');continue
    }
    if(t==='MRVL'){block(id,'Preferred conversion needs comparable diluted EPS');continue}
    if(!within(s.pe,1,80)){block(id,'Enter a valid exit P/E');continue}
    const factor=(1+g)/(1+r);
    let payout=0;
    if(div!==null)for(let y=1;y<=5;y++)payout+=div*factor**y;
    add(id,eps*s.pe*factor**5+payout);continue
   }
   if(!within(s.term,-2,5)||r<=h){block(id,'Terminal growth must be below required return');continue}
   if(!positive(T)||!finite(F)){block(id,'Trailing revenue or FCF excluded · see Financials');continue}
   let result;
   if(id==='N'){
    if(!positive(hist.margin)||!positive(F)){block(id,'Requires positive normalized margin and trailing FCF');continue}
    result=discounted(base*hist.margin,g,r,h,1,1);
   }else{
    if(!positive(target)||target>1){block(id,'Enter a positive year-five FCF margin');continue}
    result=discounted(cyclic?base:T,g,r,h,start,target);
    if(cyclic&&!finite(hist.margin)){block(id,'Complete cycle inputs required');continue}
   }
   add(id,result.total/shares,result)
  }
  const [day,usd,url]=external[t],days=(Date.parse(today)-Date.parse(day))/86400000;
  if(!current||!within(days,0,7)||!positive(usd))block('S','Historical reference only · check source');
  else if(!positive(fx))block('S','Current ECB rate required');
  else add('S',usd);
  return {rank,group,note,rows,shares,eps,div,start,target,hist,base,day,usd,url,current};
 }
 // Historical PEG uses reported EPS with a complete comparable, positive base.
 function peg(c,pe){
  const years=c.FY.slice(0,4);
  if(years.length!==4||!years.every((r,i)=>{
   const days=(Date.parse(r.end)-Date.parse(r.start))/86400000+1;
   return days>=350&&days<=380&&positive(r.eligible['Diluted EPS'])&&(!i||Date.parse(years[i-1].start)-Date.parse(r.end)===86400000)
  }))return {value:null,why:'Needs four consecutive positive fiscal EPS figures'};
  const growth=100*(Math.cbrt(years[0].eligible['Diluted EPS']/years[3].eligible['Diluted EPS'])-1);
  return {growth,value:positive(pe)&&positive(growth)?pe/growth:null,
   why:!positive(pe)?'Positive P/E unavailable':!positive(growth)?'EPS growth is not positive':null}
 }
 function expectations(t,c,s,fx,price,today){
  const calc=growth=>calculate(t,c,fx,price,{...s,growth},today);
  const check=calc(0);
  // Same normalized basis across issuers. If negative FCF, use an explicit
  // revenue and margin path. Negative early years remain signed.
  const id=check.rows.N.v!=null?'N':(check.rows.R.series||check.rows.R.why==='No positive present value under these assumptions')?'R':null;
  if(!id)return {why:check.rows.R.why};
  const start=id==='N'?check.base*check.hist.margin:check.base;
  const amount=g=>discounted(start,g/100,s.rate/100,s.term/100,id==='N'?1:check.start,id==='N'?1:check.target).total/check.shares/fx;
  function solve(target){
   if(!positive(target))return null;
   let lo=-50,hi=50;
   if(amount(lo)>target||amount(hi)<target)return null;
   for(let i=0;i<55;i++){
    const mid=(lo+hi)/2;
    if(amount(mid)<target)lo=mid;else hi=mid
   }
   const x=(lo+hi)/2;
   return Math.abs(amount(x)-target)<target*1e-8?x:null
  }
  const mos=within(s.mos,0,80)?1-s.mos/100:null;
  return {id,required:solve(price),safe:mos?solve(price/mos):null,
   sensitivity:[10,15,20,25].map(g=>{
    const v=amount(g);
    return {g,v:positive(v)?v:null,entry:positive(v)&&mos?v*mos:null}
   })};
 }
 return {policy,external,methods,preset,calculate,peg,expectations};
})();
