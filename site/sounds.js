/* The player of the page: pictures that are painted from the sounds, and the sounds themselves. */
{
const DEFAULT=document.querySelector("script[data-default]").dataset.default,$=i=>document.getElementById(i),SETS=[
["endless-rise","The endless rise","Glass. One impossible staircase: twelve steps up, a chord for each side of the logo, and you land on the note you left."],
["silk","Silk","Cloth and silk strings. The Silk wallpaper read from left to right like sheet music: height is pitch, light is loudness."],
["four-notes","Four notes","Felt piano and a few people humming. The tune says the name: im, POS, si, ble."]],
EV=[["startup","Startup"],["notify","Notification","For alerts and messages",["Three quick steps up. The next alert carries on from there.","Two strings a third apart open wide, where the folds cross.","The tune without its first note, so it says “possible”."]],
["error","Error","Something went wrong",["Two steps exactly half a circle apart. Some people hear it rise, others hear it fall.","A thread snags, and the strings close onto each other.","A hummed “mm-mm”, the way a person says no."]],
["recycle","Recycle Bin","A file is thrown away",["The steps tumble away downward and never land.","The cloth slides off the edge with a soft swish.","The four notes fall and bounce like wooden balls."]],
["click","Click","Very quiet, best left off by default",["One glass step, damped at once.","A fingertip on stretched silk.","One key, barely touched."]],
["shutdown","Shutdown","The desktop closes",["The same stairs, walked down as the light goes.","The wallpaper read backwards, right to left.","The tune backwards, which brings it home to rest."]]],
ORDER=["startup","notify","click","recycle","error","shutdown"],NAME=Object.fromEntries(EV.map(e=>[e[0],e[1]])),SN=Object.fromEntries(SETS.map(s=>[s[0],s[1]])),
PLAY='<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1l10 6-10 6z"/></svg>',
secs=(s,e)=>PICTURES[s][e].d.toFixed(1)+" s",
pic=(s,e)=>`<button class="pic" data-s="${s}" data-e="${e}" aria-pressed="false" aria-label="Play ${NAME[e]}, ${SN[s]}"><canvas></canvas><span>${PLAY}<i style="font-style:normal">${e=="startup"?"Startup, ":""}${secs(s,e)}</i></span></button>`;
const row=(s,e)=>`<button class="row" data-s="${s}" data-e="${e}" aria-pressed="false" aria-label="Play ${NAME[e]}, ${SN[s]}"><svg class="on" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1l10 6-10 6z"/></svg><svg class="off" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2h10v10H2z"/></svg><span>${NAME[e]}</span><small>${secs(s,e)}</small></button>`;
$("sets").innerHTML=SETS.map(([s,n,t])=>`<article class="set" data-s="${s}">${pic(s,"startup")}<h2>${n}${s==DEFAULT?"<i>Default</i>":""}</h2><p>${t}</p><button class="big" data-all="${s}">Play all six in a row</button><ul class="more" aria-label="The other five sounds of ${n}">${EV.slice(1).map(([e])=>`<li>${row(s,e)}</li>`).join("")}</ul></article>`).join("");
$("events").innerHTML=EV.slice(1).map(([e,n,w,d])=>`<div class="ev"><div><div><h3>${n}</h3><p class="soft">${w}</p></div><button class="line" data-row="${e}">Compare all three</button></div>${SETS.map(([s,sn],i)=>`<div class="cell" data-s="${s}">${pic(s,e)}<p><b>${sn}</b>${d[i]}</p></div>`).join("")}</div>`).join("")
+`<div class="ev" style="border:0;padding-bottom:0"><div><div><h3>Startup, side by side</h3><p class="soft">The first thing people hear</p></div><button class="line" data-row="startup">Compare all three</button></div></div>`;
// pictures: painted once dim and once bright; the bright one is revealed as the sound plays
const art=new Map;
document.querySelectorAll(".pic").forEach(b=>{const {s,e}=b.dataset,P=PICTURES[s][e],raw=atob(P.p),cs=getComputedStyle(b),a=cs.getPropertyValue("--p").split(",").map(Number),q=cs.getPropertyValue("--q").split(",").map(Number),
c=document.createElement("canvas");c.width=P.w;c.height=P.h;const x=c.getContext("2d");if(!x)return;const im=x.createImageData(P.w,P.h);
for(let i=0;i<raw.length;i++){const v=raw.charCodeAt(i)/255,m=Math.min(1,v*1.5),w=Math.max(0,v-.72)/.28;for(let k=0;k<3;k++)im.data[i*4+k]=(q[k]+(a[k]-q[k])*m)*(1-w)+255*w;im.data[i*4+3]=255*Math.min(1,v*1.35)}
x.putImageData(im,0,0);art.set(b,c)});
function paint(b,f=-1){const c=art.get(b);if(!c)return;const v=b.firstChild,r=Math.min(2,devicePixelRatio||1),W=Math.round(v.clientWidth*r),H=Math.round(v.clientHeight*r);if(!W)return;if(v.width!=W||v.height!=H){v.width=W;v.height=H}
const x=v.getContext("2d");x.clearRect(0,0,W,H);x.globalAlpha=f<0?.92:.38;x.drawImage(c,0,0,W,H);if(f>=0){x.globalAlpha=1;const p=Math.min(1,f);x.drawImage(c,0,0,c.width*p||1,c.height,0,0,W*p||1,H);x.fillStyle="#fff";x.fillRect(W*p,0,2*r,H)}}
const sized=new ResizeObserver(seen=>seen.forEach(x=>paint(x.target)));art.forEach((_,b)=>{paint(b);sized.observe(b)});
// player
// one sound is asked for, and the one after it; what is stopped before it arrived is given up and asked for again at the next press
let ctx,gain,run=0,node=null;const kept=new Map,going=new Map,url=(s,e,q)=>`/sounds/${s}/${q}/${e}.wav`;
const load=(s,e,q)=>{const u=url(s,e,q);if(!kept.has(u)){const c=new AbortController,late=setTimeout(()=>c.abort(),60000),mine=fetch(u,{signal:c.signal}).then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()}).then(b=>ctx.decodeAudioData(b)).catch(x=>{if(kept.get(u)==mine)kept.delete(u);throw x}).finally(()=>{clearTimeout(late);if(going.get(u)==c)going.delete(u)});going.set(u,c);kept.set(u,mine)}return kept.get(u)};
const STILL=matchMedia("(prefers-reduced-motion:reduce)"),quality=()=>$("q-os").checked?"os-format":"masters",level=()=>($("vol").value/80)**2,wait=ms=>new Promise(r=>setTimeout(r,ms)),
awake=async()=>{if(ctx.state!="running")await Promise.race([ctx.resume(),wait(4000)]).catch(()=>{});return ctx.state=="running"},
fail=(me,why)=>{if(me==run){stop();$("now").textContent=why}},LOST="That sound didn't load. Press it again.",HELD="The browser holds the sound back. Press again.";
function stop(){run++;going.forEach((c,u)=>{c.abort();kept.delete(u)});going.clear();try{node&&node.stop()}catch{}node=null;document.querySelectorAll("[data-e][aria-pressed=true]").forEach(b=>{b.setAttribute("aria-pressed","false");paint(b)});$("stop").disabled=true}
async function play(list,gap=450){stop();const me=run;
 if(!ctx){ctx=new(window.AudioContext||window.webkitAudioContext)();gain=ctx.createGain();gain.connect(ctx.destination);ctx.onstatechange=()=>{if(node&&ctx.state!="running")fail(run,HELD)}}
 const up=awake();gain.gain.value=level();$("stop").disabled=false;
 for(const [i,[s,e]] of list.entries()){let buf;const q=quality();$("now").textContent=(list.length>1?`${i+1} of ${list.length}: `:"")+`${SN[s]}, ${NAME[e].toLowerCase()}`;
  try{buf=await load(s,e,q)}catch{return fail(me,LOST)}
  if(!await up)return fail(me,HELD);if(me!=run)return;if(list[i+1])load(...list[i+1],q).catch(()=>{});const b=document.querySelector(`.pic[data-s="${s}"][data-e="${e}"]`),press=on=>document.querySelectorAll(`[data-s="${s}"][data-e="${e}"]`).forEach(x=>x.setAttribute("aria-pressed",on)),n=node=ctx.createBufferSource();n.buffer=buf;n.connect(gain);const t0=ctx.currentTime+.02;n.start(t0);press(true);
  const tick=()=>{if(me!=run||node!=n)return;if(STILL.matches)return paint(b);paint(b,Math.max(0,(ctx.currentTime-t0)/buf.duration));requestAnimationFrame(tick)};tick();
  await new Promise(r=>n.onended=r);if(me!=run)return;press(false);node=null;paint(b);if(i<list.length-1)await wait(gap);if(me!=run)return}
 $("stop").disabled=true;$("now").textContent=list.length>1?"Finished.":$("now").textContent}
