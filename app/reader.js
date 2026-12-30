const $=id=>document.getElementById(id);
const tag=(el,cls,text)=>{const x=document.createElement(el);if(cls)x.className=cls;if(text!==undefined)x.textContent=text;return x;};
const set=(id,t)=>{$(id).textContent=t;};
const dates=plan.map(row=>row[0]),typeKey='aloha:size:1';
let fallback={};
function load(k){try{return JSON.parse(localStorage.getItem(k))}catch{return fallback[k]||null;}}
function save(k,value){fallback[k]=value;try{localStorage.setItem(k,JSON.stringify(value));}catch{$('storageWarning').hidden=false;}}
let day,I,todayMode,stopAll=()=>{};
function updateDay(){const date=inHawaii();day={date,i:dateIndex(date,dates)};}
function render(i,focus=false){
 stopAll();I=Math.max(0,Math.min(plan.length-1,i));
 const [date,cardIndex]=plan[I],c=cards[cardIndex],p=phrases[c.p];
 // Only locally drawn, build-time SVG goes here. Never a query or user value.
 $('art').innerHTML=pictures[cardIndex];
 set('district',c.home);set('name',c.name);set('meaning',c.key);set('line',c.line);set('kind',c.kind||'');
 $('when').dateTime=date;$('pickday').value=date;
 const front=todayMode&&(day.date<dates[0]?'Preview · ':day.date>dates.at(-1)?'Last card · ':'');
 set('when',(front||'')+shortDate(date));
 set('haw',p.haw);set('en',p.en);set('bridge',c.bridge);set('nextHaw',c.next_haw);set('nextEn',c.next_en);detailFor(c,p);
 $('audioslot').replaceChildren(listenButton(p));
 $('nameListen').replaceChildren();if(c.voice)$('nameListen').append(listenButton(c));
 $('replyAudio').replaceChildren();if(c.next_clip)$('replyAudio').append(listenButton(phrases[c.next_clip]));
 const captions=[];
 if([c.p,c.next_clip].some(v=>v&&v.startsWith('o-')))captions.push('Naea Stevens · Omniglot, © Simon Ager');
 if([c.p,c.next_clip].some(v=>v&&!v.startsWith('o-')))captions.push('Hawaiʻi Volcanoes National Park · NPS');
 if(c.voice)captions.push('Name: Honolulu Authority for Rapid Transportation');
 set('credit',(audioClips[c.p]?'Recordings: ':'Original recordings: ')+captions.join(' · ')+'.');
 const mp3=$('mp3');mp3.hidden=$('soundHelp').hidden=!audioClips[c.p];if(!mp3.hidden){mp3.href='data:audio/mpeg;base64,'+audioClips[c.p];mp3.download=c.date+'-'+c.p+'.mp3';mp3.setAttribute('aria-label','Save '+c.haw+' as an MP3');}
 $('today').classList.toggle('present',todayMode);$('today').setAttribute('aria-current',todayMode?'date':'false');
 $('previous').disabled=I===0;$('next').disabled=I===plan.length-1;
 document.title=c.name+' · '+shortDate(date)+' · A little Oʻahu';
 if(focus){$('name').focus({preventScroll:true});window.scrollTo(0,0);}
}
function openCard(i,focus=true,pinned=false){
 if(!pinned && location.hash){try{history.replaceState(null,'',location.href.split('#')[0]);}catch{if(i===null)location.hash='';}}
 updateDay();const j=i===null?day.i:Math.max(0,Math.min(i,plan.length-1));todayMode=!pinned&&j===day.i;render(j,focus);
}
function route(focus=true){
 const h=location.hash.slice(1),dayIndex=dates.indexOf(h);
 const i=dayIndex>=0?dayIndex:cards.findIndex(c=>c.slug===h);
 openCard(i>=0?i:null,focus,i>=0);
}
function activate(){
 $('notice').replaceWith($('reader').content.cloneNode(true));initFinder();route(false);
 $('next').onclick=()=>openCard(I+1);$('previous').onclick=()=>openCard(I-1);$('today').onclick=()=>openCard(null);
 $('pickday').onchange=e=>{const i=dates.indexOf(e.target.value);if(i>=0)openCard(i);else e.target.value=dates[I];};
 $('pickday').onblur=e=>{if(!dates.includes(e.target.value))e.target.value=dates[I];};
 window.addEventListener('hashchange',()=>route());
 function onReturn(){if(document.visibilityState==='visible' && todayMode && !document.querySelector('dialog[open]')){
  const before=day.date;updateDay();if(before!==day.date)render(day.i);
 }}
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stopAll();else onReturn();});
 window.addEventListener('pageshow',onReturn);window.addEventListener('focus',onReturn);
 window.addEventListener('pagehide',()=>stopAll());
}
if(allowed)activate();

