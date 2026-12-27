// Try many kinds of people and look at what the picker suggests
import fs from 'fs';
let src=fs.readFileSync('/home/claude/facewise/site/app.js','utf8');
const a=src.indexOf("const CHECKED"), b=src.indexOf("/* ================= steps"), c=src.indexOf("/* ================= picking"), d=src.indexOf("/* ================= the shelf: one room");
const code=src.slice(a,b)+src.slice(b,src.indexOf("/* ================= the seven questions"))+"let S={a:{},seen:[],swaps:{},shaveOn:{}};const pad=n=>String(n).padStart(2,'0');const dayKey=(d=new Date())=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;"+src.slice(c,d)+";return {S,plan,steps,bill,because,PRODUCTS,rank};";
const M=new Function(code)();
const feels=['dry','oily','combo','balanced'],sens=['often','sometimes','rarely'],goals=[['shine'],['breakouts'],['redness'],['dry'],['tone'],['simple'],['breakouts','tone'],['dry','redness'],['shine','tone'],['breakouts','dry']],avoid=[['none'],['fragrance'],['retinol'],['niacinamide'],['fragrance','retinol','niacinamide']],budget=['20','30','any'];
let n=0,bad=[],use={};
for(const feel of feels)for(const s of sens)for(const g of goals)for(const v of avoid)for(const bu of budget){ M.S.a={feel,sens:s,goals:g,shave:'some',avoid:v,own:['none'],budget:bu}; const P=M.plan(); n++;
  const k=[feel,s,g.join('+'),v.join('+'),bu].join(' ');
  for(const slot of ['wash','cream','sun']) if(!P[slot]) bad.push('missing '+slot+': '+k);
  for(const i of Object.values(P)){ const p=i.pick; use[p.id]=(use[p.id]||0)+1; if(v.includes('niacinamide')&&p.nia) bad.push('nia '+k); if(v.includes('retinol')&&p.ret) bad.push('ret '+k); if(v.includes('fragrance')&&!p.ff) bad.push('ff '+k); if(s==='often'&&p.sens===0) bad.push('harsh '+k); if(p.p>({20:20,30:30}[bu]??1e9)) (bad.over??=[]).push(p.id+' '+k); }
  if(g.includes('tone')&&s==='often'&&P.treat?.pick.id==='rt') bad.push('retinol for sensitive '+k);
}
console.log(n,'people; problems:',bad.length,bad.slice(0,8)); console.log('over budget picks:',(bad.over||[]).length,[...new Set((bad.over||[]).map(x=>x.split(' ')[0]))],(bad.over||[]).slice(0,4)); console.log('never picked first:',M.PRODUCTS.filter(p=>!use[p.id]).map(p=>p.id)); console.log(use);
const D=new Date(2026,11,26), F=new Date(2026,11,25);
for(const [t,A] of Object.entries({'dry, sensitive, redness':{feel:'dry',sens:'often',goals:['redness','dry'],shave:'no',avoid:['fragrance','retinol'],own:['none'],budget:'20'},'oily teen, breakouts':{feel:'oily',sens:'rarely',goals:['breakouts'],shave:'some',avoid:['none'],own:['wash'],budget:'any'},'balanced, simple':{feel:'balanced',sens:'rarely',goals:['simple'],shave:'beard',avoid:['none'],own:['none'],budget:'30'},'combo, tone':{feel:'combo',sens:'rarely',goals:['tone','shine'],shave:'most',avoid:['none'],own:['none'],budget:'30'}})){ M.S.a=A; const P=M.plan(); console.log('\n'+t,'|',M.bill(P)); for(const i of Object.values(P)) console.log('  ',i.slot,i.own?'(own)':'',i.pick.b,i.pick.n,'$'+i.pick.p,'| alts',i.alts.map(x=>x.id).join(','),'\n      ',M.because(i)); console.log('   Fri night',M.steps('pm',F).join(' > '),'| Sat night',M.steps('pm',D).join(' > '),'| morning',M.steps('am',D).join(' > ')); }
