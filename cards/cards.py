"""Draw every lesson as a 1080 x 1440 card.

    pip install playwright pillow && playwright install chromium
    python3 cards/cards.py preview     16 samples
    python3 cards/cards.py full        all 374

The browser runs offline. Cards carry no date, so they stay right when the cycle repeats.
"""
from __future__ import annotations
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'app'))
from html import escape as e
from hashlib import sha256
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright
from edition import days
from build import related,MARK
from art import draw
import json
SPOKEN=json.loads((ROOT/'cards/spoken.json').read_text())
kind=lambda c:SPOKEN['names'][str(c['id'])]['kind']
voiced=lambda c:kind(c)!='silent'
D=days();BUILD=ROOT/'build';PLATES=BUILD/'plates';POST=BUILD/'cards';PROOF=BUILD
SAMPLE=(0,1,2,3,11,14,16,27,33,93,129,137,170,337,367,373)
PAIRS=related()
TAGLIST=('name','key','line','haw','en','bridge','next_haw','next_en')
ICON='<svg viewBox="0 0 22 22" fill="currentColor" aria-hidden="true"><path d="M2 8.5h4L12 4v14l-6-4.5H2z"/><path stroke="currentColor" fill="none" stroke-linecap="round" stroke-width="1.8" d="M15 7.7a5 5 0 0 1 0 6.6M17.6 5a9 9 0 0 1 0 12"/></svg>'
CSS="""
*{box-sizing:border-box}html,body{margin:0;width:432px;height:576px;background:#fffdf6;color:#153b37;font-family:-apple-system,BlinkMacSystemFont,Arial,sans-serif;-webkit-font-smoothing:antialiased;font-size:18px}
article{--edge:22px;display:flex;align-items:stretch;flex-direction:column;width:432px;height:576px}h1,h2,h3,p{margin:0;font-weight:400}svg{display:block}.scene{position:relative;overflow:hidden;flex:none;height:142px;background:#ffedd7}.scene svg{width:100%;height:auto;position:absolute;bottom:-7px;left:0}
main{padding:13px var(--edge) 14px;flex:none;position:relative}header{color:#395d55;font-size:15px;font-weight:650;line-height:1.15;display:flex;align-items:center;justify-content:space-between;gap:8px;white-space:nowrap;margin:0 0 6px}time{font-variant-numeric:tabular-nums;color:#075947;letter-spacing:.005em}
mark{background:linear-gradient(transparent 75%,#ffd18b 75%,#ffd18b 95%,transparent 95%);color:inherit}h1,h2,h3{font-family:Georgia,'Times New Roman',serif;letter-spacing:-.025em;line-height:1.14}h1,h2,h3,p{text-wrap:pretty}
h1{font-size:33px;white-space:nowrap}h2{color:#9d4026;font-size:25px;font-style:italic;margin:2px 0 8px;line-height:1.12;white-space:nowrap}#line{font-size:20.5px;line-height:1.28;text-wrap:pretty}
section{flex:1;padding:12px var(--edge) 12px;min-height:0;background:#e1efe8;display:flex;flex-direction:column;justify-content:space-evenly}
#haw{font-size:30px;line-height:1.14}#next_haw{font-size:26px;line-height:1.15}#en,#next_en{font-size:20px;line-height:1.23;margin-top:2px}
#bridge{font-size:15.75px;font-weight:650;line-height:1.2;color:#355e55;margin-bottom:3px;letter-spacing:.004em;white-space:nowrap}.rule{height:1px;flex:none;background:#9ebfb3;margin:10px 0 9px}#next_en{font-size:19px}
.cue{display:flex;align-items:center;gap:6px}.cue span{display:block;max-width:100%}.cue svg{width:20px;height:20px;flex:none;color:#13604d;margin-top:1px}h1.cue svg{width:22px;height:22px}
footer{flex:none;height:29px;background:#e1efe8;display:flex;align-items:center;justify-content:space-between;color:#395e59;padding:0 var(--edge) 8px;white-space:nowrap;font-size:12px;gap:5px}footer span{display:flex;align-items:center;gap:5px;font-weight:650;color:#1e5146}footer svg{width:20px;height:20px;flex:none}#attr{font-size:11.5px;letter-spacing:0}
"""

