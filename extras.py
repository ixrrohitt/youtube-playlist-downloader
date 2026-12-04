# [upgrade-v6]
# [fix-v7]
# [upgrade-v5]
# [upgrade-v3]
"""
extras.py: front-end add-on for webapp.py (keep it next to webapp.py).

  * WATCH: stream any link in an in-page player (no download). Quality menu inside the player,
    audio is ALWAYS the best stream (video + audio are separate streams kept in sync).
  * DOWNLOADS dock: start as many downloads as you like, each with its own progress,
    PAUSE / RESUME, CANCEL and save links. Survives a page refresh.
"""
from __future__ import annotations

CSS = r"""
#dock{position:fixed;top:76px;right:16px;width:min(390px,92vw);max-height:calc(100vh - 150px);z-index:22;display:none;flex-direction:column;border-radius:22px;background:var(--sf);box-shadow:var(--out);overflow:hidden}
#dock.on{display:flex}#dock.min #dl2{display:none}
#dh{display:flex;gap:10px;align-items:center;padding:12px 16px;cursor:pointer;font:800 11px ui-sans-serif;letter-spacing:.2em;user-select:none}
#dh span{margin-left:auto;color:var(--ac2)}
#dl2{overflow-y:auto;padding:0 10px 10px;display:flex;flex-direction:column;gap:8px;scrollbar-width:thin}
.jb{flex-shrink:0;padding:10px 12px;border-radius:16px;background:#08080c;box-shadow:inset 3px 3px 8px #000,inset -2px -2px 6px rgba(255,255,255,.04);animation:pin .7s var(--e) backwards}
.jt{display:flex;gap:8px;align-items:center}
.jt b{flex:1;min-width:0;font:700 12.5px ui-sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.jt em{font:900 13px ui-sans-serif;font-style:normal;color:#7fe3ff}
.jbar{height:6px;border-radius:9px;background:#050508;margin:8px 0 6px;overflow:hidden}
.jbar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#7c5cff,#00e5ff);transition:width .5s}
.jb.pa .jbar i{background:#ffb020}.jb.ok .jbar i{background:#2bff9a}.jb.er .jbar i{background:#ff6b8a}
.js{color:var(--mu);font:500 11px ui-sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ja{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
.ja button,.ja a{border:0;border-radius:99px;padding:7px 14px;background:var(--sf);box-shadow:var(--out);color:var(--tx);font:700 11px ui-sans-serif;letter-spacing:.08em;cursor:pointer;text-decoration:none;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ja button:active{box-shadow:var(--in)}.ja .x{color:#ff6b8a}
.jd{display:none;margin-top:10px}.jb.open .jd{display:block}
.jsp{width:100%;height:34px;display:block}
.jst{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;text-align:center;margin:6px 0 8px}
.jst small{display:block;color:var(--mu);font:600 9px ui-sans-serif;letter-spacing:.1em;text-transform:uppercase}
.jst b{font:800 12px ui-sans-serif;font-variant-numeric:tabular-nums}
.jrw{display:flex;flex-direction:column;gap:6px;max-height:220px;overflow-y:auto;scrollbar-width:thin}
.jr{padding:7px 9px;border-radius:12px;background:#050508;box-shadow:inset 2px 2px 6px #000,inset -1px -1px 4px rgba(255,255,255,.04)}
.jr1{display:flex;gap:8px;align-items:center}
.jn{flex:1;min-width:0;font:700 11.5px ui-sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.jp{font:900 12px ui-sans-serif;color:#7fe3ff}
.jr2{color:var(--mu);font:500 10.5px ui-sans-serif;margin:2px 0 5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.jc{width:100%;height:8px;display:block}
.prow button.on{color:var(--ac2)}
#pv::cue{background:rgba(0,0,0,.72);color:#fff;font:600 1.15em ui-sans-serif}
.cd .pw{flex:0 0 26px;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:10px;color:var(--ac2);box-shadow:var(--out)}
.cd .pw:hover{color:#fff}
#pl{position:fixed;inset:0;z-index:70;background:rgba(0,0,0,.92);display:none;align-items:center;justify-content:center}
#pl.on{display:flex}
#pbox{position:relative;width:min(1200px,100vw);max-height:100vh;aspect-ratio:16/9;background:#000;border-radius:18px;overflow:hidden;box-shadow:0 30px 90px #000,0 0 0 1px rgba(124,92,255,.25)}
#pbox:fullscreen{width:100vw;height:100vh;border-radius:0;aspect-ratio:auto}
#pbox:-webkit-full-screen{width:100vw;height:100vh;border-radius:0;aspect-ratio:auto}
#pv{width:100%;height:100%;background:#000;object-fit:contain;display:block}
#ptl{position:absolute;top:0;left:0;right:0;padding:16px 70px 30px 18px;font:700 15px ui-sans-serif;background:linear-gradient(#000a,transparent);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;transition:opacity .4s;pointer-events:none}
#psp{position:absolute;left:50%;top:50%;width:52px;height:52px;margin:-26px;border-radius:50%;border:3px solid rgba(255,255,255,.15);border-top-color:var(--ac2);animation:psp .8s linear infinite;display:none;pointer-events:none}
#psp.on{display:block}@keyframes psp{to{transform:rotate(360deg)}}
#pbig{position:absolute;left:50%;top:50%;width:76px;height:76px;margin:-38px;border-radius:50%;border:0;background:rgba(11,11,16,.7);color:#fff;font-size:30px;cursor:pointer;display:none}
#pbox.paused:not(.load) #pbig{display:block}
.pctl{position:absolute;left:0;right:0;bottom:0;padding:34px 16px 12px;background:linear-gradient(transparent,#000c);transition:opacity .4s}
#pbox.idle:not(.paused) .pctl,#pbox.idle:not(.paused) #ptl{opacity:0}
#pbox.idle:not(.paused){cursor:none}
.pseek{position:relative;height:16px;cursor:pointer;touch-action:none}
.pseek::before{content:"";position:absolute;left:0;right:0;top:6px;height:4px;border-radius:9px;background:rgba(255,255,255,.18)}
.pseek i{position:absolute;left:0;top:6px;height:4px;border-radius:9px;width:0}
.pbuf{background:rgba(255,255,255,.3)}.pfill{background:linear-gradient(90deg,#7c5cff,#00e5ff)}
.pseek:hover i{top:5px;height:6px}
.prow{display:flex;align-items:center;gap:4px;margin-top:4px;font:600 12.5px ui-sans-serif}
.prow button{background:none;border:0;color:#fff;font:700 14px ui-sans-serif;padding:7px 10px;border-radius:10px;cursor:pointer;min-width:38px}
.prow button:hover{background:rgba(255,255,255,.12)}
.prow .gap{flex:1}.prow input[type=range]{width:84px;accent-color:#00e5ff}
.pmenu{position:absolute;right:14px;bottom:72px;min-width:210px;padding:8px;border-radius:16px;background:rgba(11,11,16,.96);box-shadow:var(--out);display:none;z-index:2}
.pmenu{max-height:62%;overflow-y:auto}.pmenu.on{display:block}.pmenu h6{margin:8px 12px 2px;font:800 10px ui-sans-serif;letter-spacing:.16em;color:var(--mu)}.pmenu .mt{font:500 11px ui-sans-serif;color:var(--mu);font-style:normal;margin-left:6px}
.pmenu button{display:flex;width:100%;justify-content:space-between;gap:16px;background:none;border:0;color:var(--tx);padding:9px 12px;border-radius:10px;font:600 13px ui-sans-serif;cursor:pointer}
.pmenu button:hover{background:rgba(255,255,255,.08)}.pmenu button.on{color:var(--ac2)}
.pmenu small{display:block;color:var(--mu);font:500 11px ui-sans-serif;padding:6px 12px 2px}
@media(max-width:640px){#pbox{border-radius:0}.prow input[type=range]{display:none}}

#dock{border-radius:24px;box-shadow:var(--out),0 0 0 1px rgba(124,92,255,.14)}
#dh{padding:14px 18px;font:800 11px ui-sans-serif;letter-spacing:.22em}
#dh span{padding:3px 10px;border-radius:99px;background:#050508;box-shadow:inset 2px 2px 5px #000,inset -1px -1px 3px rgba(255,255,255,.05);letter-spacing:.06em;font-size:10.5px}
#dh span:empty{display:none}
.jb{position:relative;overflow:hidden;padding:14px 14px 12px;border-radius:18px}
.jb .glow{position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,transparent,#7c5cff,#00e5ff,#ff3d9a,transparent);background-size:200% 100%;animation:jbg 2.2s linear infinite}
@keyframes jbg{to{background-position:-200% 0}}
.jb.pa .glow,.jb.er .glow{animation:none;background:linear-gradient(90deg,transparent,#ffb020,transparent)}
.jb.ok .glow{animation:none;background:linear-gradient(90deg,transparent,#2bff9a,transparent)}
.jb .ic{display:flex;gap:2px;align-items:flex-end;height:18px;width:18px;flex:0 0 18px}
.jb .ic i{flex:1;border-radius:2px;background:linear-gradient(180deg,#00e5ff,#7c5cff);height:30%;animation:jbe 1s ease-in-out infinite}
.jb .ic i:nth-child(2){animation-delay:.18s}.jb .ic i:nth-child(3){animation-delay:.36s}
@keyframes jbe{50%{height:100%}}
.jb.pa .ic i,.jb.er .ic i{animation:none;height:50%;background:#ffb020}
.jb.ok .ic i{animation:none;height:100%;background:#2bff9a}
.jt em{font:900 22px/1 ui-sans-serif;letter-spacing:-.03em;font-variant-numeric:tabular-nums;background:linear-gradient(120deg,#7c5cff,#00e5ff);-webkit-background-clip:text;background-clip:text;color:transparent}
.jb.ok .jt em{background:none;-webkit-text-fill-color:#2bff9a;color:#2bff9a}
.jb.er .jt em{background:none;-webkit-text-fill-color:#ff6b8a;color:#ff6b8a}
.jbar{height:10px;border-radius:99px;margin:10px 0 9px;box-shadow:inset 2px 2px 5px #000,inset -1px -1px 4px rgba(255,255,255,.05)}
.jbar i{border-radius:99px;background:linear-gradient(90deg,#7c5cff,#00e5ff,#7c5cff);background-size:200% 100%;animation:jbf 1.6s linear infinite}
@keyframes jbf{to{background-position:-200% 0}}
.jb.pa .jbar i,.jb.er .jbar i{animation:none}
.jb.ok .jbar i{animation:none;background:linear-gradient(90deg,#16c784,#2bff9a)}
.jch{display:flex;gap:6px;flex-wrap:wrap}
.jch span{padding:3px 10px;border-radius:99px;background:#050508;box-shadow:inset 2px 2px 5px #000,inset -1px -1px 3px rgba(255,255,255,.05);font:700 10.5px ui-sans-serif;color:#cfd2ff;font-variant-numeric:tabular-nums}
.jch span:empty{display:none}
.js{margin-top:7px}
.jr{animation:pin .5s var(--e) backwards}
.jbar i,.jb .ic i{will-change:transform}
@media(prefers-reduced-motion:reduce){.jb .glow,.jb .ic i,.jbar i{animation:none}}
"""

