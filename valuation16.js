// Inputs are whole USD and individual shares. Only the presentation converts to EUR.
const V16 = (() => {
 const policy=__POLICY16__, external=__SWS16__, consensus=__CONSENSUS171__;
 const methods={N:'Normalized DCF',E:'Earnings & exit P/E',R:'Revenue & margin DCF',S:'Simply Wall St DCF'};
 const groups={mature:[3,6,9,9],established:[5,10,15,10],high:[8,15,22,11],cycle:[2,6,10,11],recovery:[2,6,10,11]};
 const finite=Number.isFinite, positive=x=>finite(x)&&x>0;
 const within=(x,min,max)=>finite(x)&&x>=min&&x<=max;
 // Growth is a stress assumption. Shrink the observed rate toward a bounded peer-group scenario.
 function preset(t,scenario=1,c){
  const [,group]=policy[t],p=groups[group],cyclic=group==='cycle';
  const fy=c?.FY,rev=i=>fy?.[i]?.eligible.Revenue;
  const observed=positive(rev(0))&&positive(rev(3))&&history(c,4).sales?
   100*(Math.cbrt(rev(0)/rev(3))-1):null;
  const mid=finite(observed)&&group!=='review'?
   (p[1]+Math.min(p[2],Math.max(p[0],observed)))/2:null;
  const growth=mid==null?null:Math.round((mid+p[scenario]-p[1])*10)/10;
  // A maturing business at exit. Illustrative cash yield depends on required return
  // and a limited growth premium. Never calibrate to price or external estimates.
  const exitGrowth=growth==null?null:Math.max(0,Math.min(p[3]-4,2.5+(growth-2.5)/4));
  return {scenario,growth,observed,rate:p[3],term:2.5,
          pe:growth==null?null:Math.round(1000/(p[3]-exitGrowth))/10,mos:10,
          years:cyclic||['AMZN','ORCL','INTC'].includes(t)?5:3,margin:null};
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
  const ratios=sales&&flow.every(finite)?flow.map((v,i)=>v/rev[i]):[];
  return {sales,ratios,margin:sales&&flow.every(finite)?sum(flow)/sales:null,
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
  const diluted=c.Q[0].eligible['Diluted shares'],sbc=c.extra['Stock compensation']?.[0];
  const shares=positive(sh)&&positive(diluted)?Math.max(diluted,sh+(t==='MRVL'?21778000:0)):null;
  const cyclic=group==='cycle', base=cyclic&&hist.sales?hist.sales/s.years:T;
  // For Intel only, value a conditional return to the median filed net margin.
  const recovery=t==='INTC'&&group==='recovery';
  const margins=recovery&&hist.sales?c.FY.slice(0,5).map(y=>positive(y.eligible.Revenue)&&finite(y.eligible['Net income'])&&y.values['Net income']?.[1]==='NetIncomeLoss'?y.eligible['Net income']/y.eligible.Revenue:null):[];
  const median=margins.length===5&&margins.every(finite)?margins.sort((a,b)=>a-b)[2]:null;
  const eps=recovery?(positive(median)&&positive(T)&&shares?T*median/shares:null):cyclic?hist.eps:f.eligible['Diluted EPS'];
  const cost=finite(sbc)&&sbc>=0&&positive(T)?sbc/T:null;
  const start=finite(cost)&&finite(F)?F/T-cost:null;
  const normal=finite(cost)&&finite(hist.margin)?hist.margin-cost:null;
  // Stress the year-five margin halfway toward the observed low or high.
  const bound=s.scenario===0?Math.min(...hist.ratios):s.scenario===2?Math.max(...hist.ratios):hist.margin;
  const grossTarget=s.margin==null?(group==='recovery'||!finite(hist.margin)?null:(hist.margin+bound)/2):s.margin/100;
  const target=finite(grossTarget)&&finite(cost)?grossTarget-cost:null;
  const g=s.growth/100,r=s.rate/100,h=s.term/100;
  const gate=c.gate17,annual=c.reports['10-K'],quarter=c.reports['10-Q'];
  const current=!!(annual&&quarter&&gate&&annual.acc===k&&gate.reports['10-K']===k&&
    gate.reports['10-Q']===quarter.acc&&
    (((gate.status==='Reviewed filing'||gate.status==='Standalone')&&quarter.acc===q)||(gate.status==='Routine quarter'&&quarter.acc!==q))&&
    c.Q[0].end===[quarter.end,annual.end].sort()[1]&&f.end===annual.end);
  const common=!current?'Filing review · '+(gate?.status||'check evidence'):
   !finite(c.Q[0].eligible['Net debt'])?'Verified debt and cash required':
   !positive(fx)?'Current ECB rate required':!positive(shares)?'Verified share count required':
   !within(s.growth,-50,50)||!within(s.rate,1,30)?'Growth or required return unavailable':null;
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
    if(!positive(eps)||(!recovery&&!positive(a['Net income']))||c.Q.slice(0,4).some(x=>x.values['Net income']?.[1]?.includes('ProfitLoss'))){
     block(id,'Requires positive eligible EPS and attributable trailing profit');continue
    }
    if(t==='MRVL'){block(id,'Preferred conversion needs comparable diluted EPS');continue}
    if(!within(s.pe,1,80)){block(id,'Exit P/E unavailable');continue}
    const factor=(1+g)/(1+r);
    add(id,eps*s.pe*factor**5);continue
   }
   if(!within(s.term,-2,5)||r<=h){block(id,'Terminal growth must be below required return');continue}
   if(!positive(T)||!finite(F)){block(id,'Trailing revenue or FCF excluded · see Financials');continue}
   if(recovery){block(id,'Losses and negative pooled free cash flow make a cash recovery uncertain');continue}
   if(cost==null){block(id,'Verified trailing stock compensation required');continue}
   let result;
   if(id==='N'){
    if(!positive(normal)||!positive(start)){block(id,'Requires positive normalized and trailing cash flow after SBC');continue}
    result=discounted(base*normal,g,r,h,1,1);
   }else{
    if(!positive(target)||grossTarget>1){block(id,'Year-five FCF margin must exceed the SBC cost and be at most 100%');continue}
    result=discounted(cyclic?base:T,g,r,h,start,target);
    if(cyclic&&!finite(hist.margin)){block(id,'Complete cycle inputs required');continue}
   }
   add(id,result.total/shares,result)
  }
  return {rank,group,note,median,rows,shares,eps,start,target,grossTarget,cost,normal,hist,base,current};
 }
 // Dated estimates stay outside intrinsic and reverse DCF calculations.
 function forward(t,fx,price){
  const [eps,growth]=consensus.rows[t]||[];
  const pe=positive(price)&&positive(fx)&&positive(eps)?price*fx/eps:null;
  return {eps,growth,pe,peg:positive(pe)&&positive(growth)?pe/growth:null};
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
  const preferred=s.method&&'NR'.includes(s.method)?s.method:null;
  const usable=id=>!!check.rows[id].series||check.rows[id].why==='No positive present value under these assumptions';
  const id=preferred?(usable(preferred)?preferred:null):[...check.rank].find(i=>i!=='E'&&usable(i));
  if(!id)return {why:check.rows[preferred||'R'].why};
  const start=id==='N'?check.base*check.normal:check.base;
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
   sensitivity:[0,1,2].map(i=>preset(t,i,c).growth).filter(finite).map(g=>{
    const v=amount(g);
    return {g,v:positive(v)?v:null,entry:positive(v)&&mos?v*mos:null}
   })};
 }
 return {policy,external,methods,preset,calculate,peg,expectations,forward,consensus};
})();
