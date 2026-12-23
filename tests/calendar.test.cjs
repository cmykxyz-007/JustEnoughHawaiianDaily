const test=require('node:test'),assert=require('node:assert/strict');
const {inHawaii,dateIndex,findNames,fold}=require('../app/reader-core.js');
const places=require('../app/data/places.json'),spine=require('../app/data/spine.json');const dates=spine.map(x=>x[0]);
test('Anchored to Honolulu: first day, midnight, last day, no skipped week and no wrap',()=>{
 for(let [time,iso,index] of [['2026-12-23T09:59:59Z','2026-12-22',0],['2026-12-23T10:00:00Z','2026-12-23',0],['2026-12-24T09:59:59Z','2026-12-23',0],['2026-12-24T10:00:00Z','2026-12-24',1],['2027-01-01T10:00:00Z','2027-01-01',9],['2027-05-09T10:00:00Z','2027-05-09',137],['2028-01-01T09:59:59Z','2027-12-31',373],['2028-02-01T11:01:00Z','2028-02-01',373]]){const d=inHawaii(new Date(time));assert.equal(d,iso);assert.equal(dateIndex(d,dates),index);}
 for(const [i,v] of dates.entries())assert.equal(dateIndex(v,dates),i);
});
test('Look up map spelling, partial, road abbreviation and destinations',()=>{
 for(const [s,n] of [['keoneula blvd',1],["one'ula beach park",2],['kaimalie st',3],['Ewa Beach',7],['Ewa Beach Rd',7],['keoneula elementary school',42],['HNL',52],['skyline',15],['kaikoele street',68],['Pali Momi Medical Center',53],['Pipeline',114],['Waipio',54],['pearl highlands',26],['KAI OIO',76],['kaʻaʻawa',110],['Kaiheenalu',61]])assert.equal(findNames(places,s)[0]?.id,n,s);
 for(const p of places){assert.equal(findNames(places,p.name)[0]?.id,p.id);assert.ok(findNames(places,p.sign).some(r=>r.id===p.id),p.sign)}
 assert.deepEqual(findNames(places,'★★'),[]);assert.ok(findNames(places,'kai').length>=20);assert.equal(fold('ʻŌʻio'),'oio');
});