HTML = r"""
<div id="dock"><div id="dh"><b>DOWNLOADS</b><span id="dn"></span><i>&#9662;</i></div><div id="dl2"></div></div>
<div id="pl"><div id="pbox" class="paused">
 <video id="pv" playsinline></video><audio id="pa" preload="auto"></audio>
 <div id="ptl"></div><div id="psp"></div><button id="pbig" aria-label="play">&#9654;</button>
 <div class="pmenu" id="pmq"></div><input type="file" id="psf" accept=".srt,.vtt,.txt" hidden>
 <div class="pctl"><div class="pseek" id="pseek"><i class="pbuf" id="pbuf"></i><i class="pfill" id="pfill"></i></div>
  <div class="prow"><button id="ppl">&#9654;</button><span id="ptm">0:00 / 0:00</span><span class="gap"></span>
   <button id="pmu">&#128266;</button><input type="range" id="pvol" min="0" max="1" step=".02" value="1">
   <button id="pcc" title="captions">CC</button><button id="psd">1&times;</button><button id="pq">Auto</button><button id="pfs">&#9974;</button><button id="pcl">&#10005;</button></div></div>
</div></div>
"""

JS = r"""
(()=>{"use strict";
const X=window.__5D;if(!X)return;
const {S,$,$$,esc,api,sleep,phase,toast,fmtS,fmtE,selIdx,refreshLib,reset,rng,fb}=X;
const J=(p,b)=>api(p,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b)});
const tm=s=>{s=Math.max(0,s|0);const h=s/3600|0,m=(s%3600)/60|0,x=s%60;return(h?h+":"+String(m).padStart(2,"0"):m)+":"+String(x).padStart(2,"0")};

/* ================= downloads dock: many jobs at once, pause / resume, live details ================= */
const dock=$("#dock"),dl2=$("#dl2"),JB=new Map();
if(matchMedia("(max-width:700px)").matches)dock.classList.add("min");
$("#dh").onclick=()=>dock.classList.toggle("min");
function dockUpd(){const n=[...JB.values()].filter(u=>!u.fin).length;$("#dn").textContent=n?n+" active":JB.size?"finished":"";dock.classList.toggle("on",JB.size>0)}
function spark(cv,h){
 const w=cv.clientWidth,hh=34;if(!w)return;
 const dpr=Math.min(devicePixelRatio||1,2);cv.width=Math.round(w*dpr);cv.height=Math.round(hh*dpr);
 const g=cv.getContext("2d");g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,w,hh);
 if(h.length<2)return;
 const mx=Math.max(...h,1)*1.15,st=w/59,x0=w-(h.length-1)*st;
 g.beginPath();h.forEach((v,i)=>{const x=x0+i*st,y=hh-2-(v/mx)*(hh-6);i?g.lineTo(x,y):g.moveTo(x,y)});
 g.strokeStyle="#00e5ff";g.lineWidth=1.6;g.lineJoin="round";g.stroke();
 g.lineTo(w,hh);g.lineTo(x0,hh);g.closePath();
 const gr=g.createLinearGradient(0,0,0,hh);gr.addColorStop(0,"rgba(124,92,255,.45)");gr.addColorStop(1,"rgba(124,92,255,0)");
 g.fillStyle=gr;g.fill()}
function cells(cv,x){
 const w=cv.clientWidth,h=8;if(!w)return;
 const dpr=Math.min(devicePixelRatio||1,2);cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);
 const g=cv.getContext("2d");g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,w,h);
 const done=x.state==="done";
 if(x.cells&&x.cells.length){
  const n=x.cells.length,gap=n>60?1:2,cw=Math.max(1,(w-gap*(n-1))/n),act=new Set(x.act||[]);
  for(let c=0;c<n;c++){
   const f=(done?100:x.cells[c])/100,px=c*(cw+gap);
   g.fillStyle="rgba(255,255,255,.07)";g.fillRect(px,0,cw,h);
   if(f>0){g.fillStyle=done?"#16c784":"hsl("+(258-c/n*70)+",95%,62%)";g.fillRect(px,0,cw*f,h)}
   if(act.has(c)&&!done){g.strokeStyle="rgba(0,229,255,.7)";g.strokeRect(px+.5,.5,Math.max(1,cw-1),h-1)}}}
 else{
  const f=done?1:Math.min(1,x.size?(x.bytes||0)/x.size:(x.frac||0));
  g.fillStyle="rgba(255,255,255,.07)";g.fillRect(0,0,w,h);g.fillStyle=done?"#16c784":"#7c5cff";g.fillRect(0,0,w*f,h)}}
function detail(u,j){
 const it=j.items||[];let sz=0,rc=0;it.forEach(x=>{if(x.size){sz+=x.size;rc+=x.bytes||0}});
 u.q("[data-s=sp]").textContent=u.paused?"paused":fmtS(j.speed);
 u.q("[data-s=et]").textContent=u.paused?"\u2014":fmtE(j.eta);
 u.q("[data-s=rc]").textContent=sz?fb(rc)+" / "+fb(sz):"\u2014";
 u.q("[data-s=cn]").textContent=j.workers?(j.live||0)+"/"+j.workers:(j.live?String(j.live):"\u2014");
 spark(u.q(".jsp"),u.hist);
 const box=u.q(".jrw"),seen=new Set();
 for(const x of it){
  seen.add(x.key);let r=u.rows.get(x.key);
  if(!r){const el=document.createElement("div");el.className="jr";
   el.innerHTML='<div class="jr1"><span class="jn"></span><b class="jp">0%</b></div><div class="jr2"></div><canvas class="jc"></canvas>';
   box.appendChild(el);r={el,n:el.querySelector(".jn"),p:el.querySelector(".jp"),s:el.querySelector(".jr2"),c:el.querySelector(".jc")};u.rows.set(x.key,r)}
  r.n.textContent=x.name;
  const fr=x.size?(x.bytes||0)/x.size:(x.frac||0),st=x.state;
  r.p.textContent=st==="done"?"100%":Math.floor(Math.min(99.9,fr*100))+"%";
  r.s.textContent=st==="resolve"?"Resolving direct links\u2026":st==="process"?(x.note||"Merging / converting\u2026"):st==="done"?"Ready"+(x.size?" \u00b7 "+fb(x.size):""):st==="err"?"Failed":u.paused?"Paused":(x.size?fb(x.bytes||0)+" / "+fb(x.size)+" \u00b7 ":"")+fmtS(x.speed)+(x.live?" \u00b7 "+x.live+" conn":"")+(x.engine==="std"?" \u00b7 standard":" \u00b7 turbo");
  cells(r.c,x)}
 for(const [k,r] of [...u.rows])if(!seen.has(k)){r.el.remove();u.rows.delete(k)}}
function addJob(id,title){
 if(JB.has(id))return;
 const d=document.createElement("div");d.className="jb";
 d.innerHTML='<i class="glow"></i><div class="jt"><span class="ic"><i></i><i></i><i></i></span><b></b><em>0%</em></div><div class="jbar"><i></i></div><div class="jch"><span data-c="sp">starting</span><span data-c="et"></span><span data-c="n"></span></div><div class="js">starting\u2026</div><div class="ja"><button data-a="p">\u275a\u275a PAUSE</button><button data-a="d">\u25be DETAILS</button><button class="x" data-a="c">\u2715 CANCEL</button></div><div class="jd"><canvas class="jsp"></canvas><div class="jst"><div><small>speed</small><b data-s="sp">\u2014</b></div><div><small>time left</small><b data-s="et">\u2014</b></div><div><small>received</small><b data-s="rc">\u2014</b></div><div><small>connections</small><b data-s="cn">\u2014</b></div></div><div class="jrw"></div></div>';
 d.querySelector("b").textContent=title||"download";
 dl2.prepend(d);
 const u={id,el:d,fin:false,paused:false,arm:0,open:false,hist:[],rows:new Map(),last:null,q:k=>d.querySelector(k)};
 JB.set(id,u);dockUpd();dock.classList.remove("min");
 const pb=u.q("[data-a=p]"),cb=u.q("[data-a=c]"),db=u.q("[data-a=d]");
 pb.onclick=async()=>{pb.disabled=true;try{await J("/api/pause",{job_id:id,paused:!u.paused})}catch(e){toast(e.message)}pb.disabled=false};
 db.onclick=()=>{u.open=!u.open;d.classList.toggle("open",u.open);db.textContent=u.open?"\u25b4 HIDE":"\u25be DETAILS";if(u.open&&u.last)detail(u,u.last)};
 cb.onclick=async()=>{if(!u.arm){u.arm=1;cb.textContent="TAP AGAIN";setTimeout(()=>{u.arm=0;cb.textContent="\u2715 CANCEL"},2500);return}
  try{await J("/api/cancel",{job_id:id})}catch(e){toast(e.message)}};
 pollJob(u)}
function endJob(u,cls,err,links){
 u.fin=true;u.paused=false;u.el.classList.remove("pa");
 {const c=u.q("[data-c=sp]");if(c)c.textContent=cls==="ok"?"\u2713 complete":"failed";const e2=u.q("[data-c=et]");if(e2)e2.textContent=""}u.el.classList.add(cls);
 u.q(".jt em").textContent=cls==="ok"?"\u2713":"!";u.q(".jbar i").style.width="100%";
 const a=u.q(".ja"),db=u.q("[data-a=d]");
 if(cls==="ok"){u.q(".js").textContent=links.length?"Ready \u00b7 tap to save":"Nothing came out \u2014 check the log";
  a.innerHTML=links.map(x=>'<a href="'+esc(x.url)+'" download>\u2b07 '+esc(x.name)+" \u00b7 "+x.size_mb+" MB</a>").join("");
  phase("done");setTimeout(()=>phase("idle"),50);refreshLib()}
 else{u.q(".js").textContent=err;a.innerHTML=""}
 const x=document.createElement("button");x.className="x";x.textContent="\u2715";x.title="dismiss";
 x.onclick=()=>{JB.delete(u.id);u.el.remove();dockUpd()};a.appendChild(x);
 if(db&&u.last&&u.last.items&&u.last.items.length){const b=document.createElement("button");b.textContent=u.open?"\u25b4 HIDE":"\u25be DETAILS";
  b.onclick=()=>{u.open=!u.open;u.el.classList.toggle("open",u.open);b.textContent=u.open?"\u25b4 HIDE":"\u25be DETAILS";if(u.open)detail(u,u.last)};a.insertBefore(b,x)}
 dockUpd()}
async function pollJob(u){
 let fails=0;
 for(;;){
  await sleep(u.paused?1500:700);if(!JB.has(u.id))return;
  let j;
  try{j=await api("/api/job/"+u.id);fails=0}
  catch(e){if(++fails>=6||/unknown job/.test(e.message)){endJob(u,"er",/unknown job/.test(e.message)?"Job lost \u2014 server restarted?":"Lost connection to the server");return}continue}
  u.paused=!!j.paused;u.last=j;u.hist.push(u.paused?0:(j.speed||0));if(u.hist.length>60)u.hist.shift();
  const t=Math.max(1,j.total_items||1),d=j.completed_items||0;
  const pct=j.status==="done"?100:Math.min(99,(d+(j.current_pct||0)/100)/t*100);
  u.q(".jt em").textContent=Math.floor(pct)+"%";u.q(".jbar i").style.width=pct+"%";
  u.el.classList.toggle("pa",u.paused);
  {const c=k=>u.q("[data-c="+k+"]");
   c("sp").textContent=u.paused?"\u275a\u275a paused":"\u2193 "+fmtS(j.speed);
   c("et").textContent=u.paused?"":"eta "+fmtE(j.eta);
   c("n").textContent=Math.min(d,t)+" / "+t+" files"+(j.live?" \u00b7 "+j.live+" conn":"")}
  const pb=u.q("[data-a=p]");
  if(pb){pb.textContent=u.paused?"\u25b6 RESUME":"\u275a\u275a PAUSE";pb.style.display=(u.paused||/^Download/i.test(j.stage||""))?"":"none"}
  u.q(".js").textContent=u.paused?"Paused \u00b7 "+(j.current_file||"")
   :(j.stage||j.status)+" \u00b7 "+fmtS(j.speed)+" \u00b7 eta "+fmtE(j.eta)+" \u00b7 "+Math.min(d,t)+"/"+t+(j.current_file?" \u00b7 "+j.current_file:"");
  if(u.open)detail(u,j);
  if(j.status==="done"){endJob(u,"ok",null,j.links||[]);return}
  if(j.status==="error"){endJob(u,"er",j.error||"Download failed");return}
  if(j.status==="cancelled"){toast("Download cancelled");JB.delete(u.id);u.el.remove();dockUpd();return}}}

/* the main Download button now only ADDS a job and returns you to the paste screen */
$("#goD").addEventListener("click",async e=>{
 e.stopImmediatePropagation();e.preventDefault();
 const p=S.probe,ix=selIdx();if(!p)return;
 if(!ix.length){toast("pick at least one");return}
 let urls,pi="";
 if(p.mode==="playlist"){urls=[p.urls[0]];pi=rng(ix)}else urls=ix.map(i=>p.videos[i].url).filter(Boolean);
 try{
  const {job_id}=await J("/api/download",{mode:p.mode,media_type:S.media,audio_q:S.aq,resolution:S.res,urls,playlist_items:pi,total_items:ix.length,title:p.title,cookies_file:S.cookie});
  addJob(job_id,p.title+(ix.length>1?" ("+ix.length+")":""));
  toast("Added to downloads \u2014 paste the next link");reset()}
 catch(err){toast(err.message)}
},true);
api("/api/jobs").then(r=>(r.jobs||[]).forEach(j=>addJob(j.id,j.title))).catch(()=>{});

/* ================= watch without downloading (server ffmpeg -> fragmented MP4) ================= */
const wb=document.createElement("button");wb.className="pill";wb.textContent="\u25b6 WATCH";wb.title="stream without downloading";
$("#back").before(wb);
wb.onclick=()=>{const p=S.probe;if(!p)return;watch(p.videos[selIdx()[0]||0]||p.videos[0],p.title)};
function watch(v,ft){const u=(v&&v.url)||(S.probe&&S.probe.urls[0]);if(!u)return;P.retried=false;openPlayer(u,(v&&v.title)||ft||"",false,0)}
new MutationObserver(()=>{$$("#cards .cd").forEach((c,i)=>{if(c.querySelector(".pw"))return;
 const b=document.createElement("i");b.className="pw";b.textContent="\u25b6";b.title="watch";
 b.onclick=e=>{e.stopPropagation();const v=S.probe&&S.probe.videos[i];if(v)watch(v)};c.appendChild(b)})}).observe($("#cards"),{childList:true});

const pbox=$("#pbox"),pv=$("#pv"),pl=$("#pl"),mq=$("#pmq");
const pa0=$("#pa");if(pa0)pa0.remove();
const P={W:null,sep:false,q:0,ai:0,ab:"320",off:0,wantH:0,url:"",title:"",vol:1,mut:false,spd:1,tk:0,iv:0,hide:0,retried:false,cd:0};
const SPD=[1,1.25,1.5,2,.75],isOn=()=>pl.classList.contains("on");
const fsEl=()=>document.fullscreenElement||document.webkitFullscreenElement;
const abs=()=>P.off+(pv.currentTime||0);
function caps(){const t={avc1:"avc1.640028",vp9:"vp09.00.10.08",av1:"av01.0.08M.08",hevc:"hvc1.1.6.L93.B0"};
 return Object.keys(t).filter(k=>pv.canPlayType('video/mp4; codecs="'+t[k]+'"')!=="")}
function vol(){pv.volume=P.vol;pv.muted=P.mut;$("#pmu").textContent=(P.mut||!P.vol)?"\ud83d\udd07":"\ud83d\udd0a"}
function spin(on){pbox.classList.toggle("load",on);$("#psp").classList.toggle("on",on)}
function play(){const p=pv.play();if(p&&p.catch)p.catch(()=>{})}
const toggle=()=>{pv.paused?play():pv.pause()};
function wake(){pbox.classList.remove("idle");clearTimeout(P.hide);P.hide=setTimeout(()=>pbox.classList.add("idle"),2600)}
function pickQ(vs){
 const lim=P.wantH||1e9;let k=-1;vs.forEach((v,i)=>{if((v.h||0)<=lim)k=i});if(k<0)k=0;
 if(!P.wantH&&vs[k].enc&&vs[k].h>1080){let j=-1;vs.forEach((v,i)=>{if(!v.enc)j=i});if(j>=0&&vs[j].h>=720)k=j}
 return k}
async function openPlayer(url,title,fresh,at){
 const tk=++P.tk;
 pl.classList.add("on");P.url=url;if(title)P.title=title;$("#ptl").textContent=P.title;
 pv.pause();pv.removeAttribute("src");pv.load();spin(true);mq.classList.remove("on");wake();
 let W;
 try{W=await J("/api/watch",{url,cookies_file:S.cookie,fresh:!!fresh,caps:caps().join(",")})}
 catch(e){if(tk!==P.tk)return;closePlayer();toast(e.message.slice(0,100));return}
 if(tk!==P.tk)return;
 P.W=W;P.sep=!!W.sep;P.ai=0;P.q=pickQ(W.videos);P.cc=-1;P.cues=[];clearCues();$("#pcc").classList.remove("on");
 if(W.title){P.title=W.title;$("#ptl").textContent=W.title}
 vol();load(at||0,true);
 clearInterval(P.iv);P.iv=setInterval(tick,250)}
function load(at,go){
 const W=P.W,q=W.videos[P.q],p=new URLSearchParams({v:q.token,ss:at.toFixed(2),vc:q.enc?"enc":"copy",ab:P.ab});
 const a=W.audios[P.ai];
 if(a){if(W.amux)p.set("am",a.idx);else if(P.sep)p.set("a",a.token)}
 P.off=at;spin(true);
 pv.src="/api/play?"+p.toString();pv.defaultPlaybackRate=pv.playbackRate=P.spd;
 if(P.cc!==-1&&P.cues.length)applyCues(at);
 if(go)pv.addEventListener("canplay",()=>play(),{once:true});
 $("#pq").textContent=q.label;menu()}
function seek(t){
 const d=P.W&&P.W.duration;t=Math.max(0,d?Math.min(d-1,t):t);const r=t-P.off;
 if(r>=0)for(let i=0;i<pv.buffered.length;i++)if(pv.buffered.start(i)<=r&&r<pv.buffered.end(i)-1){pv.currentTime=r;return}
 load(t,!pv.paused||pv.ended)}
const tt=pv.addTextTrack("captions","Captions","und");tt.mode="disabled";P.cc=-1;P.cues=[];
function clearCues(){while(tt.cues&&tt.cues.length)tt.removeCue(tt.cues[0])}
function applyCues(at){clearCues();for(const c of P.cues){const s=c.s+P.cd,x=c.e+P.cd;if(x>at){try{tt.addCue(new VTTCue(Math.max(0,s-at),x-at,c.t))}catch(_){}}}}
function parseCues(t){
 const tp=s=>{const m=s.trim().match(/(?:(\d+):)?(\d+):(\d+)[.,](\d+)/);return m?(+(m[1]||0))*3600+(+m[2])*60+(+m[3])+(+("0."+m[4])):0};
 const raw=[];
 for(const b of t.replace(/\r/g,"").split(/\n\n+/)){
  const ls=b.split("\n"),i=ls.findIndex(l=>l.includes("-->"));if(i<0)continue;
  const ab=ls[i].split("-->"),s=tp(ab[0]),e=tp(ab[1].trim().split(" ")[0]);
  const txt=ls.slice(i+1).map(x=>x.replace(/<[^>]+>/g,"").replace(/&nbsp;/g," ").replace(/&lt;/g,"<").replace(/&gt;/g,">").replace(/&amp;/g,"&").trim()).filter(Boolean).join("\n");
  if(txt&&e-s>=.06)raw.push({s,e,t:txt})}   // 10 ms placeholder cues of auto-captions are dropped
 raw.sort((a,b)=>a.s-b.s);
 for(let k=0;k<raw.length-1;k++)if(raw[k+1].s>raw[k].s&&raw[k+1].s<raw[k].e)raw[k].e=raw[k+1].s;   // never overlap
 return raw}
async function setCC(i){
 P.cc=i;clearCues();P.cues=[];
 if(i<0){tt.mode="disabled";$("#pcc").classList.remove("on");menu();return}
 try{const r=await fetch("/api/sub?t="+P.W.subs[i].token);if(!r.ok)throw 0;P.cues=parseCues(await r.text());if(!P.cues.length)throw 0}
 catch(_){toast("Captions not available");P.cc=-1;tt.mode="disabled";menu();return}
 applyCues(abs());tt.mode="showing";$("#pcc").classList.add("on");menu()}
$("#pcc").onclick=e=>{e.stopPropagation();if(P.cc!==-1)setCC(-1);else if(P.W&&P.W.subs&&P.W.subs.length)setCC(0);else $("#psf").click()};
$("#psf").onchange=async e=>{
 const f=e.target.files[0];e.target.value="";if(!f)return;
 const c=parseCues(await f.text());if(!c.length){toast("Couldn't read that subtitle file");return}
 P.cues=c;P.cc=999;applyCues(abs());tt.mode="showing";$("#pcc").classList.add("on");toast("Subtitles loaded");menu()};
function menu(){
 const W=P.W;if(!W)return;
 let h="<h6>VIDEO</h6>"+W.videos.map((v,i)=>[v,i]).reverse().map(([v,i])=>'<button data-k="v" data-i="'+i+'" class="'+(i===P.q?"on":"")+'"><span>'+esc(v.label)+(v.codec?'<i class="mt">'+esc(v.codec)+(v.enc?" \u00b7 re-encode":"")+"</i>":"")+"</span><span>"+(v.size?fb(v.size):"")+"</span></button>").join("");
 if(W.audios.length>1)h+="<h6>AUDIO LANGUAGE / TRACK</h6>"+W.audios.map((a,i)=>'<button data-k="a" data-i="'+i+'" class="'+(i===P.ai?"on":"")+'"><span>'+esc(a.label)+(i===0?'<i class="mt">default</i>':"")+"</span></button>").join("");
 h+="<h6>CAPTIONS</h6>"+'<button data-k="c" data-i="-1" class="'+(P.cc===-1?"on":"")+'"><span>Off</span></button>'+(W.subs||[]).map((s,i)=>'<button data-k="c" data-i="'+i+'" class="'+(i===P.cc?"on":"")+'"><span>'+esc(s.label)+"</span></button>").join("")+'<button data-k="f" class="'+(P.cc===999?"on":"")+'"><span>Load subtitle file\u2026</span></button>';
 h+="<h6>AUDIO OUTPUT</h6>"+[["320","AAC 320k"],["256","AAC 256k"],["192","AAC 192k"],["128","AAC 128k"],["orig","Original (no re-encode)"]].map(([k,l])=>'<button data-k="b" data-i="'+k+'" class="'+(k===P.ab?"on":"")+'"><span>'+l+"</span></button>").join("");
 const a0=W.audios[P.ai];
 h+="<small>"+(a0?"Audio: "+esc(a0.label)+(a0.abr?". Sites rarely store more than ~160 kbps, so 320k avoids extra loss but cannot add detail.":"."):"Audio comes with the stream.")+"</small>";
 mq.innerHTML=h}
mq.onclick=e=>{
 const b=e.target.closest("button");if(!b||!P.W)return;
 const k=b.dataset.k,i=b.dataset.i;
 if(k==="c"){mq.classList.remove("on");setCC(+i);return}
 if(k==="f"){mq.classList.remove("on");$("#psf").click();return}
 if(k==="v"){P.q=+i;P.wantH=P.W.videos[+i].h||0}else if(k==="a")P.ai=+i;else P.ab=i;
 mq.classList.remove("on");load(abs(),!pv.paused)};
pv.addEventListener("play",()=>{pbox.classList.remove("paused");$("#ppl").textContent="\u275a\u275a"});
pv.addEventListener("pause",()=>{pbox.classList.add("paused");$("#ppl").textContent="\u25b6"});
pv.addEventListener("waiting",()=>spin(true));
pv.addEventListener("playing",()=>spin(false));
pv.addEventListener("canplay",()=>spin(false));
pv.addEventListener("error",()=>{
 if(!isOn()||!pv.getAttribute("src"))return;
 if(!P.retried){P.retried=true;toast("Stream hiccup \u2014 refreshing\u2026");openPlayer(P.url,P.title,true,abs())}
 else{toast("Playback failed \u2014 check the server console");spin(false)}});
function tick(){
 if(!isOn())return;
 const d=(P.W&&P.W.duration)||0,t=abs();
 $("#pfill").style.width=d?Math.min(100,t/d*100)+"%":"0";
 let b=0;for(let i=0;i<pv.buffered.length;i++)if(pv.buffered.start(i)<=(pv.currentTime||0)+.5)b=pv.buffered.end(i);
 $("#pbuf").style.width=d?Math.min(100,(P.off+b)/d*100)+"%":"0";
 $("#ptm").textContent=tm(t)+(d?" / "+tm(d):"")}
function closePlayer(){
 P.tk++;clearInterval(P.iv);clearTimeout(P.hide);pl.classList.remove("on");
 pv.pause();pv.removeAttribute("src");pv.load();P.W=null;mq.classList.remove("on");
 if(fsEl())(document.exitFullscreen||document.webkitExitFullscreen).call(document)}
function fs(){if(fsEl())(document.exitFullscreen||document.webkitExitFullscreen).call(document);else(pbox.requestFullscreen||pbox.webkitRequestFullscreen).call(pbox)}
const sk=$("#pseek");let sd=false,sf=0;
const sfrac=e=>{const r=sk.getBoundingClientRect();return Math.min(1,Math.max(0,(e.clientX-r.left)/r.width))};
sk.addEventListener("pointerdown",e=>{sd=true;sk.setPointerCapture(e.pointerId);sf=sfrac(e);$("#pfill").style.width=sf*100+"%"});
sk.addEventListener("pointermove",e=>{if(sd){sf=sfrac(e);$("#pfill").style.width=sf*100+"%"}});
sk.addEventListener("pointerup",()=>{if(sd&&P.W&&P.W.duration)seek(sf*P.W.duration);sd=false});
sk.addEventListener("pointercancel",()=>{sd=false});
$("#ppl").onclick=toggle;$("#pbig").onclick=toggle;pv.onclick=toggle;pv.ondblclick=fs;$("#pfs").onclick=fs;$("#pcl").onclick=closePlayer;
pl.onclick=e=>{if(e.target===pl)closePlayer()};
$("#pmu").onclick=()=>{P.mut=!P.mut;vol()};
$("#pvol").oninput=e=>{P.vol=+e.target.value;P.mut=false;vol()};
$("#psd").onclick=()=>{P.spd=SPD[(SPD.indexOf(P.spd)+1)%SPD.length];pv.defaultPlaybackRate=pv.playbackRate=P.spd;$("#psd").textContent=P.spd+"\u00d7"};
$("#pq").onclick=e=>{e.stopPropagation();mq.classList.toggle("on")};
document.addEventListener("click",e=>{if(!e.target.closest("#pmq,#pq"))mq.classList.remove("on")});
pbox.addEventListener("pointermove",wake);pbox.addEventListener("pointerdown",wake);
document.addEventListener("keydown",e=>{
 if(!isOn()||e.ctrlKey||e.metaKey||e.altKey)return;
 const k=e.key;let h=true;
 if(k===" "||k==="k")toggle();
 else if(k==="ArrowRight"||k==="l")seek(abs()+(k==="l"?10:5));
 else if(k==="ArrowLeft"||k==="j")seek(abs()-(k==="j"?10:5));
 else if(k==="ArrowUp"||k==="ArrowDown"){P.vol=Math.min(1,Math.max(0,P.vol+(k==="ArrowUp"?.05:-.05)));$("#pvol").value=P.vol;vol()}
 else if(k==="m"){P.mut=!P.mut;vol()}
 else if(k==="["||k==="]"){P.cd+=k==="]"?.25:-.25;if(P.cues.length)applyCues(abs());toast("Caption delay "+(P.cd>0?"+":"")+P.cd.toFixed(2)+"s  ( [ earlier  ] later )")}
 else if(k==="f")fs();
 else if(k==="Escape"){if(!fsEl())closePlayer()}
 else h=false;
 if(h){e.preventDefault();e.stopPropagation();wake()}},true);
})();
"""


def html_tag() -> str:
    return "<style>" + CSS + "</style>" + HTML + "<script>" + JS + "</script>"
