"""Original illustrative memory scenes, not street photos or navigational maps."""
from math import sin,cos,pi
from random import Random
from html import escape

# theme, light, foreground; no image libraries, fonts, tile servers or remote assets.
SCENES={
 'redshore':('shore','sunrise','sail'),'tideline':('shore','sun','rock'),
 'calm':('ocean','mint','canoe'),'lagoon':('cove','clear','river'),
 'spring':('brook','mint','spring'),'lei':('ocean','pink','flowers'),
 'home':('shore','dusk','village'),'road':('field','day','road'),
 'echo':('ocean','clear','wave'),'canoe':('ocean','sunrise','canoe'),
 'hill':('cove','mint','hill'),'pasture':('field','day','fence'),
 'village':('field','clear','village'),'sunset':('field','dusk','hill'),
 'dune':('shore','mint','sail'),'rail':('field','sun','rail'),
 'reflection':('ocean','pink','garland'),'flower':('field','mint','yellow'),
 'bay':('cove','night','sail'),'river':('brook','cream','mud'),
 'lookout':('field','mint','hill'),'terrace':('field','clear','terrace'),
 'cove':('cove','sunrise','canoe'),'swirl':('ocean','mint','swirl'),
 'streams':('brook','mint','streams'),'fish':('ocean','day','fish'),
 'clouds':('field','day','clouds'),'tree':('field','dusk','tree'),
 'bend':('field','clear','road'),'fields':('field','cream','fence'),
 'point':('cove','sun','point'),'lagoons':('cove','clear','sail'),
 'flow':('brook','day','river'),'mullet':('ocean','clear','fish'),
 'songs':('ocean','sunrise','wave'),'rock':('shore','clear','rock'),
 'sails':('cove','dusk','sail'),'promenade':('shore','sun','village'),
 'spout':('brook','sun','spring'),'island':('cove','day','hill'),
 'whisper':('ocean','night','canoe'),'redreturn':('shore','sunrise','flowers')}
# sky, lower air, disc, far hills, near hills, horizon, shallows, near shore/field
PALETTES={
 'sunrise':'#a9ded9 #ffdea3 #ff9859 #72a5a0 #3a7973 #207f83 #59b6af #d9754f',
 'sun':'#a9dfdf #fff2c7 #ffb63e #6fa7a5 #337a70 #1d8288 #62c5b1 #efc47c',
 'day':'#8fd1e2 #d4ece0 #ffc653 #69a7a4 #367a70 #187489 #43a9ae #98b574',
 'mint':'#b3e1d4 #e7f0ce #ffc966 #6ea19a #3f8276 #277d82 #8cceba #ddcfa5',
 'pink':'#ffd5bd #ffe7ac #ee8050 #9b9a95 #516974 #216b79 #5aa8a0 #e8ab7e',
 'dusk':'#f2b291 #ffcf87 #fff6be #987389 #4c6174 #32596e #819e9e #bd7256',
 'clear':'#9fdced #e4f1e2 #ffb850 #6ca7b3 #247269 #1a7988 #5cb4ac #eacf8a',
 'cream':'#d6d8cc #ffecbb #e79652 #82968e #5e7760 #367970 #81aca0 #c6925a',
 'night':'#527c8e #96b4b8 #fff6ce #567386 #2e5365 #16485c #23717c #7b9187'}

