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
["shutdown","Shutdown","The desktop closes",["Down the stairs again, as the light goes.","The wallpaper read backwards, right to left.","The tune backwards, which brings it home to rest."]]],
ORDER=["startup","notify","click","recycle","error","shutdown"],NAME=Object.fromEntries(EV.map(e=>[e[0],e[1]])),SN=Object.fromEntries(SETS.map(s=>[s[0],s[1]])),
PLAY='<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1l10 6-10 6z"/></svg>',
secs=(s,e)=>PICTURES[s][e].d.toFixed(1)+" s",
pic=(s,e)=>`<button class="pic" data-s="${s}" data-e="${e}" aria-pressed="false" aria-label="Play ${NAME[e]}, ${SN[s]}"><canvas></canvas><span>${PLAY}<i style="font-style:normal">${e=="startup"?"Startup, ":""}${secs(s,e)}</i></span></button>`;
const row=(s,e)=>`<button class="row" data-s="${s}" data-e="${e}" aria-pressed="false" aria-label="Play ${NAME[e]}, ${SN[s]}"><svg class="on" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1l10 6-10 6z"/></svg><svg class="off" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2h10v10H2z"/></svg><span>${NAME[e]}</span><small>${secs(s,e)}</small></button>`;
$("sets").innerHTML=SETS.map(([s,n,t])=>`<article class="set" data-s="${s}">${pic(s,"startup")}<h2>${n}${s==DEFAULT?"<i>Default</i>":""}</h2><p>${t}</p><button class="big" data-all="${s}" aria-label="Play all six in a row: ${n}">Play all six in a row</button><ul class="more" aria-label="The other five sounds of ${n}">${EV.slice(1).map(([e])=>`<li>${row(s,e)}</li>`).join("")}</ul></article>`).join("");
$("events").innerHTML=EV.slice(1).map(([e,n,w,d])=>`<div class="ev"><div><div><h3>${n}</h3><p class="soft">${w}</p></div><button class="line" data-row="${e}" aria-label="Compare all three: ${n}">Compare all three</button></div>${SETS.map(([s,sn],i)=>`<div class="cell" data-s="${s}">${pic(s,e)}<p><b>${sn}</b>${d[i]}</p></div>`).join("")}</div>`).join("")
+`<div class="ev" style="border:0;padding-bottom:0"><div><div><h3>Startup, side by side</h3><p class="soft">The first thing people hear</p></div><button class="line" data-row="startup" aria-label="Compare all three: Startup">Compare all three</button></div></div>`;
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
const STILL=matchMedia("(prefers-reduced-motion:reduce)"),quality=()=>$("q-os").checked?"os-format":"masters",level=()=>($("vol").value/80)**2,glide=(g,to)=>{const t=ctx.currentTime+.1;g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(to,t,.01)},
// a sound is let go in a twentieth of a second: cut in the middle of a wave it would pop. On a busy computer the page sees the clock of the sound late, so the glide begins a tenth of a second ahead and the end comes well after it
voice=vol=>{const g=ctx.createGain();g.gain.value=vol;g.connect(gain);return{g,on:[],stop(){glide(g,0);this.on.forEach(n=>n.stop(ctx.currentTime+.4))}}},wait=ms=>new Promise(r=>setTimeout(r,ms)),
awake=async()=>{if(ctx.state!="running")await Promise.race([ctx.resume(),wait(4000)]).catch(()=>{});return ctx.state=="running"},
fail=(me,why)=>{if(me==run){stop();$("now").textContent=why}},LOST="That sound didn't load. Press it again.",HELD="The browser holds the sound back. Press again.";
function drop(){going.forEach((c,u)=>{c.abort();kept.delete(u)});going.clear()}
function stop(){run++;drop();try{node&&node.stop()}catch{}node=null;document.querySelectorAll("[data-e][aria-pressed=true]").forEach(b=>{b.setAttribute("aria-pressed","false");paint(b)});$("stop").disabled=true}
// every press begins here, because a browser lets a sound out only when a press asked for it
function begin(){stop();if(!ctx){ctx=new(window.AudioContext||window.webkitAudioContext)({latencyHint:"playback"});gain=ctx.createGain();gain.gain.value=level();gain.connect(ctx.destination);ctx.onstatechange=()=>{if(node&&ctx.state!="running")fail(run,HELD)}}
 awake();glide(gain,level());$("stop").disabled=false;return run}
// the sound in the quality that is chosen when it arrives, and a page that may play; nothing when the press is over
async function fetched(me,s,e){for(;;){const q=quality();let buf;try{buf=await load(s,e,q)}catch{if(me==run&&q!=quality())continue;return fail(me,LOST)}
 if(me!=run)return;if(!await awake())return fail(me,HELD);if(me!=run)return;if(q==quality())return buf}}
async function play(list,gap=450){const me=begin();
 for(const [i,[s,e]] of list.entries()){$("now").textContent=(list.length>1?`${i+1} of ${list.length}: `:"")+`${SN[s]}, ${NAME[e].toLowerCase()}`;
  const buf=await fetched(me,s,e);if(!buf)return;if(list[i+1])load(...list[i+1],quality()).catch(()=>{});
  const b=document.querySelector(`.pic[data-s="${s}"][data-e="${e}"]`),press=on=>document.querySelectorAll(`[data-s="${s}"][data-e="${e}"]`).forEach(x=>x.setAttribute("aria-pressed",on)),n=ctx.createBufferSource(),v=node=voice(1);n.buffer=buf;n.connect(v.g);v.on.push(n);const t0=ctx.currentTime+.02;n.start(t0);press(true);
  const tick=()=>{if(me!=run||node!=v)return;if(STILL.matches)return paint(b);paint(b,Math.max(0,(ctx.currentTime-(ctx.outputLatency||0)-t0)/buf.duration));requestAnimationFrame(tick)};tick();
  await new Promise(r=>n.onended=r);if(me!=run)return;press(false);node=null;paint(b);if(i<list.length-1)await wait(gap);if(me!=run)return}
 $("stop").disabled=true;if(list.length>1)$("now").textContent="Finished."}
// five copies of one file, each started as the last step of the one before rings on
async function climb(){const me=begin();$("now").textContent="The endless rise, one alert five times";
 const buf=await fetched(me,"endless-rise","notify");if(!buf)return;const v=node=voice(.8),t0=ctx.currentTime+.03;let last;
 for(let i=0;i<5;i++){last=ctx.createBufferSource();last.buffer=buf;last.connect(v.g);v.on.push(last);last.start(t0+i*.36)}
 last.onended=()=>{if(me==run){node=null;$("stop").disabled=true;$("now").textContent="Finished."}}}
document.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b)return;const d=b.dataset;
 if(b.id=="stop"){stop();$("now").textContent="Stopped."}
 else if(b.id=="again")climb();
 else if(d.all)play(ORDER.map(e=>[d.all,e]),500);
 else if(d.row)play(SETS.map(s=>[s[0],d.row]),600);
 else if(d.e){if(b.getAttribute("aria-pressed")=="true"){stop();$("now").textContent="Stopped."}else play([[d.s,d.e]])}});
document.addEventListener("keydown",ev=>{if(ev.key=="Escape"&&!$("stop").disabled){stop();$("now").textContent="Stopped."}});
// what is still on its way in the other quality is not wanted any more
document.querySelectorAll("[name=q]").forEach(x=>x.onchange=drop);
$("vol").oninput=()=>{if(gain)glide(gain,level())};
}
