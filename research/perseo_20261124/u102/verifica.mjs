import {readFileSync, writeFileSync, mkdirSync} from "node:fs";
import {resolve,dirname,join} from "node:path";
import {fileURLToPath} from "node:url";
import {gunzipSync} from "node:zlib";
import {createHash} from "node:crypto";

const MARKETS = ["EU","USA","TR"];
const END = "2026-11-02";
const clamp = (x,lo,hi) => Math.min(hi,Math.max(lo,x));
const avg = a => a.length ? a.reduce((x,y)=>x+y,0)/a.length : null;
const dot = (a,b) => a.reduce((s,x,j)=>s+x*b[j],0);
function solve(matrix,rhs) {
  const a=matrix.map((r,i)=>[...r,rhs[i]]);
  for(let i=0;i<a.length;i++){
    const q=a[i][i]; if(!(q>1e-12)) throw Error("nonpositive pivot");
    for(let k=i;k<=a.length;k++) a[i][k]/=q;
    for(let j=0;j<a.length;j++) if(j!==i){
      const f=a[j][i];for(let k=i;k<=a.length;k++) a[j][k]-=f*a[i][k];
    }
  }
  return a.map(row=>row.at(-1));
}
function ranks(x) {
  const ix=x.map((_,i)=>i).sort((a,b)=>x[a]-x[b]);
  const result=Array(x.length);
  for(let i=0;i<ix.length;){
    let j=i+1;while(j<ix.length&&x[ix[i]]===x[ix[j]])j++;
    for(let k=i;k<j;k++)result[ix[k]]=(i+j-1)/2;
    i=j;
  }
  return result;
}
// Count concordant + half tied predictions, excluding tied outcomes.
function concordance(rows,key,ykey="r",filter=null){
  let P=0,C=0;
  for(let i=1;i<rows.length;i++){
    const a=rows[i];
    for(let j=0;j<i;j++){
      const b=rows[j]; if(filter&&!filter(a,b))continue;
      if(a[ykey]===b[ykey])continue;
      const s=Math.sign(a[key]-b[key])*Math.sign(a[ykey]-b[ykey]);
      P++; C+=(1+s)/2;
    }
  }
  return P?C/P:null;
}
function geometry(blocks){
  const level=[0];for(const u of blocks)level.push(level.at(-1)+Math.log1p(u));
  let trough=3;for(let i=4;i<=6;i++)if(level[i]<level[trough])trough=i;
  if(trough!==4&&trough!==5)return null;
  let peak=0;for(let i=1;i<trough;i++)if(level[i]>level[peak])peak=i;
  const drop=level[peak]-level[trough],bounce=level[6]-level[trough];
  if(-Math.expm1(-drop)<.05||Math.expm1(bounce)<.02)return null;
  const ret=level.slice(1).map((v,i)=>v-level[i]),mu=avg(ret);
  const sd=Math.max(.005,Math.sqrt(avg(ret.map(v=>(v-mu)**2))));
  return [clamp(bounce/drop,0,2),6-trough-1,
          clamp((ret[5]-ret[4])/sd,-3,3),clamp((ret[0]+ret[1])/(sd*Math.sqrt(2)),-3,3)];
}
function features(returns,ticker,end){
  // The ten-session opening-to-opening intervals must be consecutive and fully observed.
  const path=[];
  for(let i=end-50;i<=end;i+=10){
    const value=returns.get(i)?.get(ticker); if(value===undefined)return undefined;
    path.push(value);
  }
  return geometry(path); // null = observable history, no qualifying rebound
}
function classifier(batches){
  let all=[],person=new Map(),W=0,sy=0,sx=Array(4).fill(0);
  for(const rows of batches){
    if(!rows.length)continue;
    const w=1/rows.length;
    for(const a of rows){
      W+=w;sy+=w*a.y; a.x.forEach((v,j)=>sx[j]+=w*v);
      all.push([a,w]);
      const own=person.get(a.ticker)||[0,0];own[0]++;own[1]+=a.y;person.set(a.ticker,own);
    }
  }
  if(W)sx=sx.map(v=>v/W);
  const rate=(1+sy)/(2+W), centerY=W?sy/W:.5;
  let G=Array.from({length:4},()=>Array(4).fill(0)),rhs=[0,0,0,0];
  for(const [a,w] of all){
    let x=a.x.map((v,j)=>v-sx[j]);
    for(let j=0;j<4;j++){rhs[j]+=w*x[j]*(a.y-centerY);for(let k=0;k<4;k++)G[j][k]+=w*x[j]*x[k];}
  }
  for(let j=0;j<4;j++)G[j][j]+=1+.1*W;
  const beta=solve(G,rhs);
  return (a)=>{
    const [n,h]=person.get(a.ticker)||[0,0];
    const prior=(h+12*rate)/(n+12);
    const p=clamp(prior+dot(beta,a.x.map((v,j)=>v-sx[j])),.01,.99);
    return {prior,p};
  };
}
function rankFit(batches){
  let W=0,sp=0,sy=0,pp=0,py=0;
  for(const batch of batches){
    if(!batch.length)continue;
    const w=1/batch.length;
    for(const a of batch){
      W+=w;sp+=w*a.p;sy+=w*a.residual;pp+=w*a.p*a.p;py+=w*a.p*a.residual;
    }
  }
  if(!W)return {mu:.5,beta:0,signed:0,indicator:0};
  const mu=sp/W;
  const signed=(py-mu*sy)/(pp-mu*sp+.04*W+1);
  return {mu,beta:Math.max(0,signed),signed,indicator:sy/(W+6)};
}
function prepare(input){
  const calendar=input.calendar.trim().split("\n");
  const index=new Map(calendar.map((d,i)=>[d,i]));
  const ret=new Map();
  for(const line of input.returns.trim().split("\n")){
    let [date,symbol,value]=line.split(",");const start=index.get(date),end=start+10;
    if(start===undefined||!calendar[end]||value===""||!isFinite(+value)||+value<=-1)throw Error("ten-session input "+date);
    if(!ret.has(end))ret.set(end,new Map());
    const row=ret.get(end);if(row.has(symbol))throw Error("duplicate ten-session ticker");row.set(symbol,+value);
  }
  const ends=Array.from(ret.keys()).sort((a,b)=>a-b);
  if(ends.some((e,i)=>i&&(e-ends[0])%10!==0))throw Error("misaligned grid");
  const monthly=new Map();
  for(const line of input.monthly.trim().split("\n")){
    const [date,end,ticker,ret1,score]=line.split(",");
    if(!index.has(date)||!score||!isFinite(+score))throw Error("monthly input");
    if(!monthly.has(date))monthly.set(date,new Map());
    if(monthly.get(date).has(ticker))throw Error("duplicate monthly ticker");
    monthly.get(date).set(ticker,{date,end,ticker,r:ret1===""?null:+ret1,base:+score});
  }
  return {calendar,index,ret,ends,monthly};
}
function run(input,cap=END){
  const {calendar,index,ret,ends,monthly}=prepare(input);
  const days=[...monthly.keys()].filter(d=>d<=cap).sort();
  const monthlyMetrics=[],events=[],signatures=[];
  let classQueue=[],rankQueue=[],classHist=[],rankHist=[];
  for(const date of days){
    const g=[...monthly.get(date).values()],end=g[0].end;
    if(g.some(a=>a.end!==end))throw Error("different month end");
    // Decisions are strictly before the current opening.
    while(classQueue.length&&classQueue[0].end<date)classHist.push(classQueue.shift().data);
    while(rankQueue.length&&rankQueue[0].end<date)rankHist.push(rankQueue.shift().data);
    const cf=classifier(classHist),rf=rankFit(rankHist),now=index.get(date);
    const last=ends.filter(e=>e<now).at(-1);
    let known=0,detected=0;
    for(const a of g){
      const x=last!==undefined&&now-last<=10?features(ret,a.ticker,last):undefined;
      a.shape=x!=null;
      if(x!==undefined)known++;
      a.enhanced=a.base;a.flag=a.base;a.both=a.base;a.signed=a.base;
      if(a.shape){
        detected++;a.x=x;Object.assign(a,cf(a));
        a.enhanced += rf.beta*(a.p-rf.mu);
        a.signed += rf.signed*(a.p-rf.mu);
        a.flag += rf.indicator;
        a.both = a.enhanced+rf.indicator;
      }
    }
    signatures.push([date,...g.map(a=>[a.ticker,a.shape,a.p??null,a.base,a.enhanced,a.signed])]);
    if(!end||end>cap)continue;
    const scored=g.filter(a=>a.r!==null);
    const rankY=ranks(scored.map(a=>a.r));
    scored.forEach((a,i)=>a.residual=(rankY[i]+.5)/scored.length-.5-a.base);
    const training=scored.filter(a=>a.shape);
    rankQueue.push({end,data:training});
    const next=monthly.get(end);
    const horizon=next?.values().next().value?.end||null;
    const classification=[];
    for(const a of g.filter(a=>a.shape)){
      const returns2=next?.get(a.ticker)?.r;
      let y=null,category="mancante";
      if(horizon&&horizon<=cap&&a.r!==null&&returns2!=null){
        const terminal=(1+a.r)*(1+returns2)-1;
        if(a.r>0&&terminal>0){y=1;category="duratura"}
        else if(terminal<=0){y=0;category="temporanea"}
        else category="tardiva";
      }
      events.push({date,ticker:a.ticker,p:a.p,prior:a.prior,category,y});
      if(y!==null)classification.push({ticker:a.ticker,x:a.x,y,p:a.p,prior:a.prior});
    }
    if(horizon&&horizon<=cap)classQueue.push({end:horizon,data:classification});
    const decile=new Set(g.slice().sort((a,b)=>b.base-a.base||((a.ticker>b.ticker)-(a.ticker<b.ticker))).slice(0,Math.ceil(g.length/10)).map(a=>a.ticker));
    const top=scored.filter(a=>decile.has(a.ticker));
    const result={date,end,n:g.length,real:scored.length,known,detected,observed:training.length,fit:classHist.filter(v=>v.length).length,coef:rf.beta,
      base:concordance(scored,"base"),enhanced:concordance(scored,"enhanced"),
      flag:concordance(scored,"flag"),both:concordance(scored,"both"),signed:concordance(scored,"signed"),
      eventP:concordance(training,"p"),eventBase:concordance(training,"base"),eventPrior:concordance(training,"prior"),
      topbase:concordance(top,"base"),topenh:concordance(top,"enhanced"),
      auc:concordance(classification,"p","y"),aucPrior:concordance(classification,"prior","y"),
      brier:avg(classification.map(a=>(a.p-a.y)**2)),brierPrior:avg(classification.map(a=>(a.prior-a.y)**2))};
    monthlyMetrics.push(result);
  }
  return {monthlyMetrics,events,signatures};
}

