// Feed must permit personal automated retrieval. Never publish plaintext.
import {createCipheriv,randomBytes,pbkdf2Sync} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
const {SOURCE,PASSPHRASE}=process.env;
if(!SOURCE||!PASSPHRASE||PASSPHRASE.length<20)throw Error('Configure an authorised ABIRAM_PRIVATE_FEED and a strong ABIRAM_SNAPSHOT_PASSPHRASE (20+ characters). No changes made.');
let data;
try{
 if(new URL(SOURCE).protocol!=='https:')throw Error();
 const r=await fetch(SOURCE,{redirect:'error',signal:AbortSignal.timeout(20000)});
 if(!r.ok)throw Error();
 data=await r.json();
}catch{throw Error('Private feed unavailable. Keep the existing snapshot.')}
const clean={};
for(const ticker of Object.keys(JSON.parse(readFileSync('xetra.json')))){
 for(const provider of ['SWS','Morningstar']){
  const v=data?.[ticker]?.[provider];
  if(!v||!Number.isFinite(v.usd)||v.usd<=0||!/^\d{4}-\d\d-\d\d$/.test(v.date)||!Number.isFinite(Date.parse(v.date))||Date.parse(v.date)>Date.now()||new Date(v.date).toISOString().slice(0,10)!==v.date)continue;
  if(v.method!==(provider==='SWS'?'DCF':'analyst fair value')||!v.url?.startsWith(provider==='SWS'?'https://simplywall.st/':'https://www.morningstar.com/'))continue;
  clean[ticker]??={};
  clean[ticker][provider]={usd:v.usd,date:v.date,url:v.url};
 }
}
if(!Object.keys(clean).length)throw Error('No eligible values. Retain prior snapshot.');
const salt=randomBytes(16),iv=randomBytes(12);
const cipher=createCipheriv('aes-256-gcm',pbkdf2Sync(PASSPHRASE,salt,600000,32,'sha256'),iv);
const body=Buffer.concat([cipher.update(JSON.stringify(clean)),cipher.final(),cipher.getAuthTag()]);
writeFileSync('private-refresh.json',JSON.stringify({salt:salt.toString('base64'),iv:iv.toString('base64'),body:body.toString('base64')}));