// five copies of one file, each started as the last step of the one before rings on
async function climb(){play([]);const me=run,q=quality(),up=awake();$("stop").disabled=false;$("now").textContent="The endless rise, one alert five times";let buf;
 try{buf=await load("endless-rise","notify",q)}catch{return fail(me,LOST)}
 if(!await up)return fail(me,HELD);if(me!=run)return;const bus=ctx.createGain();bus.gain.value=.8;bus.connect(gain);const t0=ctx.currentTime+.03;let last;
 for(let i=0;i<5;i++){last=ctx.createBufferSource();last.buffer=buf;last.connect(bus);last.start(t0+i*.36)}
 node={stop(){bus.disconnect()}};last.onended=()=>{if(me==run){node=null;$("stop").disabled=true;$("now").textContent="Finished."}}}
document.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b)return;const d=b.dataset;
 if(b.id=="stop"){stop();$("now").textContent="Stopped."}
 else if(b.id=="again")climb();
 else if(d.all)play(ORDER.map(e=>[d.all,e]),500);
 else if(d.row)play(SETS.map(s=>[s[0],d.row]),600);
 else if(d.e){if(b.getAttribute("aria-pressed")=="true"){stop();$("now").textContent="Stopped."}else play([[d.s,d.e]])}});
document.addEventListener("keydown",ev=>{if(ev.key=="Escape"&&!$("stop").disabled){stop();$("now").textContent="Stopped."}});
$("vol").oninput=()=>{if(gain)gain.gain.value=level()};
}