function pack(market, files, read){
  const paths=files.slice().sort(), u=paths.filter(p=>p.includes("/punteggi_"+market+"_"));
  const v=paths.filter(p=>p.includes("/"+market+"/previsioni_"));
  const cal=paths.find(p=>p.endsWith("/"+market+"/decisioni.csv.gz"));
  return {calendar:read(cal),returns:v.map(read).join("\n"),monthly:u.map(read).join("\n")};
}
function validate(input,m,cut="2024-06-28"){
  const res=run(input),cal=input.calendar.split("\n"),imax=cal.findLastIndex(d=>d<=cut),indices=new Map(cal.map((d,i)=>[d,i]));
  const prefix={calendar:cal.slice(0,imax+1).join("\n"),
    returns:input.returns.split("\n").filter(l=>indices.get(l.slice(0,10))+10<=imax).join("\n"),
    monthly:input.monthly.split("\n").filter(l=>l.slice(0,10)<=cut).map(l=>{
      const v=l.split(",");if(v[1]>cut){v[1]="";v[3]=""}return v.join(",");
    }).join("\n")};
  const replay=run(prefix,cut);
  const old=res.signatures.filter(x=>x[0]<=cut);
  if(JSON.stringify(old)!==JSON.stringify(replay.signatures))throw Error("truncated replay: "+m);
  const checkPairs=concordance([{r:0,p:0},{r:1,p:1},{r:2,p:1}],"p");
  if(Math.abs(checkPairs-5/6)>1e-12||res.monthlyMetrics.some(r=>r.base<0||r.enhanced>1))throw Error("pair metric");
  return res;
}
function summary(mm,ev){
  const mean=v=>v.length?v.reduce((s,x)=>s+x,0)/v.length:null;
  function paired(rows,a,b){
    const x=rows.map(r=>r[a]===null||r[b]===null?null:r[a]-r[b]),v=x.filter(z=>z!==null);
    if(!v.length)return {n:0,delta:null,low:null,high:null};
    const n=x.length,boot=[];let seed=102031;
    const random=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296};
    for(let k=0;k<5000;k++){
      let total=0,num=0;
      for(let j=0;j<n;j+=3){const s=Math.floor(random()*n);
        for(let l=0;l<3&&j+l<n;l++){const z=x[(s+l)%n];if(z!==null){total+=z;num++}}
      }
      if(num)boot.push(total/num);
    }
    boot.sort((a,b)=>a-b);
    const q=v=>{let t=v*(boot.length-1),lo=Math.floor(t),frac=t-lo;return boot[lo]+frac*(boot[Math.ceil(t)]-boot[lo])};
    return {n:v.length,delta:mean(v),low:q(.025),high:q(.975)};
  }
  const filters=Object.fromEntries(Array.from({length:7},(_,i)=>[String(2020+i),s=>s.startsWith(String(2020+i))]));
  filters.intero=()=>true;filters.sviluppo=s=>s<"2024";filters.verifica=s=>s>="2024";
  return Object.entries(filters).map(([period,keep])=>{
    const rows=mm.filter(r=>keep(r.date)),e=ev.filter(r=>keep(r.date));
    const metrics=(...keys)=>Object.fromEntries(keys.map(k=>[k,mean(rows.map(r=>r[k]).filter(z=>z!==null))]));
    const all=paired(rows,"enhanced","base"),top=paired(rows,"topenh","topbase"),ab=paired(rows,"both","flag"),
          brier=paired(rows,"brierPrior","brier"),auc=paired(rows,"auc","aucPrior");
    const count=k=>rows.reduce((s,r)=>s+r[k],0),classes=Object.fromEntries(["duratura","temporanea","tardiva","mancante"].map(c=>[c,e.filter(z=>z.category===c).length]));
    return {period,months:rows.length,n:count("n"),known:count("known"),real:count("real"),events:e.length,...classes,
      active:rows.filter(r=>r.observed>0&&r.coef>0).length,
      ...metrics("base","enhanced","topbase","topenh","flag","both","auc","aucPrior","brier","brierPrior","signed","eventBase","eventP","eventPrior"),
      all,top,ab,brierGain:brier,aucGain:auc,signedGain:paired(rows,"signed","base"),eventGain:paired(rows,"eventP","eventBase")};
  });
}
function csv(rows) {
  const keys=Object.keys(rows[0]);
  return [keys.join(","),...rows.map(r=>keys.map(k=>r[k]==null?"":String(r[k])).join(","))].join("\n")+"\n";
}
function flat(o){let res={};for(const [k,v] of Object.entries(o)){if(v&&typeof v==="object"){for(const [sub,x] of Object.entries(v))res[k+"_"+sub]=x}else res[k]=v}return res}