def credit(c,full=False):
    keys=[v for v in (c['p'],c.get('next_clip')) if v];s=[]
    if kind(c)=='nps' or any(not v.startswith('o-') for v in keys):s.append('Hawaiʻi Volcanoes National Park / NPS' if full else 'NPS')
    if any(v.startswith('o-') for v in keys):s.append('Naea Stevens · Omniglot / © Simon Ager' if full else 'Naea Stevens / Omniglot © Simon Ager')
    if kind(c)=='station':s.append('Honolulu Authority for Rapid Transportation' if full else 'HART')
    s.append('English'+(' and place name' if kind(c)=='computer' else '')+': AI voice' if full else 'AI voice')
    return ' · '.join(s)

def banner(c):
    s=c['name'];part=PAIRS.get(c['slug'],[None])[0]
    if not part:return e(s)
    j=s.lower().index(part);end=j+len(part)
    return e(s[:j])+'<mark>'+e(s[j:end])+'</mark>'+e(s[end:])

def tagged(which,text,icon):return f'<span id="{which}" lang="haw">{text}</span>'+(ICON if icon else '')

def render(c):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"><style>{CSS}</style></head>
<body><article><div class="scene">{draw(c)}</div>
<main><header><span id="place">{e(c['home'])}</span><time></time></header>
<h1 class="cue">{tagged('name',banner(c),voiced(c))}</h1><h2 id="key">{e(c['key'])}</h2><p id="line">{e(c['line'])}</p></main>
<section><div class="first"><h3 class="cue">{tagged('haw',e(c['haw']),True)}</h3><p id="en">{e(c['en'])}</p></div><div class="rule"></div>
<div class="next"><div id="bridge">{e(c['bridge'])}</div><h3 class="cue">{tagged('next_haw',e(c['next_haw']),c.get('next_clip'))}</h3><p id="next_en">{e(c['next_en'])}</p></div></section>
<footer><span>{MARK}Oʻahu</span><div id="attr">{credit(c)}</div></footer></article></body></html>"""

CHECK="""(opts)=>{
 const get=s=>document.querySelector(s),rect=s=>get(s).getBoundingClientRect(),px=s=>parseFloat(getComputedStyle(get(s)).fontSize),range=s=>{let r=document.createRange();r.selectNodeContents(get(s));return r.getBoundingClientRect()};
 const set=(s,size)=>{get(s).style.fontSize=size+'px'},fit=(s,low,container=s)=>{let v=px(s);while(v>low && (get(container).scrollWidth>get(container).clientWidth+1||get(s).scrollWidth>get(s).clientWidth+1)){v=Math.max(v-.5,low);set(s,v)}};
 fit('header',13.5);fit('#name',26,'h1');fit('#key',21);fit('#bridge',14);fit('#attr',10,'footer');for(let v=px('#attr');v>9&&range('#attr').right>410.5;)set('#attr',v-=.25);
 for(const [s,low] of [['#haw',24],['#next_haw',21.5],['#en',18],['#next_en',18]]){
    const el=get(s),pp=el.closest('h3')||el;el.style.whiteSpace='nowrap';let n=px(s);
    while(n>low&&(pp.scrollWidth>pp.clientWidth+.9||el.scrollWidth>el.clientWidth+.9))set(s,n-=.5);
    if(pp.scrollWidth>pp.clientWidth+1||el.scrollWidth>el.clientWidth+1){el.style.whiteSpace='normal';el.style.textWrap='balance'}
 }
 const extra=()=>Math.round(rect('footer').top-rect('.next').bottom);
 let h=142;
 for(let i=0;i<32&&extra()<9;i++){
   const opts=[['#line',18.5],['#name',27],['#key',22],['#haw',23.5],['#next_haw',20],['#en',17.5],['#next_en',17.5]];
   if(h>124&&i%2===0)get('.scene').style.height=(h-=3)+'px';
   else for(const [s,min] of opts)if(px(s)>min)set(s,px(s)-.5);
 }
 // Reclaim extra room for the painting when the copy is short.
 while(extra()>18&&h<160){get('.scene').style.height=(h+=2)+'px'}
 const issues=[];const boxes={};for(const z of [...opts,'attr','place']){
    const s='#'+z,o=get(s),r=range(s);boxes[z]=[r.left,r.top,r.width,r.height].map(v=>Math.round(v*10)/10);
    if(r.left<20.4||r.right>411.6||r.width<8||r.top<rect('.scene').bottom+4||r.bottom>574||o.scrollWidth>o.clientWidth+1)issues.push(z+': bounds');
 }
 const tests=[['header','h1'],['h1','#key'],['#key','#line'],['#line','section'],['.first','.rule'],['.rule','.next'],['.next','footer']];
 for(let [s,t] of tests)if(rect(s).bottom>rect(t).top+.1)issues.push(s+' collides '+t);
 for(const s of ['.cue','footer','header','main','article','section'])for(const o of document.querySelectorAll(s))if(o.scrollWidth>o.clientWidth+1)issues.push(s+' width');
 const sign=rect('.scene text');if(sign.top<4||sign.bottom>h-8||sign.right>424||sign.left<7)issues.push('sign');
 if(window.innerWidth!==432||innerHeight!==576||document.documentElement.scrollWidth!==432||document.documentElement.scrollHeight!==576||extra()<8||rect('footer').bottom!==576)issues.push('height '+extra());
 return {ok:issues.length===0,issues,fields:opts.map(x=>get('#'+x).textContent),sign:get('.scene text').textContent,datePrint:get('time').textContent,voices:document.querySelectorAll('.cue svg').length,room:extra(),h,size:{body:px('#line'),title:px('#name'),key:px('#key'),phrase:px('#haw'),response:px('#next_haw'),en:px('#en'),translation:px('#next_en')},boxes,mark:get('mark')?.textContent||null,attr:get('#attr').textContent};
}"""

def proof_sheet(files,dest,w=324,cols=3):
    h=w*4//3;sheet=Image.new('RGB',((w+8)*cols,((len(files)+cols-1)//cols)*(h+8)),'#cbcfc6')
    for i,f in enumerate(files):
        with Image.open(f) as im:sheet.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(4+i%cols*(w+8),4+i//cols*(h+8)))
    sheet.save(dest,optimize=True)

def create(mode):
    PLATES.mkdir(parents=True,exist_ok=True);POST.mkdir(exist_ok=True);receipt=[];bad=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True,args=['--mute-audio','--force-color-profile=srgb']);p=b.new_page(offline=True,viewport={'width':432,'height':576},device_scale_factor=2.5)
        errors=[];p.on('pageerror',lambda er:errors.append(str(er)));p.on('request',lambda rq:errors.append(rq.url));p.on('console',lambda m:errors.append(m.text[:150]) if m.type=='error' else None)
        for i in SAMPLE if mode=='preview' else range(len(D)):
            c=D[i];p.set_content(render(c));r=p.evaluate(CHECK,TAGLIST);r.update(date=c['date']);assert r['fields']==[c[k] for k in TAGLIST]
            if not r['ok']:bad.append((i,c['name'],r['issues'],r['size']))
            assert r['voices']==1+bool(c.get('next_clip'))+voiced(c)
            if mode!='fit':
                path=POST/(c['date']+'.png');pix=p.screenshot(type='png');im=Image.open(BytesIO(pix));assert im.size==(1080,1440) and im.mode=='RGB' and not im.getexif();im.load()
                plate=PLATES/path.name
                if not plate.exists() or sha256(plate.read_bytes()).digest()!=sha256(pix).digest():plate.write_bytes(pix)
                r['plateSha']=sha256(pix).hexdigest()
                # The PNG stands on its own. Speaker cues belong to a video, never a silent picture.
                r['stillSpeakerIcons']=p.evaluate("""()=>{
                 document.querySelectorAll('.cue svg').forEach(s=>s.style.visibility='hidden');const a=document.getElementById('attr');a.textContent='A little Oʻahu';a.style.fontSize='13px';
                 return [...document.querySelectorAll('.cue svg')].filter(s=>getComputedStyle(s).visibility!=='hidden').length;
                }""")
                assert not r['stillSpeakerIcons'];pix=p.screenshot(type='png');assert len(pix)>10000
                if not path.exists() or sha256(path.read_bytes()).digest()!=sha256(pix).digest():path.write_bytes(pix)
                r.update(sha=sha256(pix).hexdigest(),file=path.name)
            receipt.append(r)
            if i%80==79:print(i+1,'dates rendered',flush=True)
        b.close()
    assert not errors,errors[:5]
    print('Mode',mode,'n',len(receipt),'min size',{k:min(r['size'][k] for r in receipt) for k in receipt[0]['size']},'room',min(r['room'] for r in receipt),'bad',len(bad),bad[:4])
    (PROOF/('cards'+('' if mode=='full' else '-'+mode)+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,separators=(',',':')))
    if mode!='fit':
        proof_sheet([POST/(D[i]['date']+'.png') for i in SAMPLE],PROOF/'gallery.png',w=315,cols=4)
    assert not bad,len(bad)
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'preview';assert mode in ['preview','fit','full'];create(mode)
