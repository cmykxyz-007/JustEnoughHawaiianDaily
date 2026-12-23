// Read on demand. No timers, reminders, permissions or network for dates.
const islandCalendar = new Intl.DateTimeFormat('en-US', {
  timeZone:'Pacific/Honolulu', year:'numeric', month:'2-digit', day:'2-digit'
});
function inHawaii(now=new Date()){
 const p=Object.fromEntries(islandCalendar.formatToParts(now).map(v=>[v.type,v.value]));
 return [p.year,p.month,p.day].join('-');
}
function dateIndex(day,dates){
 if(day<=dates[0])return 0;
 if(day>=dates[dates.length-1])return dates.length-1;
 const pos=dates.indexOf(day);return pos<0?0:pos;
}
function shortDate(iso,opts={weekday:'short',month:'short',day:'numeric',year:'numeric'}){
 return new Intl.DateTimeFormat('en-US',{...opts,timeZone:'Pacific/Honolulu'}).format(new Date(iso+'T12:00:00-10:00'));
}
function fold(value) {
  return String(value).toLowerCase().normalize('NFD').replace(/[\u0300-\u036fʻ‘’'`´]/g,'')
    .replace(/\b(boulevard|drive|parkway|street|road|place|avenue|highway)\b/g,s=>({boulevard:'blvd',drive:'dr',parkway:'pkwy',street:'st',road:'rd',place:'pl',avenue:'ave',highway:'hwy'})[s])
    .replace(/[^a-z0-9]/g,'');
}
function findNames(rows, query) {
  const q=fold(query);
  if(!q) return query.trim() ? [] : rows.slice();
  const buckets=[[],[],[],[]];
  for(const row of rows) {
    const name=fold(row.name);
    const names=[name,...(row.alias||'').split('|').map(fold)];
    const k=name===q?0:names.includes(q)?1:names.some(s=>s.startsWith(q))?2:names.some(s=>s.includes(q))?3:-1;
    if(k>=0) buckets[k].push(row);
  }
  return buckets.flat();
}
if(typeof module!=='undefined') module.exports={inHawaii,dateIndex,findNames,fold};
