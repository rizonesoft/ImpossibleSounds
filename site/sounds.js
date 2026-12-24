/* The player of the page: pictures that are painted from the sounds, and the sounds themselves. */
{
// What the page is made of comes from site/words.json through tools/website.py: {sets, events, all, pictures, one}
const TOLD=JSON.parse(document.getElementById("words").textContent),$=i=>document.getElementById(i),SETS=Object.entries(TOLD.sets),SN=TOLD.sets,EV=TOLD.events,NAME=Object.fromEntries(Object.entries(EV).map(([e,x])=>[e,x.name])),
all=(s,e,kind="")=>[...document.querySelectorAll(`${kind}[data-s="${s}"][data-e="${e}"]`)];
// pictures: painted once dim and once bright; the bright one is revealed as the sound plays.
// They come in one file for each set and group, and nothing waits for them: a file that is missing is asked for again when its group opens or one of its sounds is pressed.
// What is still on its way when its group closes is given up, so the next opening asks anew; in "files" stands the request that counts, or 1 for a file that is painted
const art=new Map,files=new Map,sized=new ResizeObserver(seen=>seen.forEach(x=>paint(x.target)));
function draw(b,P){const raw=atob(P.p);if(raw.length!=P.w*P.h||!raw.length)throw Error("broken picture");const cs=getComputedStyle(b),a=cs.getPropertyValue("--p").split(",").map(Number),q=cs.getPropertyValue("--q").split(",").map(Number),
c=document.createElement("canvas");c.width=P.w;c.height=P.h;const x=c.getContext("2d");if(!x)return;const im=x.createImageData(P.w,P.h);
for(let i=0;i<raw.length;i++){const v=raw.charCodeAt(i)/255,m=Math.min(1,v*1.5),w=Math.max(0,v-.72)/.28;for(let k=0;k<3;k++)im.data[i*4+k]=(q[k]+(a[k]-q[k])*m)*(1-w)+255*w;im.data[i*4+3]=255*Math.min(1,v*1.35)}
x.putImageData(im,0,0);art.set(b,c);paint(b);sized.observe(b)}
function pictures(s,g){const u=TOLD.pictures[s][g];if(files.has(u))return;const c=new AbortController;files.set(u,c);const late=setTimeout(()=>c.abort(),20000),mine=Object.keys(EV).filter(e=>EV[e].in==g).flatMap(e=>all(s,e,".pic").map(b=>[b,e])),none=on=>mine.forEach(([b])=>b.classList.toggle("bare",on&&!art.has(b)));none(false);
fetch(u,{signal:c.signal}).then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(got=>{if(files.get(u)!=c)return;mine.forEach(([b,e])=>draw(b,got[e]));files.set(u,1)}).catch(()=>{if(files.get(u)==c){files.delete(u);none(true)}}).finally(()=>clearTimeout(late))}
const group=g=>SETS.forEach(([s])=>pictures(s,g)),leave=g=>SETS.forEach(([s])=>{const u=TOLD.pictures[s][g],c=files.get(u);if(c&&c!=1){files.delete(u);c.abort()}});
function paint(b,f=-1){const c=art.get(b);if(!c)return;const v=b.firstChild,r=Math.min(2,devicePixelRatio||1),W=Math.round(v.clientWidth*r),H=Math.round(v.clientHeight*r);if(!W)return;if(v.width!=W||v.height!=H){v.width=W;v.height=H}
const x=v.getContext("2d");x.clearRect(0,0,W,H);x.globalAlpha=f<0?.92:.38;x.drawImage(c,0,0,W,H);if(f>=0){x.globalAlpha=1;const p=Math.min(1,f);x.drawImage(c,0,0,c.width*p||1,c.height,0,0,W*p||1,H);x.fillStyle="#fff";x.fillRect(W*p,0,2*r,H)}}
// player
// one sound is asked for, and the one after it; what is stopped before it arrived is given up and asked for again at the next press
// "job" is the press that is at work, also in the pause between two sounds: which button it was, and the group of its sounds
let ctx,gain,run=0,node=null,cur=null,job=null,last=null;const kept=new Map,going=new Map,url=(s,e,q)=>`/sounds/${s}/${q}/${e}.wav`;
const load=(s,e,q)=>{const u=url(s,e,q);if(!kept.has(u)){const c=new AbortController,late=setTimeout(()=>c.abort(),60000),mine=fetch(u,{signal:c.signal}).then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()}).then(b=>ctx.decodeAudioData(b)).catch(x=>{if(kept.get(u)==mine)kept.delete(u);throw x}).finally(()=>{clearTimeout(late);if(going.get(u)==c)going.delete(u)});going.set(u,c);kept.set(u,mine)}return kept.get(u)};
const STILL=matchMedia("(prefers-reduced-motion:reduce)"),quality=()=>$("q-os").checked?"os-format":"masters",level=()=>($("vol").value/80)**2,glide=(g,to)=>{const t=ctx.currentTime+.1;g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(to,t,.01)},
// a sound is let go in a twentieth of a second: cut in the middle of a wave it would pop. On a busy computer the page sees the clock of the sound late, so the glide begins a tenth of a second ahead and the end comes well after it
voice=vol=>{const g=ctx.createGain();g.gain.value=vol;g.connect(gain);return{g,on:[],stop(){glide(g,0);this.on.forEach(n=>n.stop(ctx.currentTime+.4))}}},wait=ms=>new Promise(r=>setTimeout(r,ms)),
awake=async()=>{if(ctx.state!="running")await Promise.race([ctx.resume(),wait(4000)]).catch(()=>{});return ctx.state=="running"},
// what ended or failed is said with the name of the sound, because the link beside it takes that sound
tell=what=>{$("now").textContent=(last?`${SN[last[0]]}, ${NAME[last[1]].toLowerCase()}. `:"")+what},fail=(me,why)=>{if(me==run){stop();tell(why)}},LOST="That sound didn't load. Press it again.",HELD="The browser holds the sound back. Press again.",MUTE="This browser can't play the sound. You can still take the WAV.";
// the sound that was asked for last can be taken as the file it is, in the quality that is chosen
function take(s,e){last=[s,e];const a=$("wav"),os=$("q-os").checked;a.href=url(s,e,quality());a.download=`${s}-${e}${os?"-os":""}.wav`;a.setAttribute("aria-label",`Take this WAV: ${SN[s]}, ${NAME[e]}`);a.hidden=false}
function drop(){going.forEach((c,u)=>{c.abort();kept.delete(u)});going.clear()}
function stop(){run++;cur=job=null;drop();try{node&&node.stop()}catch{}node=null;document.querySelectorAll("[data-e][aria-pressed=true]").forEach(b=>{b.setAttribute("aria-pressed","false");paint(b)});$("stop").disabled=true}
// every press begins here, because a browser lets a sound out only when a press asked for it
function begin(){stop();try{if(!ctx){const made=new(window.AudioContext||window.webkitAudioContext)({latencyHint:"playback"});gain=made.createGain();gain.gain.value=level();gain.connect(made.destination);ctx=made;ctx.onstatechange=()=>{if(node&&ctx.state!="running")fail(run,HELD)}}}catch{fail(run,MUTE);return 0}
 awake();glide(gain,level());$("stop").disabled=false;return run}
