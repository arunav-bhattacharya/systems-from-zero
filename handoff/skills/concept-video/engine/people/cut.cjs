// cut.cjs OUT file.png ...    each picture with some whole people on a clear background -> single figures OUT/NAME-1.webp ... (860 px high) and OUT/list.json:
//                             size, where the feet stand (fx) and the middle of the head (hx), both in parts of the width. A name with "@left" (bank@left.png): these people look to the left
// cut.cjs OUT --place file.png ...    a picture of a whole page (person in a place) -> OUT/places/NAME.webp, 2560x1440
const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');let [out,...F]=process.argv.slice(2);const place=F[0]==='--place';if(place)F=F.slice(1);
(async()=>{fs.mkdirSync(out+(place?'/places':''),{recursive:true});const b=await chromium.launch({channel:'chrome'}),p=await b.newPage(),url=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64'),put=(f,u)=>{const B=Buffer.from(u.split(',')[1],'base64');fs.writeFileSync(f,B);return Math.round(B.length/1024)};
if(place){for(const f of F){const u=await p.evaluate(async u=>{const i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=2560;c.height=1440;const x=c.getContext('2d');x.imageSmoothingQuality='high';x.fillStyle='#fff';x.fillRect(0,0,2560,1440);x.drawImage(i,0,0,2560,1440);return c.toDataURL('image/webp',.92)},url(f));const n=path.basename(f,'.png');console.log(n,put(`${out}/places/${n}.webp`,u)+' kB')}await b.close();return}
const LF=out+'/list.json',L=fs.existsSync(LF)?JSON.parse(fs.readFileSync(LF)):{};
for(const f of F){const [k,side]=path.basename(f,'.png').split('@');const r=await p.evaluate(async u=>{const i=new Image();i.src=u;await i.decode();const W=i.width,H=i.height,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');x.drawImage(i,0,0);const I=x.getImageData(0,0,W,H),d=I.data;
 for(let q=3;q<d.length;q+=4)if(d[q]<14)d[q]=0;x.putImageData(I,0,0);                       // faint dust in the clear background
 const on=(X,y)=>d[(y*W+X)*4+3]>90,col=new Array(W).fill(0);for(let y=0;y<H;y++)for(let X=0;X<W;X++)if(on(X,y))col[X]++;
 let R=[],s=-1;for(let X=0;X<=W;X++){const o=X<W&&col[X]>2;if(o&&s<0)s=X;if(!o&&s>=0){R.push([s,X]);s=-1}}
 for(let j=1;j<R.length;j++)if(R[j][0]-R[j-1][1]<14){R[j-1][1]=R[j][1];R.splice(j,1);j--}
 const out=[];for(const [a,e] of R.filter(q=>q[1]-q[0]>120)){let t=H,m=0,f0=e,f1=a,hs=0,hn=0;for(let y=0;y<H;y++)for(let X=a;X<e;X++)if(on(X,y)){if(y<t)t=y;if(y>m)m=y}
  for(let X=a;X<e;X++){for(let y=Math.round(m-(m-t)*.09);y<=m;y++)if(on(X,y)){if(X<f0)f0=X;if(X>f1)f1=X}for(let y=t;y<t+(m-t)*.11;y++)if(on(X,y)){hs+=X;hn++}}
  const P=4,w=e-a+2*P,h=m-t+1+2*P,S=860/h,o=document.createElement('canvas');o.width=Math.round(w*S);o.height=860;const g=o.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(c,a-P,t-P,w,h,0,0,o.width,860);
  out.push({u:o.toDataURL('image/webp',.88),w:o.width,h:860,fx:+(((f0+f1)/2-a+P)/w).toFixed(4),hx:+((hs/hn-a+P)/w).toFixed(4)})}return out},url(f));
 const kb=r.map((q,i)=>put(`${out}/${k}-${i+1}.webp`,q.u));L[k]=r.map(q=>({w:q.w,h:q.h,fx:q.fx,hx:q.hx,...(side==='left'?{left:1}:{})}));console.log(k,r.length+' figures',kb.join(' ')+' kB')}
fs.writeFileSync(LF,JSON.stringify(L,Object.keys(L).sort().concat(['w','h','fx','hx','left']),0));await b.close()})().catch(e=>{console.log(String(e));process.exit(1)});
