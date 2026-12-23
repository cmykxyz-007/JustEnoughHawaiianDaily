// Place lookup, connections and typography. Local data only.
// Related signs are supplied by the same master as the printed postcards.
function markIn(text,part){
  const out=document.createDocumentFragment(), j=text.toLowerCase().indexOf(part.toLowerCase());
  if(j<0)out.append(text);else out.append(text.slice(0,j),tag('mark','',text.slice(j,j+part.length)),text.slice(j+part.length));
  return out;
}
function linksInto(holder,ids){
  holder.replaceChildren();
  for(const id of new Set(ids)){
    const entry=sources[id],a=tag('a','ref','['+id+'] '+entry.label);
    a.href=entry.url;a.target='_blank';a.rel='noopener noreferrer';holder.append(a);
  }
}
function detailFor(c,p){
  $('more').open=false;$('refs').open=false;
  set('story',c.story);$('use').replaceChildren(tag('b','',p.haw+' · '),p.use);
  $('use').firstChild.lang='haw';
  $('pair').replaceChildren();
  const connection=connections[c.slug];
  if(connection){
    const [piece,word,to]=connection,other=cards.find(x=>x.slug===to);
    $('name').replaceChildren(markIn(c.name,piece));
    const a=tag('button','echo');a.type='button';
    const pick=tag('span','echoName');pick.append(markIn(other.name,piece));
    a.append(tag('small','','Same word · '+piece+' means '+word),pick,tag('span','ptr','→'));
    a.onclick=()=>openCard(other.n-1);$('pair').append(a);
  }
  linksInto($('explain'),[...c.refs,...c.lang_refs]);
}
function initFinder(){
 const dialog=$('lookup'),list=$('matches'),input=$('query');
 const places=cards.filter(r=>r.visit===1).sort((a,b)=>a.id-b.id).map(r=>({...r,alias:[r.alias,r.sign,r.home,r.key].join('|')}));
 const terms=[...Object.values(phrases),...inPrint].map(v=>{const c=cards.find(r=>r.next_haw===v.haw);return {...v,name:v.haw,key:v.en,line:v.use||(c?c.bridge+' · '+c.name:'On the page'),alias:v.en,where:c?.n};});
 const groups={places,words,phrases:terms};
 const data=Object.values(groups).flat();
 let tab='places';
 function applySize(big){
   document.documentElement.classList.toggle('big',big);$('size').setAttribute('aria-pressed',String(big));$('size').title=big?'Standard text':'Larger text';
 }
 applySize(load(typeKey)===true);
 $('size').onclick=()=>{const next=!document.documentElement.classList.contains('big');applySize(next);save(typeKey,next);};
 function addResult(row){
   const wrap=tag('div','entry');
   const hit=tag('button','result');hit.type='button';const text=tag('span','');
   text.append(tag('strong','rowName',row.name),tag('span','rowKey',row.key));
   const arrow=tag('span','ptr',row.slug?'→':'+');arrow.setAttribute('aria-hidden','true');hit.append(text,arrow);wrap.append(hit);
   if(row.slug){hit.onclick=()=>{dialog.close();openCard(row.n-1);};}
   else{
    const part=tag('div','excerpt');part.hidden=true;
    part.append(tag('p','',row.line));
    if(row.clip||row.voice)part.append(listenButton(row));
    if(row.where){const go=tag('button','goTo soft','Read that card →');go.type='button';go.onclick=()=>{dialog.close();openCard(row.where-1);};part.append(go);}
    const refs=tag('details','mini');refs.append(tag('summary','','Sources'));
    const school=tag('div','');linksInto(school,row.refs);refs.append(school);part.append(refs);wrap.append(part);
    hit.setAttribute('aria-expanded','false');
    hit.onclick=()=>{
     stopAll();part.hidden=!part.hidden;hit.setAttribute('aria-expanded',String(!part.hidden));arrow.textContent=part.hidden?'+':'−';
     if(!part.hidden)wrap.scrollIntoView({block:'nearest'});
    };
   }
   list.append(wrap);
 }
 function showResults(){
  stopAll();const q=input.value.trim();$('clear').hidden=!q;
  const match=q?findNames(data,q):groups[tab];
  for(const k of Object.keys(groups)){$(k).setAttribute('aria-pressed',String(k===tab&&!q));}
  list.replaceChildren();for(const item of match)addResult(item);
  $('empty').hidden=!!match.length;set('status',match.length+' results');dialog.scrollTop=0;
 }
 for(const k of Object.keys(groups))$(k).onclick=()=>{tab=k;input.value='';showResults();};
 input.oninput=showResults;
 $('clear').onclick=()=>{input.value='';showResults();input.focus();};
 $('find').onclick=()=>{input.value='';tab='places';showResults();dialog.showModal();dialog.scrollTop=0;};
 $('close').onclick=()=>dialog.close();dialog.addEventListener('close',()=>stopAll());
 dialog.addEventListener('click',evt=>{if(evt.target===dialog)dialog.close()});
}