// the sound in the quality that is chosen when it arrives, and a page that may play; nothing when the press is over
async function fetched(me,s,e){const now=$("now"),said=now.textContent,slow=setTimeout(()=>{if(me==run)now.textContent=said.replace(/\.?$/,". Loading.")},1000);try{for(;;){const q=quality();let buf;try{buf=await load(s,e,q)}catch{if(me==run&&q!=quality())continue;return fail(me,LOST)}
 if(me!=run)return;if(!await awake())return fail(me,HELD);if(me!=run)return;if(q==quality())return buf}}finally{clearTimeout(slow);if(me==run&&now.textContent!=said)now.textContent=said}}
async function play(list,of="",gap=0){take(...list[0]);const me=begin();if(!me)return;job={of,in:EV[list[0][1]].in};
 for(const [i,[s,e]] of list.entries()){cur=[s,e];take(s,e);pictures(s,EV[e].in);const round=list.length==1&&EV[e].round;
  $("now").textContent=(list.length>1?`${i+1} of ${list.length}: `:"")+`${SN[s]}, ${NAME[e].toLowerCase()}`+(round?". It goes on until you stop it.":"");
  const buf=await fetched(me,s,e);if(!buf)return;if(list[i+1])load(...list[i+1],quality()).catch(()=>{});
  const bs=all(s,e,".pic"),press=on=>all(s,e).forEach(x=>x.setAttribute("aria-pressed",on)),show=f=>bs.forEach(b=>paint(b,f)),n=ctx.createBufferSource(),v=node=voice(1);n.buffer=buf;n.loop=!!round;n.connect(v.g);v.on.push(n);const t0=ctx.currentTime+.02;n.start(t0);press(true);
  const tick=()=>{if(me!=run||node!=v)return;if(STILL.matches)return show();const f=Math.max(0,(ctx.currentTime-(ctx.outputLatency||0)-t0)/buf.duration);show(round?f%1:f);requestAnimationFrame(tick)};tick();
  await new Promise(r=>n.onended=r);if(me!=run)return;press(false);node=null;cur=null;show();if(i<list.length-1)await wait(gap);if(me!=run)return}
 job=null;$("stop").disabled=true;if(list.length>1)tell("Finished.")}
