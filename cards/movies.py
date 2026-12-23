"""Turn finished cards and your own recordings into short videos. Needs ffmpeg and numpy.

    python3 cards/cards.py full && python3 cards/movies.py full

Put one MP3 per line in recordings/. app/data/language.json names the clip for each phrase, and
cards/spoken.json names the clip for each place name and English line.
"""
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess as sp,numpy as np,math,json,tempfile,time
from cards import ROOT,PLATES,credit
from edition import days
MOV=ROOT/'build'/'videos';LOG=ROOT/'build';VOICE=ROOT/'recordings';R=48000;FPS=12;SPF=R//FPS
D=days();SPOKEN=json.loads((ROOT/'cards/spoken.json').read_text());cards=json.loads((LOG/'cards.json').read_text());assert len(cards)==len(D)
sha=lambda p:sha256(p.read_bytes()).hexdigest()
audio={p.stem:{'sha':sha(p)} for p in VOICE.glob('*.mp3')}
def jsdump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
PRE=[0,1,2,3,11,15,16,23,137,373];VERSION=4
# Full-range sRGB is produced by the pinned, color-managed Chromium plate capture.
# Change matrix/transfer before sub-sampling. Clone only the single conformed frame.
VF=('scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,'
    'format=yuv444p12le,colorspace=ispace=bt709:iprimaries=bt709:itrc=iec61966-2-1:irange=tv:all=bt709:range=tv:format=yuv420p:dither=fsb,setsar=1')
@lru_cache(60)
def clip(key):
 f=VOICE/(key+'.mp3');assert f.is_file(),'Missing recording: recordings/'+f.name;buf=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',f,'-map','0:a:0','-ac','1','-ar',str(R),'-f','f32le','pipe:1']);s=np.frombuffer(buf,dtype='<f4');assert len(s)>R*.4;return s

def arrange(c,geometry):
 """Landmark, what it means, the phrase, what it means. Hawaiian is heard twice, with the English in between."""
 parts=[];pads=[];english=SPOKEN['english'];name=SPOKEN['names'][str(c['id'])]
 def put(key,field,gap):
    parts.append((key,field,clip(key)));pads.append(round(gap*R))
 if name['kind']!='silent':put(name['clip'],'name',.30)
 put(english[c['key']],'key',.40 if parts else .30)
 if name['kind']=='computer':put(name['clip'],'name',.45)   # station and Park Service recordings already say it twice
 for key,field,text,wait in ((c['p'],'haw','en',1.0),(c.get('next_clip'),'next_haw','next_en',1.1)):
    if key:
        put(key,field,wait);put(english[c[text]],text,.40)
        if key.startswith('o-'):put(key,field,.50)          # these recordings say the phrase once
 total=sum(pads)+sum(len(p[2]) for p in parts);secs=total/R;frames=math.ceil(FPS*max(12.0,secs+2.65));assert frames<=34*FPS
 track=np.zeros(frames*SPF,dtype='<f4');segments=[];t=0;filters=[VF,'tpad=stop_mode=clone:stop='+str(frames-1)]
 for i,(key,field,buf) in enumerate(parts):
    t+=pads[i];end=t+len(buf);track[t:end]=buf
    x0,y0,width,height=geometry['boxes'][field];y=2*int(round((y0*2.5+5)/2));h=2*int(round((height*2.5-10)/2));a=int(t//SPF);b=int((end-1)//SPF)
    assert (not segments or segments[-1]['last']<a) and y>260 and h>=35 and y+h<1395
    # Identify the spoken line, not a fake button. The card itself stays still for easy reading.
    filters.append(f"drawbox=x=20:y={y}:w=12:h={h}:t=fill:color=0xc45728:enable='between(n,{a},{b})'")
    segments.append(dict(field=field,id=key,clip=audio[key]['sha'],sample=t,end=end,first=a,last=b,y=y,h=h));t=end
 return track,','.join(filters),dict(date=c['date'],version=VERSION,plate=geometry['plateSha'],frames=frames,segments=segments)

def encode(i):
 c=D[i];stamp=c['date'];r=cards[i];assert r['date']==stamp and r['ok'];png=PLATES/(stamp+'.png');assert sha(png)==r['plateSha']
 track,vf,m=arrange(c,r);final=MOV/(stamp+'.mp4');CACHE=LOG/'renders';CACHE.mkdir(exist_ok=True);rec=CACHE/(stamp+'.json');t0=time.monotonic()
 label=credit(c,full=True)+'. Hawaiian phrases are original recordings.'
 args=['-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1','-vf',vf,'-c:v','libx264','-tune','stillimage','-pix_fmt','yuv420p','-profile:v','main','-level:v','4.0','-threads:v','2','-preset','veryfast','-crf','15','-g','240','-sc_threshold','0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:a','aac','-profile:a','aac_low','-ar',str(R),'-ac','1','-b:a','112k','-metadata','title='+c['name'],'-metadata','comment='+label,'-movflags','+faststart']
 fingerprint=sha256(jsdump([m,args]).encode()).hexdigest();m['recipe']=fingerprint
 if rec.is_file() and final.is_file():
    old=json.loads(rec.read_text());
    if old.get('recipe')==fingerprint and sha(final)==old['sha']:return old
 with tempfile.TemporaryDirectory(prefix='readaloud-') as tmp:
    candidate=Path(tmp)/(stamp+'.mp4')
    cmd=['ffmpeg','-v','error','-xerror','-n','-nostdin','-filter_threads','1','-framerate',str(FPS),'-threads','1','-i',png,'-f','f32le','-ar',str(R),'-ac','1','-i','pipe:0',*args,candidate]
    sp.run(cmd,input=track.tobytes(),check=True,timeout=120)
    stats=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=codec_name,width,height,duration,nb_frames',candidate]));v,a=stats['streams'];assert (v['width'],v['height'])==(1080,1440) and a['codec_name']=='aac' and v['codec_name']=='h264';assert int(v['nb_frames'])==m['frames'] and abs(float(a['duration'])-len(track)/R)<.025,stats
    m.update(sha=sha(candidate),bytes=candidate.stat().st_size);assert m['bytes']<3000000
    # Only replace our own prior output, never an unknown video with the same date.
    if final.exists() and (not rec.is_file() or sha(final)!=json.loads(rec.read_text()).get('sha')):raise RuntimeError('Unexpected existing video '+stamp)
    candidate.replace(final);rec.write_text(jsdump(m))
 return m

def assemble(mode='first'):
 MOV.mkdir(exist_ok=True);r=[];start=time.monotonic();rows=[0] if mode=='first' else (PRE if mode=='preview' else list(range(len(D))))
 with ThreadPoolExecutor(max_workers=2) as pool:
  for m in pool.map(encode,rows):
   r.append(m)
   if mode!='full' or len(r)%25==0:print(len(r),m['date'],m['bytes'],'bytes,',m['frames'],'frames',round(time.monotonic()-start,1),'s elapsed',flush=True)
 assert len(r)==len(rows);(LOG/('video-timeline.json' if mode=='full' else 'video-preview.json')).write_text(jsdump(r));print(len(r),'movies,',sum(x['bytes'] for x in r),'bytes,',min(x['frames'] for x in r)/FPS,'to',max(x['frames'] for x in r)/FPS,'seconds')
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'first';assert mode in ['first','preview','full'];assemble(mode)