const here=dirname(fileURLToPath(import.meta.url));
const root=resolve(process.argv[2]||join(here,".."));
const output=resolve(process.argv[3]||join(here,"risultati"));
const manifest=new Map(readFileSync(join(here,"input.csv"),"utf8").trim().split("\n").slice(1).map(l=>l.split(",")));
function compact(path){
  const bytes=readFileSync(join(root,path));
  const sha=createHash("sha1").update("blob "+bytes.length+"\0").update(bytes).digest("hex");
  if(sha!==manifest.get(path))throw Error("unexpected input revision: "+path);
  const lines=gunzipSync(bytes).toString("utf8").trimEnd().split("\n");
  const columns=lines.shift().split(",");
  const fields=path.includes("/punteggi_")?["origine","fine","ticker","esito","neutra"]:
      path.includes("/decisioni.")?["date"]:["date","ticker","ret10"];
  const ids=fields.map(k=>columns.indexOf(k)); if(ids.includes(-1))throw Error("columns "+path);
  const rows=lines.map(l=>{const values=l.split(",");return ids.map(i=>values[i]).join(",")});
  return (fields.length===1?[...new Set(rows)]:rows).join("\n");
}
mkdirSync(output,{recursive:true});
const sums=[],months=[],events=[];
for(const market of MARKETS){
  const inputs=pack(market,[...manifest.keys()],compact);
  const result=validate(inputs,market);
  sums.push(...summary(result.monthlyMetrics,result.events).map(z=>flat({market,...z})));
  months.push(...result.monthlyMetrics.map(z=>({market,...z})));
  events.push(...result.events.map(z=>({market,...z})));
}
writeFileSync(join(output,"confronti.csv"),csv(sums));
writeFileSync(join(output,"mensili.csv"),csv(months));
writeFileSync(join(output,"episodi.csv"),csv(events));