// five copies of one file, each started as the last step of the one before rings on
async function climb(){take("endless-rise","notify");const me=begin();if(!me)return;job={of:"again"};$("now").textContent="The endless rise, one alert five times";
 const buf=await fetched(me,"endless-rise","notify");if(!buf)return;const v=node=voice(.8),t0=ctx.currentTime+.03;let last;
 for(let i=0;i<5;i++){last=ctx.createBufferSource();last.buffer=buf;last.connect(v.g);v.on.push(last);last.start(t0+i*.36)}
 last.onended=()=>{if(me==run){node=job=null;$("stop").disabled=true;tell("Finished.")}}}
// one sound: a press on the one that plays, or that is still on its way, ends it. The address becomes that of the sound
const ended=()=>{stop();tell("Stopped.")},place=(s,e)=>TOLD.one?e:`${s}/${e}`,
one=(s,e)=>{play([[s,e]]);try{history.replaceState(history.state,"","#"+place(s,e))}catch{}},press=(s,e)=>{if(cur&&cur[0]==s&&cur[1]==e)ended();else one(s,e)};
document.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b)return;const d=b.dataset,of=b.id=="again"?"again":d.all?"all "+d.all:d.row?"row "+d.row:"";
 if(b.id=="stop"||of&&job&&job.of==of)ended();
 else if(b.id=="again")climb();
 else if(d.all)play(TOLD.all.map(e=>[d.all,e]),of,500);
 else if(d.row)play(SETS.map(s=>[s[0],d.row]),of,600);
 else if(d.e)press(d.s,d.e)});
// 1, 2 and 3 play the same sound of the first, second and third set, only while a sound has the focus: a key of the whole page would go off when somebody dictates
document.addEventListener("keydown",ev=>{if(ev.key=="Escape"&&!$("stop").disabled)return ended();
 const b=document.activeElement?.closest?.("[data-e]"),to=SETS[ev.key-1]?.[0];if(!b||!to||SETS.length<2||ev.repeat||ev.ctrlKey||ev.altKey||ev.metaKey)return;
 const kin=b.closest(".ev,#sets").querySelector(`.${b.classList.contains("row")?"row":"pic"}[data-s="${to}"][data-e="${b.dataset.e}"]`);kin.focus();press(to,b.dataset.e);ev.preventDefault()});
// a group that opens gets its pictures, and what is at work in one that is closed ends
document.querySelectorAll("details.group").forEach(d=>{d.addEventListener("toggle",()=>{if(d.open)group(d.id);else{leave(d.id);if(job&&job.in==d.id)ended()}})});
if(TOLD.one)Object.keys(TOLD.pictures[TOLD.one]).forEach(group);else group(EV[TOLD.all[0]].in);
// an address with a sound shows that sound and waits for a press: what stands after the # is only looked up among the places of this page
// It closes what the address before it opened, and leaves the groups that the person opened. While nothing plays, the WAV of the sound before goes too, because the page names another one now. A browser may open the group of an address before it says that the address has changed
const FIRST=$("now").textContent,GROUPS=[...document.querySelectorAll("details.group")],own=new Set;let told="";
GROUPS.forEach(d=>d.firstChild.addEventListener("click",()=>d.open?own.delete(d):own.add(d)));
function arrive(){let at;try{at=$(decodeURIComponent(location.hash.slice(1)))}catch{}const b=at?.matches(".cell,.set")&&at.querySelector(".pic");if(!b){if(told){GROUPS.forEach(d=>{if(!own.has(d))d.open=false});if($("now").textContent==told)$("now").textContent=FIRST;if(document.activeElement?.dataset.e)document.activeElement.blur();at?.scrollIntoView();told=""}return}
 const d=at.closest("details");GROUPS.forEach(g=>{if(g!=d&&!own.has(g)&&g.open){if(job&&job.in==g.id)stop();g.open=false}});if(d)d.open=true;b.scrollIntoView({block:"center"});b.focus({preventScroll:true});told=`${SN[b.dataset.s]}, ${NAME[b.dataset.e].toLowerCase()}. Press it to hear it.`;if(!job){$("now").textContent=told;last=null;$("wav").hidden=true}}
addEventListener("hashchange",arrive);
// the browser goes to the place by itself until the page is loaded, and takes the focus with it
if(document.readyState=="complete")arrive();else addEventListener("load",()=>setTimeout(()=>{if(!last)arrive()}))

// what is still on its way in the other quality is not wanted any more
document.querySelectorAll("[name=q]").forEach(x=>x.onchange=()=>{drop();if(last)take(...last)});
$("vol").oninput=()=>{if(gain)glide(gain,level())};
}
