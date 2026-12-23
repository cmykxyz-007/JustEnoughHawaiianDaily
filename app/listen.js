// A direct tap starts an independent, pre-cut recording. No starting muted,
// waiting for `playing` to unmute or seeking an online track on a file: page.
let player=null;
function listenButton(p){
  const v=p.voice, key=v?v.word:p.haw, label=v?'Hear the name':'Listen';
  const id=String(v?v.file:p.clip||Object.keys(phrases).find(k=>phrases[k].haw===p.haw));
  if(!audioClips[id]){
    // No recording in this copy: point to the original instead of a button that can't play.
    const link=tag('a','originLink','Hear the original ↗');link.href=sources[v?v.page:id.startsWith('o-')?172:17].url;
    link.setAttribute('aria-label','Hear the original recording of '+key);link.rel='noopener noreferrer';link.target='_blank';return link;
  }
  const outer=tag('div',v?'cue nameCue':'cue'),b=tag('button',v?'hear soft':'hear solid'),txt=tag('span','',label);
  const icon=tag('span','sound');icon.setAttribute('aria-hidden','true');
  const credit=v?'HART':id.startsWith('o-')?'Omniglot':'NPS';
  const note=tag('span','online',credit),msg=tag('div','audioHint');
  msg.hidden=true;msg.setAttribute('role','status');
  b.type='button';b.title='Play '+key+' · '+credit;b.dataset.clip=id;
  b.append(icon,txt);outer.append(b,note,msg);
  function state(s){
    txt.textContent=s==='Listen'?label:s;b.dataset.state=s;
    b.setAttribute('aria-label',s==='Listen'?(v?'Hear the name ':'Listen to ')+key:s==='Again'?'Play '+key+' again':'Stop listening to '+key);
  }
  function problem(){
    msg.replaceChildren(document.createTextNode('Couldn’t play this clip. Try again, or open the original recording: '));
    const link=tag('a','',v?'Honolulu rail':credit==='NPS'?'National Park Service':'Omniglot');link.target='_blank';link.rel='noopener noreferrer';link.href=sources[v?v.page:credit==='NPS'?17:172].url;msg.append(link);msg.hidden=false;
  }
  state('Listen');
  b.onclick=()=>{
    if(player && player.b===b){stopAll();return;}
    stopAll();msg.hidden=true;
    if(!audioClips[id]){problem();return;}
    const sound=tag('audio');sound.preload='none';sound.hidden=true;sound.setAttribute('playsinline','');
    const a={b,sound};player=a;let watchdog;
    function done(outcome){
      if(player!==a)return;
      player=null;clearTimeout(watchdog);stopAll=()=>{};
      sound.pause();sound.removeAttribute('src');sound.load();sound.remove();
      state(outcome==='end'?'Again':'Listen');
      if(outcome==='problem')problem();
    }
    stopAll=()=>done('stop');
    sound.addEventListener('ended',()=>done('end'));
    sound.addEventListener('pause',()=>{if(player===a)done(sound.ended||sound.currentTime>=sound.duration-.08?'end':'stop');});
    sound.addEventListener('error',()=>done('problem'));
    sound.addEventListener('volumechange',()=>{if(sound.muted)done('problem');});
    watchdog=setTimeout(()=>done('problem'),15000);
    try{
      sound.muted=false;sound.src='data:audio/mpeg;base64,'+audioClips[id];outer.append(sound);state('Stop');
      const pending=sound.play();if(pending)pending.catch(()=>done('problem'));
    }catch{done('problem');}
  };
  return outer;
}
