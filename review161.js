// Local decisions are scoped to one complete SEC release reconciliation.
// Never persist user-supplied amounts or edit the distributed financial facts.
const Reviews = (()=>{
 const O='Operating cash flow',C='CapEx',F='Free cash flow',M='FCF margin %',R='Revenue';
 const prefix='abiram.review161.';
 function candidate(t,c,r){
  const b=r.release,raw=r.filingBridge,changed=Object.keys(r.checks).filter(k=>r.checks[k].state==='Review'&&!k.startsWith('_'));
  if(!changed.includes(F)||changed.some(k=>![O,C,F,M].includes(k))||!['NVDA','META'].includes(t))return null;
  if(!b||!raw||!b.url?.startsWith('https://www.sec.gov/Archives/edgar/data/'+Number(c.cik)+'/')||
     ![raw.ocf,raw.cap,b.ocf,b.cap,b.principal,b.reported].every(Number.isSafeInteger)||
     b.cap<0||b.principal<0||b.ocf-b.cap-b.principal!==b.reported||
     b.deduction||r.plus||!(r.eligible[R]>0)||r.fallback||Object.keys(r.conflicts||{}).length)return null;
  if(t==='META'&&r.checks._leasePrincipal?.state!=='Verified'&&r.checks._leasePrincipal?.state!=='Calculated')return null;
  if(t==='META'&&r.values._leasePrincipal?.[0]!==b.principal)return null;
  for(const [k,v,source] of [[O,b.ocf,raw.ocf],[C,b.cap,raw.cap]]){
   const evidence=r.values[k]?.[2];
   if(!evidence?.length||!r.links[k]?.length||evidence[0][4]-evidence.slice(1).reduce((a,p)=>a+p[4],0)!==source)return null;
   if(changed.includes(k)){
    if(!r.checks[k].reason.includes('release and filing inputs differ')||Math.abs(v-source)>2000000)return null
   }else if(r.eligible[k]!==v)return null;
  }
  if(!['Review','Unavailable'].includes(r.checks[M]?.state))return null;
  if(!r.issues.every(x=>['Quarterly difference','Reported FCF conflict','Input conflict'].includes(x)))return null;
  const fields={[O]:b.ocf,[C]:b.cap,[F]:b.reported,[M]:100*b.reported/r.eligible[R]};
  const stamp=JSON.stringify([t,r.start,r.end,b,raw,r.issues,r.principal,r.definition,...[O,C,F,M,R,'_leasePrincipal'].map(k=>[r.values[k],r.links[k],r.checks[k]])]);
  return {fields,changed,stamp,key:prefix+t+'.'+r.end};
 }
 function apply(r,item,date){
  const b=r.release;
  for(const k of [...new Set([...item.changed,M])]){
   if(!item.changed.includes(k)&&r.checks[k]?.state!=='Unavailable')continue;
   const val=item.fields[k],old=r.checks[k];
   r.values[k]=[val,k===M?'Reviewed FCF ÷ revenue × 100':'Reviewed SEC earnings release',r.values[k]?.[2]||[]];
   r.checks[k]={...old,state:old.state==='Review'?'Reviewed':'Calculated',reason:'Local approval '+date+'. SEC earnings release basis. Original check: '+old.reason};
   r.eligible[k]=val;
  }
  r.base=b.ocf-b.cap;r.status='Reviewed';r.reviewDate=date
 }
 function recalc(c){
  const q=c.Q;
  for(const [i,r] of q.entries()){
   const a=r.eligible;
   for(const [key,n,d,m] of [['FCF / net income %',F,'Net income',100],['OCF / net income %',O,'Net income',100],['CapEx / revenue %',C,R,100],['OCF / CapEx',O,C,1],['FCF per share',F,'Diluted shares',1]]){
    if(r.reviewDate&&Number.isFinite(a[n])&&a[d]>0)Object.assign(r.analysis[key],{value:a[n]*m/a[d],why:null})
   }
   for(const k of [O,C,F]){
    const prev=q[i+4],v=prev?.eligible[k],x=a[k];
    if((r.reviewDate||prev?.reviewDate)&&Number.isFinite(x)&&Number.isFinite(v)){
     const stat=r.analysis[k+' YoY %'];
     if(v>0&&x>=0)Object.assign(stat,{value:(x/v-1)*100,why:null});
     else Object.assign(stat,{value:null,why:x>0?'Turned positive':x<0&&v>=0?'Turned negative':v===0?'Zero base':x>v?'Loss narrowed':x<v?'Loss widened':'Unchanged'})
    }
   }
  }
  const four=q.slice(0,4),annual=c.FY[0];
  if(!four.some(r=>r.reviewDate))return;
  for(const k of [O,C,F]){
   if(!four.some(r=>r.checks[k].state==='Reviewed')||!four.every(r=>Number.isFinite(r.eligible[k])))continue;
   const v=four.reduce((sum,r)=>sum+r.eligible[k],0),fy=annual.eligible[k];
   if(annual.end===four[0].end&&(!Number.isFinite(fy)||Math.abs(v-fy)>Math.min(2e6,Math.abs(fy)*.001)))continue;
   c.ttm[k]=v;
  }
  if(Number.isFinite(c.ttm[F])&&c.ttm[R]>0)c.ttm[M]=100*c.ttm[F]/c.ttm[R];
 }
 function restore(data,storage){
  const items=[];
  for(const [t,c] of Object.entries(data.stocks)){
   for(const [j,r] of c.Q.entries()){
    if(r.status!=='Review')continue;
    const item=candidate(t,c,r);
    if(!item)continue;
    items.push({...item,t,j,r});
    let saved;
    try{saved=JSON.parse(storage().getItem(item.key))}catch{}
    if(saved?.stamp===item.stamp&&Number.isFinite(Date.parse(saved.date))){
     apply(r,item,new Date(saved.date).toISOString().slice(0,10));
     c.reviewed=true
    }
   }
   if(c.reviewed)recalc(c);
  }
  return items
 }
 // A separate four-release series for valuation. Never change SEC eligibility or mark a review approved.
 function releaseBasis(t,c){
  if(!['NVDA','META'].includes(t)||Number.isFinite(c.ttm[F]))return c;
  const four=c.Q.slice(0,4);
  if(four.length!==4||!four.some(r=>candidate(t,c,r)))return c;
  let total=0;
  for(const [i,r] of four.entries()){
   const b=r.release,days=(Date.parse(r.end)-Date.parse(r.start))/86400000+1;
   if(!(days>=80&&days<=100)||i&&Date.parse(four[i-1].start)-Date.parse(r.end)!==86400000||
    !b?.url?.startsWith('https://www.sec.gov/Archives/edgar/data/'+Number(c.cik)+'/')||
    ![b.reported,b.ocf,b.cap,b.principal].every(Number.isSafeInteger)||b.cap<0||b.principal<0||
    b.ocf-b.cap-b.principal!==b.reported||b.deduction||
    !(r.eligible[F]===b.reported||candidate(t,c,r)))return c;
   total+=b.reported
  }
  if(four[0].end===c.FY[0].end&&(!Number.isFinite(c.FY[0].eligible[F])||
     Math.abs(c.FY[0].eligible[F]-total)>Math.min(2e6,Math.abs(total)*.001)))return c;
  return {...c,ttm:{...c.ttm,[F]:total},releaseBasis:true}
 }
 return {restore,candidate,releaseBasis}
})();
