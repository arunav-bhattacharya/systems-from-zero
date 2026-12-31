// tools.cjs TOOL WORK [arg]: the checks and the stills of a deck, in Google Chrome. cv.py runs it.
//   err     each step that stops with an error (for example a word that the sentence does not have)
//   fit     the time that each sentence needs for its walks and drawings, against the time that it has -> pads.json
//   fade    each object must be half visible soon after its word, on the clock of the render
//   check   each sentence at its end: text size, text on text, a card on a text, the frame edge, a drawing outside the frame
//   objects a sheet with every 3D object and its name -> objects.png
//   stills  "1.3,2.6" or "all" -> stills/SS-BB.png (step and sentence, both from 1)
const {chromium}=require('playwright-core'),fs=require('fs'),[,,tool,W,arg]=process.argv,DECK_URL='file://'+W+'/deck.html';let b,bad=0;
// every movement at its end, and two frames drawn: so a busy computer does not change what the tool sees
const rest=p=>p.evaluate(()=>{document.getAnimations().forEach(a=>{try{a.finish()}catch(e){}});return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
const times=()=>{const f=W+'/clip/timeline.json';return JSON.parse(fs.readFileSync(tool==='stills'&&!fs.existsSync(f)?W+'/draft.json':f)).scenes};      // draft.json: the sentences without a voice
const TOOLS={
async err(){const p=await b.newPage();const er=[];p.on('pageerror',e=>er.push(String(e)));await p.goto(DECK_URL);await p.waitForFunction(()=>window.READY,{timeout:2500}).catch(()=>{});console.log([...new Set(er)].join('\n')||'no error');bad=er.length;},
async fit(){const T=times(),pads={},rows=[],jobs=T.map((_,i)=>i),GAP=.7;
await Promise.all(Array.from({length:4},async()=>{for(let s;(s=jobs.shift())!==undefined;){const p=await b.newPage({viewport:{width:1280,height:720}});await p.goto(DECK_URL,{waitUntil:'networkidle'});await p.waitForFunction(()=>window.READY);
for(let k=1;k<=T[s].lines.length;k++){const need=await p.evaluate(([s,k])=>{document.getAnimations().forEach(a=>{if(!(a instanceof CSSTransition))a.finish()});const old=new Set(document.getAnimations());DECK.set(s,k,true);
const w=Math.max(0,...document.getAnimations().filter(a=>!old.has(a)&&!(a instanceof CSSTransition)&&a.playState==='running').map(a=>a.effect.getTiming().duration));
const ps=[...document.querySelectorAll('#s'+s+' .part')],d=Math.max(0,...ps.filter(e=>+e.dataset.on===k).map(e=>+e.dataset.wait+(e.classList.contains('draw')?1000:500))),n=Math.max(0,...ps.map(e=>(e.dataset.now.split(' ').filter(x=>+x.split(':')[0]===k)[0]||'').split(':')[1]).filter(Boolean).map(x=>+x+400));return{w,d,n}},[s,k]);
const l=T[s].lines[k-1],has=l.end-l.start+(k<T[s].lines.length?GAP:1.4),t=Math.max(need.w,need.d,need.n)/1000+(k<T[s].lines.length?.3:.9),more=Math.max(0,t-has);if(more>.04){pads[`${s+1}.${k}`]=Math.ceil(more*10)/10;rows.push(`${s+1}.${k} needs ${t.toFixed(1)} s (walk ${(need.w/1000).toFixed(1)}, drawing ${(need.d/1000).toFixed(1)}, highlight ${(need.n/1000).toFixed(1)}), has ${has.toFixed(1)}`)}}await p.close()}}));
fs.writeFileSync(W+'/pads.json',JSON.stringify(pads,null,1));console.log(rows.sort((a,b)=>parseFloat(a)-parseFloat(b)).join('\n')||'every picture has the time that it needs');},
async fade(){const T=times(),late=[];let seen=0;const jobs=T.map((s,i)=>i);
 async function one(i){const p=await b.newPage({viewport:{width:1280,height:720}});await p.addInitScript({path:__dirname+'/video/driver.js'});await p.goto(DECK_URL);await p.evaluate(()=>document.fonts.ready);
  const r=await p.evaluate(([i,s])=>{const out=[];let n=0;const L=s.lines,t0=1000;__ve.tick(0);__ve.tick(t0);DECK.set(i,0,false);
   for(let q=0;q<L.length;q++){const at=t0+(L[q].start-s.start)*1000,end=t0+((q+1<L.length?L[q+1].start:s.end)-s.start)*1000;__ve.tick(at);DECK.set(i,q+1,true);__ve.tick(at+1);
    const ps=[...document.querySelectorAll('#s'+i+' .part')].filter(g=>+g.dataset.on===q+1&&+g.dataset.off>q+1&&!/plain/.test(g.getAttribute('class'))).map(g=>({g,w:+g.dataset.wait||0,t:null}));n+=ps.length;
    for(let t=at+50;t<end;t+=50){__ve.tick(t);for(const x of ps)if(x.t===null&&+getComputedStyle(x.g).opacity>=.5)x.t=t-at}
    for(const x of ps){const d=x.t===null?null:x.t-x.w;if(d===null||d>750)out.push((i+1)+'.'+(q+1)+' '+(x.g.textContent.trim().slice(0,30)||'(picture)')+': wait '+Math.round(x.w)+', '+(d===null?'NEVER half visible':'half visible '+Math.round(d)+' ms after'))}}
   return {out,n}},[i,T[i]]);late.push([i,r.out]);seen+=r.n;await p.close()}
 await Promise.all([0,1,2,3].map(async()=>{while(jobs.length)await one(jobs.shift())}));
 const o=late.sort((a,b)=>a[0]-b[0]).flatMap(x=>x[1]);console.log(o.join('\n'));console.log(seen+' objects, '+o.length+' too late');bad=o.length},
async check(){const N=times().map(s=>s.lines.length),out=[],er=[],jobs=N.map((_,i)=>i);let min=99,texts=0;
await Promise.all(Array.from({length:6},async()=>{for(let s;(s=jobs.shift())!==undefined;){const p=await b.newPage({viewport:{width:1280,height:720}});p.on('pageerror',e=>er.push(s+1+': '+e));
await p.goto(DECK_URL,{waitUntil:'networkidle'});await p.addStyleTag({content:'*{transition-duration:0s!important;transition-delay:0s!important}'});await p.waitForFunction(()=>window.READY,{timeout:9000}).catch(()=>er.push('step '+(s+1)+' not ready'));
for(let k=0;k<=N[s];k++){await p.evaluate(([s,k])=>DECK.set(s,k,false),[s,k]);await rest(p);
// a drawing outside the frame, also before the first sentence: a walk that lost its place goes to the top left corner
(await p.evaluate(s=>{const svg=document.getElementById('s'+s),vis=e=>{let o=1;for(let x=e;x&&x!==svg;x=x.parentNode)o*=+getComputedStyle(x).opacity;return o>.05},o=new Set();svg.querySelectorAll('.part path,.part rect,.part circle,.part ellipse,.part text').forEach(e=>{const r=e.getBoundingClientRect();if((r.width||r.height)&&(r.left<-2||r.top<-2||r.right>1282||r.bottom>722)&&vis(e)){const g=e.closest('[id]');o.add('outside the frame: '+(g&&g!==svg?g.id+' ':'')+(e.closest('.part').textContent.trim().slice(0,30)||'(picture)'))}});return[...o]},s)).forEach(x=>out.push(`${s+1}.${k} ${x}`));
if(!k)continue;
const r=await p.evaluate(s=>{const svg=document.getElementById('s'+s),vis=e=>{let o=1;for(let x=e;x&&x!==svg;x=x.parentNode)o*=+getComputedStyle(x).opacity;return o>.05},bx=e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]},T=[],C=[],all=[...svg.querySelectorAll('text,rect.card,rect.sheet,path.card,rect.bad')],bad=[];
let mn=99;all.forEach((e,i)=>{if(!vis(e)||e.classList.contains('sign')||(e.tagName==='text'&&!e.textContent.trim()))return;const b=bx(e);if(e.tagName==='text'){const m=e.getScreenCTM(),f=parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.a,m.b);mn=Math.min(mn,f);if(f<19.9)bad.push('small '+f.toFixed(1)+' '+e.textContent);const h=(b[3]-b[1])*.22;T.push({i,t:e.textContent,b:[b[0],b[1]+h,b[2],b[3]-h],e});if(b[0]<80||b[2]>1200||b[1]<24||b[3]>646)bad.push('edge '+e.textContent+' '+b.map(Math.round))}else{C.push({i,b,e});if(b[0]<80||b[2]>1206||b[3]>646)bad.push('card edge '+b.map(Math.round))}});
const hit=(a,b,g)=>Math.min(a[2],b[2])-Math.max(a[0],b[0])>g&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>g;
T.forEach((a,i)=>{T.slice(i+1).forEach(c=>{if(hit(a.b,c.b,1))bad.push('text on text: '+a.t+' | '+c.t)});C.forEach(c=>{if(c.i>a.i&&hit(a.b,c.b,1))bad.push('covered: '+a.t)})});
C.forEach((a,i)=>C.slice(i+1).forEach(c=>{const inn=(x,y)=>x[0]>=y[0]-1&&x[1]>=y[1]-1&&x[2]<=y[2]+1&&x[3]<=y[3]+1;if(hit(a.b,c.b,1)&&!inn(a.b,c.b)&&!inn(c.b,a.b)&&!(a.e.classList.contains('pile')&&c.e.classList.contains('pile')))bad.push('cards touch '+a.b.map(Math.round)+' | '+c.b.map(Math.round))}));
return{bad,mn,n:T.length}},s);min=Math.min(min,r.mn);texts+=r.n;r.bad.forEach(x=>out.push(`${s+1}.${k} ${x}`))}await p.close()}}));
console.log(`${N.reduce((a,b)=>a+b)} frames, ${texts} texts, smallest ${min.toFixed(1)} units`);console.log(er.concat(out.sort()).join('\n')||'no overlap, nothing small, nothing at the edge');bad=er.length+out.length;},
async objects(){const fs2=f=>fs.readFileSync(__dirname+'/js/'+f,'utf8'),p=await b.newPage({viewport:{width:1500,height:900}});await p.setContent('<body style="margin:0;background:#FBFAF7"></body>');for(const f of ['pro.js',...fs.readdirSync(__dirname+'/js').filter(f=>f.startsWith('objects-'))])await p.addScriptTag({content:fs2(f)});
if(arg)for(const f of arg.split(','))await p.addScriptTag({content:fs.readFileSync(f,'utf8')});
const h=await p.evaluate(()=>{const W=300,H=250,N=Object.keys(PRO.K).sort(),X={Lab:{tone:'navy'},House:{tone:'mint',sym:'cross'}},svg=document.createElementNS('http://www.w3.org/2000/svg','svg');const rows=Math.ceil(N.length/5);svg.setAttribute('width',1500);svg.setAttribute('height',rows*H);document.body.append(svg);svg.innerHTML='<defs>'+PRO.defs+'</defs>';
N.forEach((n,i)=>{const g=document.createElementNS('http://www.w3.org/2000/svg','g');svg.append(g);try{g.innerHTML=PRO.draw(n,0,0,1,X[n]||{tone:'teal'})}catch(e){g.innerHTML='<text>'+n+': '+e.message+'</text>'}const r=g.getBBox(),k=Math.min(1.6,(W-50)/r.width,(H-70)/r.height),cx=(i%5)*W+W/2,cy=Math.floor(i/5)*H+(H-30)/2;g.setAttribute('transform',`translate(${cx-k*(r.x+r.width/2)} ${cy-k*(r.y+r.height/2)}) scale(${k})`);const t=document.createElementNS('http://www.w3.org/2000/svg','text');t.setAttribute('x',cx);t.setAttribute('y',Math.floor(i/5)*H+H-12);t.setAttribute('text-anchor','middle');t.setAttribute('style','font:500 15px Nunito,sans-serif;fill:#1F2A44');t.textContent=n;svg.append(t)});return rows*H});
await p.setViewportSize({width:1500,height:h});await p.screenshot({path:W+'/objects.png'});console.log(W+'/objects.png')},
async stills(){const er=[];
const N=times().map(s=>s.lines.length);let want=arg==='all'?N.flatMap((n,i)=>Array.from({length:n},(_,k)=>[i+1,k+1])):arg.split(',').map(s=>s.split('.').map(Number));
fs.mkdirSync(W+'/stills',{recursive:true});const by={};want.forEach(([s,k])=>(by[s]=by[s]||[]).push(k));
const jobs=Object.entries(by);await Promise.all(Array.from({length:6},async()=>{for(let j;(j=jobs.shift());){const s=+j[0]-1,p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1});p.on('pageerror',e=>er.push(String(e)));
await p.goto(DECK_URL,{waitUntil:'networkidle'});await p.addStyleTag({content:'*{transition-duration:0s!important;transition-delay:0s!important}'});await p.waitForFunction(()=>window.READY,{timeout:3000}).catch(e=>er.push('step '+(s+1)+' not ready'));
for(let k=0;k<=Math.max(...j[1]);k++){await p.evaluate(([s,k])=>window.DECK&&DECK.set(s,k,false),[s,k]);if(j[1].includes(k)){await rest(p);await p.screenshot({path:`${W}/stills/${String(s+1).padStart(2,'0')}-${String(k).padStart(2,'0')}.png`});}}await p.close();}}));
if(er.length)console.log([...new Set(er)]);}
};
(async()=>{b=await chromium.launch({channel:'chrome'});try{await TOOLS[tool]()}finally{await b.close()}process.exit(bad?1:0)})().catch(e=>{console.log(String(e));process.exit(2)});