def draw(c):
    scene=c['scene'];setting,light,feature=SCENES[scene]
    if c.get('visit',1)>1:
        # Return to a familiar scene at a different time of day.
        pool=[k for k in ('mint','dusk','clear','pink','sun','sunrise','cream','day') if k!=light]
        light=pool[(c['id']+2*(c['visit']-2))%len(pool)]
        if c.get('date')=='2027-12-31':light='dusk'
    sky,air,disc,far,mid,sea,tide,sand=PALETTES[light].split()
    rng=Random(71+c['n']*57)
    uid='view'+str(c['n'])
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 350" aria-hidden="true" focusable="false">']
    put=a.append
    def path(d,fill='none',extra=''):put(f'<path d="{d}" fill="{fill}" {extra}/>')
    def line(d,col,width=3,extra=''):path(d,'none',f'stroke="{col}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}')
    def dot(x,y,r,col):put(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>')
    def box(x,y,w,h,fill,rd=0):put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rd}" fill="{fill}"/>')
    def start(x,y,scale=1,angle=0):put(f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">')
    def end():put('</g>')
    def cloud(x,y,scale):
        start(x,y,scale);path('M0 0Q13 -10 28 -9Q39 -33 68 -22Q86 -55 115 -25Q136 -26 141 -13Q175 -16 188 0Z','#fff9e5','opacity=".74"');end()
    def sprig(x,y,scale,turn,col,vein):
        start(x,y,scale,turn)
        path('M0 0Q-49 -47 -11 -114Q-9 -119 0 -136Q27 -106 31 -66L11 -48L30 -57Q28 -23 0 0Z',col)
        line('M0 0Q9 -61 0 -129',vein,2.5,'opacity=".55"');end()
    def blossom(x,y,z,ang,gold=False):
        start(x,y,z,ang)
        for i in range(5):
            start(0,0,1,72*i);path('M0 2C-26 -4 -39 -31 -14 -43C12 -58 30 -29 7 -6Z','#fff7da' if not gold else '#ffb424');path('M0 3Q-21 -10 -16 -25Q0 -11 7 -12Z','#ffd060' if not gold else '#ea762e');end()
        dot(0,0,7,'#ea7a36' if not gold else '#9d4220');end()
    def palm(x,y,z,lean=0):
        start(x,y,z,lean)
        path('M-9 0Q-23 -102 18 -189L22 -187Q-11 -99 10 0Z','#253f3c')
        for angle,scale in [(-83,1),(-54,.84),(-12,.92),(32,.8),(64,1.04),(106,.8),(150,.65)]:
            start(19,-184,scale,angle)
            path('M0 2Q-12 -45 -2 -63Q2 -71 9 -83L9 -60L18 -94Q29 -107 62 -110Q45 -97 39 -77L22 -62L34 -68L20 -45L9 -42L17 -39L8 -24L1 0Z','#174e48');end()
        end()
    def tree(x,y,z):
        start(x,y,z);path('M-6 1L-10 -57L-49 -87L-43 -94L-4 -66L23 -98L31 -95L4 -55L8 0Z','#3f4032')
        path('M-76 -68Q-102 -75 -86 -96Q-87 -110 -67 -106Q-65 -122 -47 -122Q-35 -139 -15 -130Q0 -148 18 -129Q41 -135 48 -115Q81 -113 85 -94Q110 -78 77 -67L53 -70Q32 -56 8 -69Q-10 -58 -27 -68Q-60 -59 -76 -68Z','#235746')
        path('M-87 -90Q-85 -111 -67 -106Q-65 -122 -47 -122Q-35 -139 -15 -130Q0 -148 18 -129L36 -118Q18 -121 9 -110Q-12 -114 -19 -101Q-52 -110 -87 -90Z','#477650');end()
    def house(x,y,z,col):
        start(x,y,z);box(-32,-35,67,35,'#fff0c5');path('M-41 -31L-10 -58H20L45 -31Z',col);box(7,-21,14,21,'#435e58');box(-22,-21,15,11,'#507870');end()
    def boat(x,y,z,kind):
        start(x,y,z)
        if kind=='sail':
            path('M-66 -7L2 -7L2 -110Q-14 -74 -66 -7Z','#fff8df');path('M10 -84L10 -7H56Q50 -42 10 -84Z','#e7784f');line('M6 -115V5','#28494b',3)
            path('M-78 0H68L47 16H-53Z','#274447');line('M-66 25H64M-39 33H36','#ffe8b0',4)
        else:
            path('M-125 -13C-63 -4 70 -3 122 -17L105 1C55 10 -69 9 -103 2Z','#7f3825');line('M-97 -9Q-8 2 106 -12','#ffc45a',5);line('M-55 -4L-72 18M34 -4L19 18','#2a4545',4);path('M-103 13Q-39 17 59 10L40 23H-79Z','#263f3e')
        end()
    # Sky, transparent bands of warm air and sun.
    put(f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{air}"/></linearGradient></defs>')
    box(0,0,900,207,f'url(#{uid})')
    sx=711+rng.randrange(-30,47); sy=112+rng.randrange(-41,13)
    if light=='dusk':sy=139
    dot(sx,sy,58 if light!='night' else 34,disc)
    for i in range(3):
        line(f'M{sx-60+i*8} {sy+24+i*9}h{120-i*16}',air,2,'opacity=".5"')
    cloud(-26,58,.94);cloud(329,50,.77);cloud(752,106,.86)
    if feature=='clouds':
        for x,y,z in [(386,91,1.35),(592,57,1.24),(677,129,1.65),(832,38,.77)]:cloud(x,y,z)
    if light=='night':
        for _ in range(18):dot(rng.randint(12,893),rng.randint(8,96),rng.choice([1,2,3]),'#fff3c9')
    for x,y,z in [(574,57,.78),(602,39,.54),(637,60,.5)]:
        start(x,y,z);line('M-23 -4Q-7 -5 0 7Q11 -10 24 -9','#24524c',4);end()
    # The skyline is an illustration; the places are not geocoded.
    base=rng.randrange(90,158)
    path(f'M0 160L130 {base}L168 {base+16}L239 107L287 128L326 100L395 140L422 123L485 153L526 138L581 160L608 149L659 175L710 166L780 175L827 154L900 133V220H0Z',far)
    path('M0 127L120 142L183 134L229 165L252 153L305 165L379 139L414 152L500 168L553 172L600 190L750 187L844 163L900 170V218H0Z',mid)
    if feature in ['hill','point','tree','road']:
        path('M343 205C415 207 491 196 546 168Q644 104 687 149Q714 179 749 181L818 203Z','#286351')
        path('M564 162Q654 105 686 151Q663 129 609 187L500 195Z','#68875a')
    if setting=='field':
        box(0,193,900,159,'#88a56b' if light!='dusk' else '#778068')
        path('M0 227Q280 164 616 224T900 214V350H0Z','#bbbd73' if light!='dusk' else '#b48c62')
        path('M-15 269Q132 300 422 252T916 249L926 353H-5Z','#50917a' if feature=='terrace' else '#77a166')
        if feature in ['terrace','fence','village','clouds','hill','tree','yellow']:
            for j in range(4):line(f'M400 {211+14*j}Q575 {190+j*30} 950 {211+24*j}',('#e2c275' if feature!='terrace' else '#c3e7d4'),5)
        if feature=='road':
            path('M608 190Q808 202 708 235Q412 301 797 365H472C184 277 894 214 608 190Z','#e0d2ad');path('M612 191Q799 202 688 235Q406 301 747 355H506C228 276 886 218 612 191Z','#505b54');line('M608 191Q781 213 637 238T615 365','#f9da85',4,'stroke-dasharray="23 12"')
        if feature=='rail':
            for i in range(3):box(453+i*167,209,17,116,'#d6c5a4')
            line('M390 234L912 186','#f3dcc6',20);start(699,201,1,-5.5);path('M-159 -41H106Q141 -40 156 -4H-159Z','#f9f8e9');box(-159,-12,313,9,'#447d7f')
            for i in range(8):box(-150+i*34,-34,25,17,'#304a56',4)
            path('M125 -34Q143 -28 151 -12H134Z','#304a56');end()
        if feature=='fence':
            line('M-17 279L944 229M-30 311L907 255','#715335',8)
            for j in range(7):start(60+j*148,307-j*6,1,-3+j%4);box(-8,-61,17,91,'#553e2e',4);end()
        if feature in ['tree','village','fence','clouds','yellow']:tree(774,256,1.35 if feature=='tree' else .69)
        if feature in ['village','road']:house(557,219,.91,'#aa5634');house(801,246,1.17,'#c5633c');palm(841,251,.51,6)
    else:
        box(0,192,900,173,sea)
        path('M0 224Q189 207 440 232T960 215V355H0Z',tide)
        for j in range(26):
            x=rng.randint(0,905);y=rng.randint(201,331);w=rng.randint(12,115);line(f'M{x} {y}l{w} -1',rng.choice([sea,'#e6f4df','#fdedba']),rng.choice([2,3,4]),'opacity=".55"')
        for j in range(6):
            half=rng.randint(12,49);line(f'M{sx-half} {198+j*8}h{half*2}','#fff1c1',3,'opacity=".85"')
        if setting=='shore':
            if scene in ['tideline','redshore','redreturn']:sand='#d8734f' if scene!='tideline' else '#c76542'
            path('M-10 222Q82 208 261 251T618 280Q742 297 921 263V370H-10Z','#fff4cd')
            path('M-10 229Q105 221 268 260T606 291Q741 309 917 275V364H-10Z',sand)
            path('M110 256Q333 325 571 301T932 307L930 373H0Z','#f5c682','opacity=".66"')
            for i in range(19):dot(rng.randint(58,829),rng.randint(302,348),rng.choice([1,2,3]),'#ae5c39')
        if setting=='cove':
            path('M0 183Q179 176 281 217Q380 236 500 216Q366 271 0 239Z','#427e66');path('M900 176Q844 163 815 195Q799 213 725 215Q819 239 911 228Z','#276a5b')
            path('M0 282Q164 314 281 283C391 255 385 348 635 305Q763 285 913 229V365H0Z','#fff0cd');path('M0 300Q139 320 285 294C422 267 421 356 638 318Q732 301 920 241V365H0Z',sand)
        if setting=='brook':
            path('M-5 178Q224 173 430 204T763 191L813 197Q477 231 571 240Q630 244 649 250Q332 317 286 356H-5Z','#68985c')
            path('M915 188Q715 193 688 233T548 294Q555 301 757 356H918Z','#468569')
            if feature=='mud':path('M745 192C570 212 769 246 442 291L276 350H714Q450 295 614 270T745 192Z','#b6784a')
            if feature=='streams':
                for j in (0,53,105):line(f'M{839+j} 207Q{650+j} 251 {802+j} 348','#afe0c9',12)
            tree(836,214,.81)
        if feature=='village':house(601,196,.78,'#965135');house(795,192,.96,'#8c4432');palm(846,203,.61,-5)
        if feature in ['canoe','sail']:boat(657 if setting=='cove' else 671,246,.60 if feature=='sail' else .84,feature)
        if feature in ['swirl','spring']:
            for j in range(4):
                put(f'<ellipse cx="620" cy="268" rx="{35+j*32}" ry="{7+j*7}" fill="none" stroke="#eaf6d7" stroke-width="4"/>')
            if feature=='spring':
                for x,y in ((579,221),(606,206),(627,189),(649,211),(670,226)):
                    dot(x,y,6,'#fffde5');line(f'M620 265Q628 206 {x} {y+17}','#d7f0e7',5)
        if feature=='wave':
            path('M0 277Q172 211 362 267T651 240Q775 176 842 230Q777 212 776 269Q798 300 900 258V358H0Z','#157789')
            line('M215 249C413 255 486 321 656 234Q763 172 830 223Q787 211 773 249','#fff8db',9)
            for j in range(3):line(f'M{755+9*j} {219+12*j}Q{725-9*j} 307 {456-21*j} {310+18*j}','#96d5c5',4)
        if feature=='fish':
            for x,y,z,ang in [(511,227,.65,-8),(606,266,.89,-12),(743,240,.55,-6),(450,304,.68,8),(669,323,.52,3)]:
                start(x,y,z,ang);path('M-62 -20L-37 -3Q6 -30 56 0Q15 26 -37 3L-65 20L-56 0Z','#f4ecd4');path('M-38 -3Q6 -30 56 0Q26 -6 -38 2Z','#accaca');dot(34,-3,4,'#1b514a');end()
        if feature=='rock':
            for x,y,z in [(576,286,.58),(671,282,.86),(762,290,.49)]:
                start(x,y,z);path('M-77 9L-63 -26L-10 -45L37 -37L62 11Z','#4b514b');path('M-60 -26L-9 -45L16 -40L-31 6H-70Z','#777762');end()
    if feature in ['garland','flowers','yellow']:
        if feature=='garland':
            for j in range(18):
                theta=j*2*pi/18;blossom(int(691+124*cos(theta)),int(250+42*sin(theta)),.43,12*j,j%2==0)
        else:
            for ang,col in [(-50,'#387b53'),(23,'#235d46'),(65,'#286656')]:sprig(763,335,1.23,ang,col,'#c6da87')
            for x,y,z,ag in [(668,260,1.28,28),(785,229,1.05,10),(741,304,1.08,43)]:blossom(x,y,z,ag,feature=='yellow')
    if feature in ['sail','canoe','wave','river','hill','rail','point','road','streams','rock']:
        palm(884,335,.95 if feature!='road' else .84,-17)
        if scene in ['redshore','calm','lagoons','tideline']:palm(812,348,.64,-2)
    # Printed sign. Use a known typographic width for Latin map cues; the full spelling is live below it.
    label=c['sign'].upper(); widths={k:v for k,v in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ ',[722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278])}
    ems=sum(widths.get(ch,680) for ch in label)/1000
    fs=min(58,round(505/ems,2)); textw=round(ems*fs);sw=textw+68;sh=93
    box(120,104,26,240,'#a99870');box(120,125,8,211,'#746b50');box(132,159,8,161,'#d2b989')
    start(48,88,1,-1.5);box(4,6,sw,sh,'#163c36',13);box(0,0,sw,sh,'#075c4d',13)
    put(f'<rect x="6" y="6" width="{sw-12}" height="{sh-12}" rx="9" fill="none" stroke="#fffce7" stroke-width="3"/>')
    for x in [18,sw-18]:dot(x,47,3.2,'#baccaf')
    put(f'<text x="{sw/2}" y="{round(46+fs*.35)}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="#fffdf3" font-family="Arial,Helvetica,sans-serif" textLength="{textw}" lengthAdjust="spacingAndGlyphs">{escape(label)}</text>');end()
    # Foreground coastal foliage.
    path('M0 265Q36 299 73 302T192 332Q242 336 273 350H0Z','#194c3d')
    for x,y,z,angle,col in [(59,358,1.23,-25,'#0d584d'),(8,355,1.09,13,'#669554'),(72,350,1.16,39,'#246942'),(121,370,1.1,37,'#669554'),(82,369,.96,-2,'#2a7b57'),(175,369,.8,66,'#458759'),(201,373,.71,8,'#305f3c'),(875,367,.78,34,'#326b47'),(887,372,.59,-41,'#204c40')]:sprig(x,y,z,angle,col,'#bad477')
    if feature not in ['yellow','flowers','garland'] and scene not in ['fields','night','pasture']:
        blossom(58,312,.68,11,scene in ['redshore','home','calm','point']);blossom(129,337,.41,33)
    put('</svg>');return ''.join(a)
