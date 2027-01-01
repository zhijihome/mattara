"""集市像素小镇：给帖子画一张竖版像素封面。

不加边框，不重复帖子标题；想写字就写一句短的，落在画里。大块平色，少颗粒。
素材全部原创，只靠 Pillow 画，不联网、不用画图模型。120×160 画布，放大十倍存 PNG。

用法：draw("海边列车", time="傍晚", weather="晴", tone="原色", props=["猫"]) -> PNG bytes
加场景：写一个 _xxx(t, w) 返回 (画布, 摆件位)，登记到 SCENES。
"""
import io, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H=120,160
def hx(c): c=c.lstrip('#'); return tuple(int(c[i:i+2],16) for i in (0,2,4))
def mix(a,b,t): return tuple(int(p+(q-p)*t) for p,q in zip(a,b))
INK='#2b2033'
class L:
    """一层透明画布。物件各画各的，描好边再放进场景。"""
    def __init__(s,w=W,h=H,seed=1): s.w,s.h=w,h; s.im=Image.new('RGBA',(w,h),(0,0,0,0)); s.p=s.im.load(); s.r=random.Random(seed)
    def dot(s,x,y,c):
        x,y=int(x),int(y)
        if 0<=x<s.w and 0<=y<s.h: s.p[x,y]=(hx(c) if isinstance(c,str) else c[:3])+(255,)
    def box(s,x,y,w,h,c):
        for j in range(int(h)):
            for i in range(int(w)): s.dot(x+i,y+j,c)
    def ell(s,cx,cy,rx,ry,c):
        for y in range(int(cy-ry)-1,int(cy+ry)+2):
            for x in range(int(cx-rx)-1,int(cx+rx)+2):
                if ((x-cx)/(rx+.3))**2+((y-cy)/(ry+.3))**2<=1: s.dot(x,y,c)
    def line(s,x0,y0,x1,y1,c):
        n=int(max(abs(x1-x0),abs(y1-y0),1))
        for i in range(n+1): s.dot(round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n),c)
    def art(s,x,y,rows,pal):
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch in pal: s.dot(x+i,y+j,pal[ch])
    def put(s,o,x,y): s.im.alpha_composite(o.im,(int(x),int(y))) if x>=0 and y>=0 else s._neg(o,int(x),int(y)); s.p=s.im.load()
    def _neg(s,o,x,y):
        t=Image.new('RGBA',s.im.size,(0,0,0,0)); t.paste(o.im,(x,y)); s.im.alpha_composite(t)
    def edge(s,c=INK):
        src=s.im.copy().load()
        for y in range(s.h):
            for x in range(s.w):
                if src[x,y][3]==0 and any(0<=x+a<s.w and 0<=y+b<s.h and src[x+a,y+b][3] for a,b in ((1,0),(-1,0),(0,1),(0,-1))): s.dot(x,y,c)
        return s
    def shade(s,x,y,w,h=2,k=.32):
        for j in range(h):
            for i in range(w):
                a,b=int(x+i),int(y+j)
                if 0<=a<s.w and 0<=b<s.h and s.p[a,b][3] and not((i<1 or i>=w-1) and h>1): s.p[a,b]=mix(s.p[a,b][:3],hx('#20183a'),k)+(255,)
def S(w,h,seed=1): return L(w,h,seed)
# ---------- 物件 ----------
def crystal(col='blue',big=1):
    a,b,c,d={'blue':('#2f6fc4','#55a8ea','#a5e4fb','#f2ffff'),'green':('#2c8a6c','#4fc596','#a8f0c4','#f4fff0'),'pink':('#b5487f','#e57fae','#fbc0d8','#fff4fa'),'amber':('#c56a2a','#f0a03f','#ffd985','#fffbe0')}[col]
    o=S(19,22)
    def shard(x,y,w,h):
        m=x+w//2
        for j in range(h):
            k=min(w//2,int(j*.75)) if j<h-2 else w//2-(j-h+2)
            for i in range(-k,k+1): o.dot(m+i,y+j,a if i>k*.45 else b if i>-k*.35 else c)
        o.line(m-max(0,w//4),y+4,m-max(0,w//4),y+h-5,d)
    shard(2,9,5,11); shard(12,7,6,13); shard(5,1,9,19); return o.edge('#1d2c55')
def ore(c='#e9b04a'):
    o=S(18,12); o.ell(8.5,6.5,7,4.3,'#6d6a7f'); o.ell(7,5,5,2.6,'#8f8ca3'); o.ell(5.5,4,2.4,1.2,'#b9b6c9')
    for x,y in ((10,4),(13,7),(6,8),(9,8)): o.box(x,y,2,2,c); o.dot(x,y,'#fff3c8')
    return o.edge()
def toolbox():
    o=S(24,17); o.box(8,1,8,1,'#c9ccd6'); o.box(7,2,2,3,'#9a9eb0'); o.box(15,2,2,3,'#9a9eb0')
    o.box(1,5,22,11,'#c8483f'); o.box(1,5,22,1,'#f08a70'); o.box(1,9,22,1,'#8f2f3a'); o.box(1,14,22,2,'#a33a3d'); o.box(10,8,4,4,'#f0c45c'); o.box(11,9,2,2,'#8a5a2a'); o.box(2,6,1,8,'#e46a58'); return o.edge()
def scroll(open_=1):
    o=S(20,22); o.box(3,3,14,16,'#f2dfb4'); o.box(3,3,2,16,'#fdf2d3'); o.box(15,3,2,16,'#d9bd8b')
    for y in (0,18): o.box(1,y+1,18,3,'#e3c68f'); o.box(1,y+1,18,1,'#fff3d2'); o.box(0,y+1,1,3,'#a8663f'); o.box(19,y+1,1,3,'#a8663f')
    for y,w in ((6,8),(8,6),(14,7)): o.box(6,y,w,1,'#a8805a')
    o.box(7,10,3,3,'#c8483f'); o.line(10,12,13,11,'#a8805a'); return o.edge()
def potion(c='#e0567a',h='#ffb3c6'):
    o=S(11,14); o.box(4,1,3,2,'#b98a58'); o.box(4,3,3,3,'#d9eef0'); o.ell(5,9,4,3.6,c); o.box(2,7,7,1,'#d9eef0'); o.box(3,8,1,3,h); o.dot(7,10,h); return o.edge()
def book(c,h): o=S(6,13); o.box(1,1,4,11,c); o.box(1,1,1,11,h); o.box(1,3,4,1,h); o.box(1,9,4,1,h); return o
def lantern(c='#ffc65c'):
    o=S(9,14); o.box(3,0,3,1,'#6b4a3a'); o.box(4,0,1,3,'#6b4a3a'); o.box(2,2,5,2,'#5a3a3a'); o.box(1,4,7,6,c); o.box(3,5,3,4,'#fff6cf'); o.box(1,4,1,6,'#5a3a3a'); o.box(7,4,1,6,'#5a3a3a'); o.box(1,10,7,2,'#5a3a3a'); return o
def barrel():
    o=S(18,21); o.box(2,2,14,17,'#a5683f'); o.box(1,5,16,11,'#a5683f')
    for x in (5,9,13): o.box(x,2,1,17,'#80492f')
    o.box(2,3,3,15,'#c98a58')
    for y in (5,14): o.box(1,y,16,2,'#6d7289'); o.box(1,y,16,1,'#a7adbf')
    o.ell(8.5,2.5,6.5,1.6,'#c98a58'); o.ell(8.5,2.5,4.5,.7,'#80492f'); return o.edge()
def crate(c=('#e4674f','#ffb08f')):
    o=S(20,17);
    for x in (3,8,13): o.ell(x+1,4,2.4,2.4,c[0]); o.dot(x,3,c[1]); o.dot(x+1,1,'#5c8f45')
    o.box(1,6,18,10,'#b87a4a'); o.box(1,6,18,1,'#e6b57c'); o.box(1,11,18,1,'#7f4c33'); o.box(1,6,2,10,'#94603c'); o.box(17,6,2,10,'#94603c'); return o.edge()
def mug():
    o=S(13,13); o.box(1,3,8,9,'#b87a4a'); o.box(1,3,2,9,'#d9a070'); o.box(5,3,1,9,'#94603c'); o.box(1,5,8,1,'#a7adbf'); o.box(1,10,8,1,'#a7adbf'); o.box(9,5,3,1,'#b87a4a'); o.box(11,5,1,5,'#b87a4a'); o.box(9,9,3,1,'#b87a4a'); o.box(1,1,8,2,'#fff8e6'); o.box(2,0,3,1,'#fff8e6'); o.box(7,3,1,2,'#fff8e6'); return o.edge()
def chest():
    o=S(26,20); o.box(2,2,22,7,'#a85d38'); o.box(3,1,20,1,'#cf8a55'); o.box(2,9,22,10,'#8f4b32'); o.box(2,9,22,1,'#4a2a2c');
    for x in (4,20): o.box(x,1,2,18,'#e0ac45'); o.box(x,1,1,18,'#ffe08a')
    o.box(2,2,22,1,'#cf8a55'); o.box(11,7,4,6,'#f0c45c'); o.box(12,9,2,2,'#5a3a3a'); return o.edge()
def flower(c,h,k=0):
    o=S(7,9); o.box(3,4,1,5,'#3f7f45'); o.dot(2,6,'#6db35c'); o.dot(4,7,'#6db35c'); o.art(1,0,['.cc..','cchc.','chycc','.ccc.'],{'c':c,'h':h,'y':'#ffe38a'}) ; return o
def tree(h=50,w=34,c=('#2f6b4a','#468f52','#78bd5c','#b4e07a'),seed=3):
    o=S(w,h,seed); m=w//2; o.box(m-3,h-18,6,17,'#7f4f38'); o.box(m-3,h-18,2,17,'#a87048'); o.box(m-5,h-3,10,2,'#7f4f38')
    pts=[(0,0,.40),(-.24,.10,.28),(.24,.10,.28),(-.1,.3,.30),(.14,.32,.27),(0,-.14,.28)]
    for t in range(4):
        for dx,dy,r in pts:
            rr=w*r-t*2.6
            if rr>1: o.ell(m+dx*w-t*1.1,h*.34+dy*h*.62-t*1.6,rr,rr*.86,c[0] if t==0 else c[1] if t==1 else c[2] if t==2 and r>.28 else c[1])
    for _ in range(w*2):
        x,y=o.r.randrange(2,w-2),o.r.randrange(2,int(h*.62))
        if o.p[x,y][3] and y>3: q=c[3] if y<h*.28 else c[0]; o.dot(x,y,q); o.dot(x+1,y,q) if o.p[min(w-1,x+1),y][3] else None
    return o.edge('#1c3a38')
def pine(h=54,w=26,c=('#1d4a4c','#2f6d5f','#5b9a72')):
    o=S(w,h); m=w//2; o.box(m-2,h-6,4,5,'#5c3c34')
    for i in range(h-7):
        k=min(m-2,1+(i%11)*.55+i*.17); o.box(m-k,1+i,2*k+1,1,c[0] if i%11>8 else c[1]); o.box(m-k,1+i,max(1,k*.6),1,c[2] if i%11<7 and i%11>2 else c[1])
    return o.edge('#102c35')
def noticepaper(w,h,c='#f2dfb4',pin='#d2503f',kind=0,seed=1):
    o=S(w+2,h+3,seed); o.box(1,2,w,h,c); o.box(1,2,w,1,'#fff6dd'); o.box(1,h+1,w,1,'#cdb07c'); o.box(w-1,h,2,2,'#cdb07c')
    if kind==0:
        for y in range(6,h-2,2): o.box(3,y,o.r.randrange(w//2,w-4),1,'#a8805a')
    if kind==1: o.ell(w//2+.5,h//2+.5,3,3.4,'#5f5470'); o.box(w//2-2,h//2+4,7,2,'#5f5470'); o.dot(w//2,h//2,'#f2dfb4'); o.dot(w//2+2,h//2,'#f2dfb4'); o.box(3,h-1,w-4,1,'#c8483f')
    if kind==2:
        o.ell(w*.35,h*.5,w*.24,h*.2,'#9cc08a'); o.ell(w*.7,h*.66,w*.16,h*.14,'#9cc08a')
        for i in range(7):
            if i%2==0: o.dot(4+i*(w-8)/6,h-3-abs(math.sin(i))*h*.35,'#8a5040')
        x,y=int(w*.72),int(h*.4); o.line(x-1,y-1,x+2,y+2,'#d2503f'); o.line(x+2,y-1,x-1,y+2,'#d2503f')
    if kind==3: o.ell(w//2+.5,h//2+1,4,4,'#e0ac45'); o.ell(w//2+.5,h//2+1,2,2,'#fff0b0')
    o.edge('#5c3a33'); o.box(w//2,1,2,2,pin); o.dot(w//2,1,'#ffd0c0'); return o
def cat():
    o=S(17,17); c,d,h='#e38b4f','#b9623c','#ffc890'
    o.ell(8,11,4.6,4.4,c); o.box(3,2,11,7,c); o.art(3,0,['c.......c','cc.....cc','ccccccccc'],{'c':c}) ; o.box(3,2,2,6,h); o.box(6,2,1,2,d); o.box(8,2,1,2,d); o.box(10,2,1,2,d)
    o.box(5,5,1,2,'#3a2638'); o.box(10,5,1,2,'#3a2638'); o.box(7,7,2,1,'#fff0d6'); o.dot(7,6,'#d2503f'); o.box(6,10,4,5,'#fff0d6'); o.box(5,15,2,1,'#fff0d6'); o.box(9,15,2,1,'#fff0d6'); o.line(13,14,15,10,c); o.dot(15,9,d); return o.edge()
def merchant():
    o=S(34,44); a,b,c='#3b3466','#574c8f','#7f72b8'
    for i in range(30): k=7+i*.27; o.box(17-k,13+i,2*k,1,a if i%9>6 else b)
    for i in range(28): o.box(17-(7+i*.27),14+i,2,1,c)
    o.ell(17,11,8.5,8.5,b); o.ell(17,13,6,6.2,'#1f1833'); o.box(15,1,4,3,b); o.box(11,4,3,6,c)
    o.box(13,12,2,3,'#ffe38a'); o.box(19,12,2,3,'#ffe38a'); o.box(12,19,10,2,'#e0ac45'); o.box(16,19,2,4,'#ffe08a'); o.box(5,28,5,3,'#e8b48f'); o.box(24,28,5,3,'#e8b48f'); return o.edge('#1a1430')
def house(wall='#f1ddb5',roof=('#a8433f','#d2654f','#f09a72'),lit=0):
    o=S(64,62); win=('#ffd77a','#fff3c0') if lit else ('#8ec9e0','#d7f3fa')
    o.box(8,30,48,30,wall); o.box(8,30,48,3,mix(hx(wall),hx('#6b4a4a'),.45));
    for x in (8,30,54): o.box(x,30,2,30,'#8a5a42'); o.dot(x,31,'#b98662')
    o.box(8,58,48,2,'#8f8ca3')
    for x in range(9,55,5): o.box(x,58,3,1,'#b9b6c9')
    for i in range(24):
        y=9+i; k=14+i*.72
        for x in range(int(32-k),int(32+k)): o.dot(x,y,roof[0] if i%6==5 else roof[2] if i%6==0 else roof[1] if (x+(i//6%2)*3)%6 else roof[0])
    o.box(15,8,34,2,roof[2]); o.box(0,32,64,2,'#6b3b3a')
    o.box(43,1,8,13,'#a8756a'); o.box(43,1,2,13,'#cf9c88'); o.box(42,0,10,2,'#7f5450'); o.box(45,6,3,1,'#7f5450'); o.box(47,10,3,1,'#7f5450')
    o.box(25,40,13,18,'#7f4c33'); o.box(26,41,11,17,'#a8663f');
    for x in (29,33): o.box(x,41,1,17,'#7f4c33')
    o.box(34,50,2,2,'#ffe08a'); o.box(24,58,15,2,'#b9b6c9'); o.box(29,43,5,4,win[0]);
    for x in (12,42): o.box(x,39,11,11,'#7f4c33'); o.box(x+1,40,9,9,win[0]); o.box(x+1,40,9,2,win[1]); o.box(x+5,40,1,9,'#7f4c33'); o.box(x+1,44,9,1,'#7f4c33'); o.box(x-1,50,13,3,'#a8663f'); [o.box(x+k,49,2,2,c) for k,c in ((0,'#e57fae'),(3,'#ffd985'),(6,'#e57fae'),(9,'#fff0d6'))]; o.box(x,51,11,1,'#5ca85a')
    o.box(25,17,14,11,'#f1ddb5'); o.box(28,19,8,8,'#7f4c33'); o.box(29,20,6,6,win[0]); o.box(31,20,1,6,'#7f4c33');
    for i in range(7): o.box(31-i*1.2,11+i,2+i*2.4,1,roof[2] if i<2 else roof[0])
    return o.edge()

def radio():
    o=S(22,16); o.box(1,4,20,11,'#d98172'); o.box(1,4,20,2,'#f2ab94'); o.box(3,7,8,6,'#5a3a42'); [o.box(4,y,6,1,'#8a5a5c') for y in (8,10)]; o.box(13,7,6,2,'#fff0d6'); o.box(13,11,2,2,'#ffe08a'); o.box(17,11,2,2,'#ffe08a'); o.line(16,3,20,0,'#9a9eb0'); return o.edge()
def cake():
    o=S(18,15); o.box(2,6,14,6,'#f6d9a8'); o.box(2,8,14,1,'#e57f6a'); o.box(2,4,14,3,'#fff6ea'); [o.box(x,7,2,1+x%3,'#fff6ea') for x in (3,7,12)]; o.ell(9,2.5,1.6,1.6,'#d2503f'); o.box(1,12,16,2,'#cfd6e2'); return o.edge()
def letter():
    o=S(18,13); o.box(1,1,16,11,'#fff3d8'); o.box(1,11,16,1,'#d9bd8b'); o.line(1,1,8,7,'#d9bd8b'); o.line(16,1,9,7,'#d9bd8b'); o.ell(8.5,7,1.8,1.8,'#c8483f'); return o.edge()
def books():
    o=S(30,18)
    for y,x,w,c,h in ((12,1,28,'#4f7f86','#7db2b3'),(7,4,23,'#d98172','#f2ab94'),(2,2,25,'#e0b45c','#f6d58a')): o.box(x,y,w,5,c); o.box(x,y,w,1,h); o.box(x+w-3,y+2,3,2,'#fff0d6')
    return o.edge()
def cup():
    o=S(18,26); o.box(1,13,12,11,'#fff0d6'); o.box(10,13,3,11,'#e6cda8'); o.box(1,23,12,2,'#d9b892'); o.box(2,14,8,1,'#8a5040'); o.box(13,15,2,1,'#fff0d6'); o.box(15,16,1,4,'#fff0d6'); o.box(13,20,2,1,'#e6cda8'); o.edge()
    for k in range(10): o.dot(6+round(math.sin(k*.6)*1.4),10-k,'#f5e9e0')
    return o
def plant():
    o=S(24,28); o.box(6,16,12,10,'#c98a62'); o.box(6,16,3,10,'#dba27a'); o.box(4,14,16,3,'#e0a878')
    for x,y,r in ((11,5,3.6),(6,9,3),(17,8,3.4),(11,11,3.6),(4,12,2),(20,12,2)): o.ell(x,y,r,r*.9,'#4f835f')
    for x,y in ((10,4),(5,8),(16,7),(10,10)): o.ell(x,y,1.7,1.3,'#82b57a')
    return o.edge()
def lamp(): o=S(11,16); o.put(lantern(),1,1); return o.edge()
PROPS={'猫':cat,'水晶':crystal,'卷轴':scroll,'药水':potion,'工具箱':toolbox,'宝箱':chest,'书':books,'热饮':cup,'盆栽':plant,'提灯':lamp,'果箱':crate,'矿石':ore,'木桶':barrel,'收音机':radio,'蛋糕':cake,'信':letter}
def stand(l,o,cx,base,shadow=True):
    """把物件立在 base 这条线上（base 是脚下那一行）。"""
    b=o.im.getbbox(); w=b[2]-b[0]; x=int(cx-w/2); x=max(0,min(l.w-w,x))
    if shadow: l.shade(x-1,base-1,w+2,2,.25)
    l.put(o,x-b[0] if x>=b[0] else 0,base-b[3]+1)
# ---------- 天、云、雨雪、灯 ----------
SKY={('清晨',0):['#86addb','#a9c2e3','#d3cde0','#f3d3c9','#ffe4bd'],('白天',0):['#66aedd','#82c0e6','#a5d6ee','#cdeaf0','#f1f3df'],('傍晚',0):['#39457f','#55559a','#8467a5','#bd7ea4','#eb9d96','#ffc294','#ffdfa6'],('深夜',0):['#171e48','#222d60','#33417a','#4a588f'],
 ('清晨',1):['#6d80a0','#8697b0','#a3adbb','#c4bfc0'],('白天',1):['#5f7590','#768ca0','#8fa3ae','#abbabb'],('傍晚',1):['#434a72','#635f88','#877798','#ae929f'],('深夜',1):['#1a2140','#253054','#34436a','#46567c'],
 ('清晨',2):['#94a9c9','#b1c0d8','#cfd4e2','#ecdcdc'],('白天',2):['#94adc8','#b0c5d8','#ccdae5','#e5ecef'],('傍晚',2):['#555d8f','#7f78a5','#ad95b2','#dab6bd'],('深夜',2):['#1e2850','#2d3a68','#435383','#5f709c']}
WET={'晴':0,'雨':1,'雪':2,'花瓣':0}
CLOUD={'清晨':(('#fff1ea','#ebcfd2'),('#ffe0cf','#efbdb4')),'白天':(('#ffffff','#d9ebf2'),('#f6fbfb','#cfe4ee')),'傍晚':(('#eeb0ab','#cf8ea0'),('#a87bb0','#8a67a4')),'深夜':(('#5b679e','#46538a'),('#46538a','#3a4679'))}
def bands(l,cols,y0,y1,x0=0,x1=None):
    x1=l.w if x1 is None else x1; n=len(cols); ys=[round(y0+(y1-y0)*i/n) for i in range(n+1)]
    for i,c in enumerate(cols):
        l.box(x0,ys[i],x1-x0,ys[i+1]-ys[i],c)
        if i and x1-x0>60:                         # 交界处几道长条，代替抖色
            for c2,dy,lo,hi in ((cols[i-1],0,14,34),(cols[i-1],0,14,34),(c,-1,10,26)):
                w=l.r.randrange(lo,hi); x=l.r.randrange(x0-6,x1-8)
                for k in range(w):
                    if x0<=x+k<x1: l.dot(x+k,ys[i]+dy,c2)
def cloud(l,x,y,w,c,s):
    for cx,cy,r in ((.2,.0,.13),(.42,-.08,.2),(.64,-.02,.16),(.84,.03,.1)): l.ell(x+w*cx,y+w*cy,w*r*1.25,w*r,c)
    l.box(x+1,y+1,w-2,3,c); l.box(x+w*.12,y+3,w*.76,1,s); l.box(x+w*.5,y+1,w*.34,2,s)
def sky(l,t,w,y1,sun=(84,26,11),clouds=((4,38,42),(66,22,46)),x0=0,y0=0,x1=None,quiet=False):
    k=WET[w]; bands(l,SKY[t,k],y0,y1,x0,x1); wd=(x1 or l.w)-x0
    if k==0:
        if t in('深夜','傍晚'):
            for a,b in ((.1,.07),(.28,.04),(.48,.11),(.81,.05),(.9,.17),(.19,.2),(.38,.28),(.6,.24),(.94,.33))[:9 if t=='深夜' else 5]: l.dot(x0+a*wd,y0+b*(y1-y0),'#fff3d0')
        x,y,r=sun
        if t=='深夜': l.ell(x,y,r,r,'#fff1c6'); l.ell(x-r*.35,y-r*.25,r*.25,r*.17,'#efdca6'); l.ell(x+r*.35,y+r*.4,r*.18,r*.12,'#efdca6')
        elif t=='白天': l.ell(x,y,r*.8,r*.8,'#fff6cf')
        else: l.ell(x,y1-r*1.1,r*1.2,r*1.2,'#fff3c8')
    c=CLOUD[t]
    for i,(x,y,cw) in enumerate(() if quiet else clouds):      # 要写字就把云让开
        a,b=c[i%2]
        if k: q=SKY[t,k]; a,b=[('#%02x%02x%02x'%mix(hx(q[1]),hx(z),.5)) for z in (q[-1],q[0])]
        cloud(l,x,y,cw,a,b)
def fall(l,w,x0=0,y0=0,x1=None,y1=None,k=1):
    """雨丝、雪、花瓣。数量有意压得很少。"""
    x1=x1 or l.w; y1=y1 or l.h; r=random.Random(77); n=int((x1-x0)*(y1-y0)/19200*{'雨':34,'雪':46,'花瓣':26}.get(w,0)*k)
    for _ in range(n):
        x,y=r.randrange(x0,x1),r.randrange(y0,y1)
        if w=='雨': l.box(x,y,1,min(r.randrange(6,15),y1-y),'#bccfd9')
        if w=='雪': s=r.choice((1,2,2)); l.box(x,y,min(s,x1-x),min(s,y1-y),'#f6fafc')
        if w=='花瓣': c=r.choice(('#f7b8cd','#ffdbe5')); l.box(x,y,min(2,x1-x),1,c); l.dot(min(x+1,x1-1),min(y+1,y1-1),c)
def lite(l,cx,cy,rx,ry,c,k=.16,steps=2,y0=0,y1=H):
    """一圈一圈的平光，不抖色。"""
    g=hx(c)
    for s in range(steps):
        a,b=rx*(1-s*.3),ry*(1-s*.3)
        for y in range(max(y0,int(cy-b)),min(y1,l.h,int(cy+b)+1)):
            for x in range(max(0,int(cx-a)),min(l.w,int(cx+a)+1)):
                if ((x-cx)/a)**2+((y-cy)/b)**2<=1 and l.p[x,y][3]: l.p[x,y]=mix(l.p[x,y][:3],g,k)+(255,)
def wash(l,c,k):
    g=hx(c)
    for y in range(l.h):
        for x in range(l.w):
            if l.p[x,y][3]: l.p[x,y]=mix(l.p[x,y][:3],g,k)+(255,)
def hour(l,t,w):
    """户外的地面和物件随时辰、天气变色；天空不走这里。"""
    c={'清晨':('#ffe0c0',.08),'傍晚':('#d9705f',.13),'深夜':('#17204f',.42)}.get(t)
    if c: wash(l,*c)
    if w=='雨': wash(l,'#4a5a78',.16)
def view(l,shape,t,w,box,land=True,**kw):
    """透过窗洞看出去：先画在另一张上，再按窗形贴回来。"""
    x0,y0,x1,y1=box; v=L(l.w,l.h,6); sky(v,t,w,y1,x0=x0,y0=y0,x1=x1,**kw)
    if land:
        g=L(l.w,l.h); hill(g,y1-8,4,7,0,'#dfe8f0' if w=='雪' else '#7fa77c',y1,2,3); hour(g,t,w); v.put(g,0,0)
    fall(v,w,x0,y0,x1,y1,2.2)
    for y in range(y0,y1):
        for x in range(x0,x1):
            if shape(x,y): l.p[x,y]=v.p[x,y]
def hill(l,y,a,f,p,c,y1=None,a2=0,f2=1):
    for x in range(l.w): t=int(y-a*math.sin(x/f+p)-a2*math.sin(x/f2)); l.box(x,t,1,(y1 or l.h)-t,c)
def land(w,*rows):
    """一层层坡地：雪天整套换成雪色。"""
    g=L(); snow=('#b9c6dc','#cfdae8','#e4ecf3','#d6e1ec','#c6d4e4')
    for i,(y,a,f,p,c) in enumerate(rows): hill(g,y,a,f,p,snow[min(i,4)] if w=='雪' else c)
    return g
def dark(t): return t in('傍晚','深夜')
RECT=lambda x,y: True
# ---------- 场景：技术 ----------
def _workshop(t,w,q=False):
    l=L(seed=5); l.box(0,0,W,H,'#4d4666')
    for x,y in ((8,20),(28,12),(4,58),(96,70),(104,34),(20,80),(88,14),(56,86),(100,92)): l.box(x,y,13,6,'#5a5274'); l.box(x,y,13,1,'#675e82')
    l.ell(60,42,28,28,'#7b6f8d'); view(l,lambda x,y:(x-60)**2+(y-42)**2<=24.3**2,t,w,(36,18,85,67),sun=(70,31,6),clouds=((38,40,18),))
    l.box(59,18,2,48,'#7b6f8d'); l.box(36,41,48,2,'#7b6f8d'); l.box(0,0,W,7,'#7f4f3a'); l.box(0,6,W,1,'#5a3733'); l.box(0,0,W,1,'#a8704f')
    for x in (4,92): l.box(x,84,24,3,'#a8663f'); l.box(x,84,24,1,'#d9a070')
    for x,c,h in ((6,'#3f7f86','#8fd0cf'),(11,'#c8483f','#f09a72'),(16,'#e0ac45','#ffe08a')): l.put(book(c,h),x,72)
    l.put(potion(),94,71); l.put(potion('#4fae7e','#c0f5cf'),104,71); l.box(18,7,1,20,'#3a324c'); l.put(lantern(),14,26); lite(l,18,33,20,18,'#ffc65c',.12)
    l.box(0,138,W,22,'#6f4a42'); l.box(0,138,W,1,'#8d6052'); l.box(0,149,W,1,'#5f3e3a')
    o=S(104,44); o.box(1,1,102,6,'#c98a52'); o.box(1,1,102,2,'#f0bf85'); o.box(1,7,102,4,'#945a38')
    for x in (8,86): o.box(x,11,10,32,'#a8663f'); o.box(x,11,3,32,'#c98a52')
    o.box(18,28,68,4,'#7f4c33'); l.shade(12,151,98,4); l.put(o.edge(),8,110)
    lite(l,60,98,34,28,'#6cc4ff',.14,3,0,111); lite(l,60,113,34,4,'#9fe0ff',.2); l.shade(28,154,18,2); l.put(ore('#e9b04a'),29,143); l.put(ore('#6cc4ff'),70,144)
    for x,y in ((52,80),(66,74),(74,84)): sparkle(l,x,y,'#ffffff','#bfeaff')
    return l,[(60,111),(28,111),(92,111)],['水晶','卷轴','工具箱']
def sparkle(l,x,y,a,b):
    for p,q in ((1,0),(-1,0),(0,1),(0,-1)): l.dot(x+p,y+q,b)
    l.dot(x,y,a)
def _computer(t,w,q=False):
    l=L(seed=7); l.box(0,0,W,H,'#453a5f'); l.box(0,104,W,14,'#3b3153'); l.box(64,12,46,42,'#d9b892'); view(l,RECT,t,w,(67,15,107,51),sun=(96,24,5),clouds=((69,30,20),))
    l.box(86,15,2,36,'#d9b892'); l.box(67,33,40,1,'#d9b892'); l.box(62,53,50,3,'#b98d69'); l.box(62,53,50,1,'#ecd0a8')
    l.box(8,40,42,3,'#a8663f'); l.box(8,40,42,1,'#d9a070')
    for x,c,h in ((11,'#c8483f','#f09a72'),(16,'#3f7f86','#8fd0cf'),(21,'#e0ac45','#ffe08a')): l.put(book(c,h),x,28)
    l.put(plant(),28,13); l.box(0,118,W,42,'#8a5748'); l.box(0,118,W,2,'#c98a62'); l.box(0,146,W,1,'#774a40')
    lite(l,56,88,52,40,'#63d6b0',.09,3,0,118)
    o=S(68,58); o.box(1,1,66,46,'#e6d8bd'); o.box(1,1,66,2,'#fff4dd'); o.box(63,3,4,44,'#c9b397'); o.box(1,45,66,2,'#b39c83'); o.box(6,6,55,34,'#3a3340'); o.box(8,8,51,30,'#15403a'); o.box(8,8,51,1,'#1c5249')
    for i,(a,ws) in enumerate(() if q else ((0,(7,4,11)),(4,(6,12)),(4,(9,3,7)),(8,(4,9)),(4,(7,6)),(0,(3,)))):
        x=12+a
        for j,n in enumerate(ws): o.box(x,11+i*4,n,2,('#8ef0c0','#ffd27a','#f59a8a')[(i+j)%3]); x+=n+3
    o.box(12 if q else 17,31,3,4,'#eafff2'); o.box(50,42,4,2,'#6fe0a8'); o.box(57,42,3,2,'#e07a5f'); o.box(18,47,32,4,'#b39c83'); o.box(12,51,44,6,'#d4c3a6'); l.put(o.edge(),22,64)
    lite(l,56,126,44,10,'#7fe8c8',.1,2,120)
    k=S(64,15); k.box(1,1,62,13,'#e6d8bd'); k.box(1,12,62,2,'#a89078')
    for y in (3,6,9):
        for x in range(3,60,5): k.box(x,y,4,2,'#fff6e4' if (x*y)%11 else '#f0a08a')
    l.put(k.edge(),20,130); return l,[(104,136),(9,136)],['热饮']
def _mine(t,w,q=False):
    l=L(seed=21); l.box(0,0,W,H,'#3b3350');
    for x,y,rx,ry,c in ((14,40,30,50,'#443b5c'),(108,92,26,46,'#443b5c'),(30,104,34,22,'#352d48')): l.ell(x,y,rx,ry,c)
    l.ell(70,50,31,33,'#2c2540'); view(l,lambda x,y:((x-72)/26)**2+((y-50)/28)**2<=1,t,w,(44,22,99,79),sun=(84,38,7),clouds=((48,44,22),))
    l.box(0,122,W,38,'#57495f'); hill(l,123,1,9,0,'#57495f'); hill(l,142,2,20,1,'#4c3f55')
    for x in (26,100): l.box(x,16,7,108,'#8f5838'); l.box(x,16,2,108,'#b87a4a'); l.box(x+6,16,1,108,'#6b3f33')
    l.box(20,12,94,8,'#a8663f'); l.box(20,12,94,2,'#d9a070'); l.box(20,19,94,1,'#6b3f33')
    for y,a in ((128,0),(138,-4),(149,-9)): l.box(40+a,y,42-2*a,3,'#7f4f3a')
    for s in (0,1): l.line(46-s,122,32-s,159,'#a7adbf'); l.line(76+s,122,90+s,159,'#a7adbf')
    for x,y,c in ((2,92,'green'),(100,98,'pink'),(4,18,'amber')): l.put(crystal(c),x,y)
    lite(l,12,104,22,20,'#5fe0a0',.13); lite(l,110,110,20,20,'#ff8fc0',.13)
    o=S(50,32); o.box(3,4,44,18,'#6d7289'); o.box(3,4,44,2,'#a7adbf'); o.box(1,2,48,3,'#8f95aa'); o.box(3,20,44,3,'#555a70'); [o.box(x,6,2,15,'#555a70') for x in (14,34)]; [(o.ell(x,26,4.5,4.5,'#3a3348'),o.ell(x,26,1.6,1.6,'#a7adbf')) for x in (13,37)]
    l.put(crystal('blue'),42,92); l.put(crystal('blue'),60,93); l.put(o.edge(),36,110); lite(l,61,104,34,20,'#6cc4ff',.13,2,0,112); l.box(33,20,1,10,'#2b2033'); l.put(lantern(),29,29); lite(l,33,36,18,16,'#ffc65c',.13)
    return l,[(18,148),(102,148)],['提灯','矿石']
def _observatory(t,w,q=False):
    l=L(seed=23); sky(l,t,w,126,(26,30,9),((66,44,40),(2,66,32)),quiet=q); g=land(w,(112,9,18,1,'#7f93a8'),(120,7,13,3,'#6f9a86'),(136,7,30,5.2,'#82ac66'),(152,4,24,0,'#6f995a'))
    o=S(52,54); o.box(6,24,40,29,'#e9dfcf'); o.box(6,24,6,29,'#fbf3e4'); o.box(40,24,6,29,'#cbbfb2'); o.box(4,21,44,4,'#b9a998'); o.box(4,21,44,1,'#e6d8c6')
    for y in range(20):
        k=int(math.sqrt(max(0,1-((20-y)/20)**2))*20); o.box(26-k,1+y,2*k,1,'#6f86ad'); o.box(26-k,1+y,max(1,int(k*.5)),1,'#8fa6cb')
    o.box(25,2,7,19,'#2b3358'); o.line(28,16,38,2,'#d8dcea'); o.line(29,16,39,2,'#aeb5cb'); o.line(27,16,37,2,'#f2f4fb'); o.box(21,38,10,15,'#7f4c33'); o.box(22,39,8,14,'#a8663f'); o.box(28,46,1,2,'#ffe08a'); [o.box(x,32,6,7,'#7f4c33') for x in (11,35)]; [o.box(x+1,33,4,5,'#ffd77a' if dark(t) else '#a9d9ea') for x in (11,35)]
    g.shade(56,128,50,3); g.put(o.edge(),54,76)
    for i in range(30): y=130+i; g.box(79-i*.9-4-i*.18,y,8+i*.36,1,'#d8c19a' if w!='雪' else '#f4f7fa')
    hour(g,t,w); l.put(g,0,0)
    if dark(t): lite(l,68,112,8,8,'#ffd77a',.3); lite(l,92,112,8,8,'#ffd77a',.3)
    fall(l,w); return l,[(24,148),(102,150)],['提灯']
# ---------- 场景：生活 ----------
def _window(t,w,q=False):
    l=L(seed=9); l.box(0,0,W,H,'#453d5c' if dark(t) or w=='雨' else '#6b5f7a'); l.box(0,0,W,6,'#3a3350'); view(l,RECT,t,w,(14,12,106,100),land=False,sun=(84,32,9),clouds=((18,40,34),(64,28,34)))
    b=L(); q=('#9fb3c9','#8297b3') if w=='雪' else ('#7f9ab0','#627f9b')
    for i,(x,bw,h) in enumerate(((14,15,26),(36,13,20),(60,18,30),(88,18,24),(24,15,38),(47,16,26),(76,15,42))): b.box(x,100-h,bw,h,q[i>3])
    hour(b,t,w); l.put(b,0,0)
    if dark(t) or w=='雨':
        for x,y in ((27,68),(33,68),(27,76),(50,80),(58,80),(79,64),(85,64),(85,72),(93,84),(18,84)): l.box(x,y,3,3,'#f4cd8c')
    fall(l,w,14,12,106,100,1.5)
    for r in ((12,9,96,4),(58,9,4,92),(14,50,92,3)): l.box(*r,'#8a5f4c')
    l.box(12,9,96,1,'#b98662'); l.box(8,98,104,6,'#a8745a'); l.box(8,98,104,1,'#cf9a74'); l.box(58,13,1,85,'#b98662'); l.box(14,50,92,1,'#b98662')
    for x0,f in ((2,1),(98,0)):
        for i in range(20): l.box(x0+i,7,1,92+(2 if 4<i<16 else 0),'#c9736a' if i%7 not in(0,6) else '#aa5860')
        l.box(x0+(3 if f else 10),7,3,92,'#db8a7c'); l.box(x0,74,20,3,'#e8bd78')
    l.box(0,5,W,3,'#d9a45f'); l.box(0,5,W,1,'#f0c888'); l.box(0,122,W,38,'#9a6549'); l.box(0,122,W,2,'#d39a6a'); l.box(0,140,W,1,'#8a583f'); l.box(0,154,W,1,'#8a583f')
    if dark(t) or w=='雨': lite(l,90,118,40,40,'#ffcf7d',.15,2,60,122); lite(l,86,130,44,12,'#ffcf7d',.17,2,124)
    l.box(84,121,18,3,'#34424e'); l.box(92,92,2,30,'#4a5d69'); l.line(92,92,84,83,'#4a5d69'); l.line(93,92,85,83,'#4a5d69')
    for i in range(10): l.box(81-i*.75,79+i,9+i*1.5,1,'#e07a5f'); l.box(81-i*.75,79+i,3,1,'#f5a588')
    l.box(73,89,24,2,'#fff0b8'); l.box(34,138,44,18,'#f7ead0'); l.box(55,138,2,18,'#dcc09a'); l.box(34,155,44,2,'#c99c78')
    for y,a,c in ((142,15,12),(146,12,15),(150,14,8)): l.box(38,y,a,1,'#b59a90'); l.box(60,y,c,1,'#b59a90')
    l.line(86,153,97,141,'#e0b45c'); l.line(87,153,98,141,'#b98a3f'); return l,[(28,128),(62,130),(104,138)],['书','热饮']
def _train(t,w,q=False):
    l=L(seed=3); sky(l,t,w,104,(80,22,0 if t=='傍晚' else 12),((4,38,44),(66,22,46),(40,62,30)),quiet=q)
    if t=='傍晚' and WET[w]==0:
        l.ell(80,82,15,15,'#fff3c8')
        if not q: cloud(l,40,62,30,'#ffd9b0','#f5b795')
    g=L(); hill(g,95,5,15,0,'#a4bccf' if w!='雪' else '#d3dfea',104,2,6); hill(g,99,4,11,2,'#86a6ad' if w!='雪' else '#bfd0df',104); hour(g,t,w); l.put(g,0,0)
    sea={'傍晚':('#d99aa0','#a87fa8','#7a71a8','#55649c','#43538c'),'深夜':('#44548c','#36457a','#2b3968','#223058','#1b274b'),'清晨':('#f0cdc4','#c9bfd4','#a3b4d4','#84a3cb','#6f92bf'),'白天':('#b6e0e4','#8fcbdc','#6cb3d2','#549cc4','#478bb5')}[t]
    if WET[w]: sea=['#%02x%02x%02x'%mix(hx(c),hx(SKY[t,WET[w]][1]),.55) for c in sea]
    bands(l,sea,104,160)
    if WET[w]==0:
        for y,k in ((106,22),(109,17),(127,15),(131,18),(136,11),(141,14),(147,8),(153,10)): l.box(80-k//2+(y%3)-1,y,k,1,'#ffe9b8' if t!='白天' else '#e6f7f4')
    hi='#%02x%02x%02x'%mix(hx(sea[3]),(255,255,255),.3)
    for x,y,k in ((6,130,16),(30,138,12),(98,133,18),(12,149,20),(52,151,13),(100,146,14),(38,126,10)): l.box(x,y,k,1,hi)
    for x in range(8,W,26): l.box(x,122,4,16,'#4f4468'); l.box(x,122,1,16,'#75638f'); l.box(x-1,138,6,1,hi)
    l.box(0,118,W,4,'#5b4d73'); l.box(0,118,W,1,'#927ba0'); lit=t!='白天' or WET[w]; c=L()
    for x0 in (-22,45):
        c.box(x0,97,65,20,'#f6ecd6'); c.box(x0+1,95,63,2,'#cdbda4' if w!='雪' else '#ffffff'); c.box(x0,97,65,1,'#fffaf0'); c.box(x0,108,65,5,'#438f8a'); c.box(x0,113,65,3,'#d3c3a6'); c.box(x0,116,65,2,'#40384f')
    c.box(43,98,2,18,'#5b4d73'); c.box(107,99,1,16,'#cdbda4')
    if t=='深夜': wash(c,'#17204f',.25)
    l.put(c,0,0)
    for x0 in (-22,45):
        for x in range(x0+4,x0+58,11): l.box(x,100,8,6,'#ffd98a' if lit else '#9fd0dd'); l.box(x,100,8,1,'#fff2c8' if lit else '#dff3f4')
        if lit: [l.box(x+4,125,5,1,'#e9b98a') for x in range(x0,x0+56,11)]
    l.box(73,102,4,4,'#6a4a5c'); l.box(72,104,6,2,'#6a4a5c'); l.box(85,103,3,3,'#6a4a5c'); l.box(106,110,3,2,'#fff8d0')
    if lit: lite(l,112,111,12,5,'#fff0b0',.2)
    if WET[w]==0 and t!='深夜' and not q:
        for x,y in ((18,70),(27,66),(33,73)): l.art(x,y,['k...k','.k.k.','..k..'],{'k':'#6b5288'})
    fall(l,w); return l,[],[]
def _cottage(t,w,q=False):
    l=L(seed=8); sky(l,t,w,98,(20,24,8),((6,30,40),(74,42,34)),quiet=q); g=land(w,(86,7,20,1,'#a9bccb'),(92,6,16,3,'#8fb09a'),(100,4,30,0,'#8fb96a'),(128,5,26,2,'#7dac5c'),(150,3,20,1,'#6b9850'))
    bare=('#b9c6dc','#dfe8f0','#f3f7fa','#ffffff') if w=='雪' else None
    g.put(tree(56,38,bare or ('#2f6b4a','#468f52','#78bd5c','#b4e07a'),4),-10,48); g.put(tree(46,30,bare or (('#b8608a','#dd8aae','#f3b3ca','#fbd6e0') if w=='花瓣' else ('#3a7550','#559c5a','#86c468','#bfe487')),5),91,58); g.shade(28,107,66,3)
    lit=dark(t) or w!='晴' and w!='花瓣'; g.put(house(lit=lit,roof=('#b9c6dc','#dfe8f0','#ffffff') if w=='雪' else ('#a8433f','#d2654f','#f09a72')),28,48)
    for i in range(51): y=109+i; c=59+round(7*math.sin(i/11)); k=6+i*.22; g.box(c-k,y,2*k,1,'#e5c79b' if w!='雪' else '#f1f5f9')
    for y,x,k in ((114,57,6),(121,60,7),(129,62,8),(138,58,9),(148,51,10)): g.box(x,y,k,2,'#f5dfb8' if w!='雪' else '#d3deea')
    for x0,x1 in ((0,40),(80,120)):
        for x in range(x0,x1,10): g.box(x+3,119,3,12,'#c9935f'); g.box(x+3,119,1,12,'#efc58e')
        g.box(x0,122,x1-x0,2,'#b87a4a'); g.box(x0,127,x1-x0,2,'#b87a4a')
    if w!='雪':
        for x,y,c,h in ((5,135,'#e0567a','#ffb3c6'),(14,139,'#f0c45c','#fff3b0'),(31,140,'#8c6fd0','#cdbcf5'),(86,136,'#ffffff','#e6ecff'),(104,135,'#ffffff','#e6ecff'),(111,141,'#f0c45c','#fff3b0')): g.put(flower(c,h),x,y)
    hour(g,t,w); l.put(g,0,0)
    for x,y,r in () if q else ((76,44,2),(78,39,2.6),(81,33,3.2),(86,27,3.6)): l.ell(x,y,r,r*.85,'#f0e3e0' if t!='深夜' else '#6c78a8')
    if lit:
        for x,y,a,b in ((45,91,9,9),(75,91,9,9),(59,70,6,6)): lite(l,x,y,a,b,'#ffd77a',.3)
        lite(l,60,113,15,6,'#ffe08a',.18)
    fall(l,w); return l,[(97,152),(22,154)],[]
def _cafe(t,w,q=False):
    l=L(seed=31); sky(l,t,w,70,(98,20,8),((4,20,34),(50,34,30)),quiet=q); lit=t!='白天' or WET[w]; g=L()
    g.box(0,46,18,86,'#8f9fb8'); g.box(104,38,16,94,'#a795a8'); [g.box(x,y,4,5,'#6d7b98') for x in (4,11) for y in (54,68,82,96)]; [g.box(110,y,4,5,'#85748a') for y in (48,62,76,90)]
    g.box(14,42,92,90,'#ead9bd'); g.box(14,42,92,3,'#fbf0da'); g.box(10,38,100,5,'#8a5a4b' if w!='雪' else '#ffffff'); g.box(10,42,100,1,'#6b4038'); g.box(102,45,4,87,'#d3bf9f')
    for x in () if q else (24,52,80): g.box(x,50,14,16,'#8a5a4b'); g.box(x+1,51,12,14,'#a9d9ea' if not lit else '#ffd77a'); g.box(x+6,51,2,14,'#8a5a4b'); g.box(x-1,65,16,2,'#b98a6c')
    g.box(0,130,W,30,'#b9aab0' if w!='雪' else '#e9eff5'); g.box(0,130,W,2,'#d6c9cb'); [g.box(x,y,14,1,'#a5959d') for x,y in ((6,138),(40,142),(84,138),(20,150),(64,153),(98,148))] if w!='雪' else None
    g.box(18,82,54,42,'#7a4a3f'); g.box(76,82,26,48,'#7a4a3f'); g.box(18,124,54,6,'#b98a6c')
    hour(g,t,w); l.put(g,0,0)
    a,b,c=('#ffd98f','#f4b566','#a8663f') if lit else ('#d8ecec','#b5d4d6','#7f9a9c')
    if q: l.box(18,49,84,18,'#6b4038'); l.box(19,50,82,16,'#8a5a4b'); l.box(19,50,82,1,'#b9806a')
    l.box(21,85,48,36,a); l.box(21,108,48,13,b); l.box(44,85,2,36,'#7a4a3f'); l.box(79,85,20,42,'#a8663f'); l.box(82,88,14,22,a); l.box(94,112,2,4,'#ffe08a')
    for x in (30,57): l.box(x,85,1,6,c); l.box(x-3,91,7,3,'#e07a5f'); l.box(x-2,94,5,1,'#fff6d0')
    for x in (25,50): l.box(x,112,14,2,c); l.box(x+6,114,2,7,c); l.box(x+3,108,4,4,'#fff6ea')
    for i in range(18):
        q,s=('#4f8f7a','#3c7463') if i%2==0 else ('#fff3dd','#dcc7a6'); x=14+i*5
        if x<102: n=min(5,104-x); l.box(x,72,n,11,q); l.box(x,80,n,2,s); l.box(x+1,83,max(1,n-2),2,q)
    l.box(13,70,92,3,'#3c7463' if w!='雪' else '#ffffff'); o=S(22,22); o.ell(10.5,10.5,9,9,'#fff3dd'); o.box(6,8,7,6,'#8a5040'); o.box(13,9,2,1,'#8a5040'); o.box(14,10,1,2,'#8a5040'); o.box(13,12,2,1,'#8a5040'); o.box(7,5,1,2,'#c9a58d'); o.box(10,5,1,2,'#c9a58d'); l.put(o.edge('#6b4038'),50,46) if 0 else None
    if lit: lite(l,46,104,40,26,'#ffcf7d',.13,2); lite(l,50,140,48,9,'#ffcf7d',.18)
    p=plant(); l.shade(0,133,20,2); l.put(p,-3,107)
    l.shade(34,156,44,3); o=S(46,24); o.box(1,1,44,4,'#fff3dd'); o.box(1,4,44,2,'#cdb798'); o.box(21,6,4,13,'#6d7289'); o.box(13,19,20,3,'#6d7289'); l.put(o.edge(),33,134)
    fall(l,w); return l,[(46,135),(67,135),(104,152)],['热饮','蛋糕']
# ---------- 场景：趣闻 ----------
def _tavern(t,w,q=False):
    l=L(seed=11); l.box(0,0,W,H,'#7d4d3d')
    for y in range(0,118,18): l.box(0,y,W,1,'#93604a'); l.box(0,y+17,W,1,'#653c34')
    for x,y in ((30,0),(84,18),(14,36),(40,90),(76,72)): l.box(x,y,1,17,'#653c34')
    l.box(0,0,W,6,'#5a3733'); l.box(0,118,W,42,'#5c3c40'); l.box(0,118,W,3,'#8a5a4b'); l.box(0,121,W,1,'#452c33'); [l.box(0,y,W,1,'#4d3238') for y in (136,150)]
    l.box(90,16,26,34,'#a8663f'); l.box(90,16,26,1,'#d9a070'); view(l,RECT,t,w,(93,19,113,47),sun=(107,26,4),clouds=((94,34,12),)); l.box(102,19,2,28,'#a8663f'); l.box(93,32,20,2,'#a8663f'); l.box(88,49,30,3,'#c98a52')
    b=S(72,66); b.box(1,1,70,64,'#8f5838'); b.box(1,1,70,2,'#d9a070'); b.box(1,1,2,64,'#b87a4a'); b.box(5,5,62,56,'#cfa06a'); b.box(5,5,62,2,'#a8774a'); l.shade(14,84,70,3); l.put(b.edge(),12,18)
    m=S(42,32); m.box(1,2,40,28,'#f2dfb4'); m.box(1,2,40,1,'#fff6dd'); m.box(1,29,40,1,'#cdb07c'); m.ell(13,14,8,6,'#a5c48f'); m.ell(28,20,7,5,'#a5c48f'); m.ell(30,9,4,3,'#a5c48f')
    for x,y in ((9,22),(12,19),(15,17),(19,17),(22,18),(25,17)): m.box(x,y,2,1,'#8a5040')
    m.line(27,18,31,22,'#d2503f'); m.line(31,18,27,22,'#d2503f'); m.line(28,18,32,22,'#d2503f'); m.edge('#6b4038'); m.box(20,1,3,2,'#d2503f'); l.put(m,18,24)
    l.put(noticepaper(13,18,'#f5e6c4','#4f7fae',3,3),63,25); l.put(noticepaper(20,18,'#dfe6e0','#e0ac45',9,5),22,59); l.put(noticepaper(18,16,'#f6d3c4','#d2503f',9,6),50,60)
    for x,y,k in ((26,66,12),(26,70,9),(54,67,10),(54,71,7)): l.box(x,y,k,1,'#a8805a')
    l.box(92,74,28,3,'#a8663f'); l.box(92,74,28,1,'#d9a070'); l.put(mug(),94,61); l.put(potion('#f0a03f','#fff3b0'),108,60)
    l.shade(4,148,34,3); l.put(barrel(),8,128); l.shade(82,150,34,3)
    o=S(46,34); o.box(1,1,44,5,'#c98a52'); o.box(1,1,44,1,'#f2c184'); o.box(1,6,44,3,'#945a38'); [o.box(x,9,5,24,'#945a38') for x in (5,36)]; o.box(10,22,26,2,'#7f4c33'); l.put(o.edge(),66,116)
    lite(l,88,104,42,36,'#ffb95e',.13,3); l.put(mug(),72,104); return l,[(102,117),(18,130),(50,152)],['提灯','猫','果箱']
def _merchant(t,w,q=False):
    l=L(seed=14); sky(l,t,w,104,(84,26,12),((54,40,40),(2,54,34)),quiet=q); g=land(w,(92,8,14,1,'#8fb2b8')); pc=('#8fa6bd','#dfe8f0','#ffffff') if w=='雪' else ('#1f5a4c','#35806a','#6bb08a')
    for x,y,h in ((-6,54,62),(14,66,50),(98,50,66),(84,66,50)): g.put(pine(h,26,pc),x,y)
    g2=land(w,(116,2,18,0,'#79ad76'),(134,3,24,2,'#6a9c66')); g.put(g2,0,0); g.ell(60,142,44,11,'#b8a48f' if w!='雪' else '#dbe4ee'); g.ell(60,140,38,7,'#cbb9a2' if w!='雪' else '#eef3f8'); hour(g,t,w); l.put(g,0,0); c=S(64,64)
    for x in (5,56): c.box(x,12,3,40,'#7f4c33'); c.box(x,12,1,40,'#b87a4a')
    c.box(8,18,48,24,'#332642')
    for i in range(10): q,s=('#6a4fa8','#503a88') if i%2==0 else ('#e6b450','#b8862f'); x=2+i*6; c.box(x,4,6,13,q); c.box(x,14,6,2,s); c.box(x+1,17,4,2,q)
    c.box(1,2,62,3,'#3b2b60' if w!='雪' else '#f3f7fa'); c.box(1,2,62,1,'#9a82d6' if w!='雪' else '#ffffff'); l.put(c.edge('#1a1430'),28,70)
    if dark(t) or WET[w]: lite(l,60,106,40,26,'#ffc65c',.11,3)
    l.put(merchant(),43,76); f=S(68,26); f.box(1,1,66,5,'#b87a4a'); f.box(1,1,66,2,'#f2c184'); f.box(3,6,62,19,'#8c3f5f'); f.box(3,6,62,2,'#6b2d4c'); [f.box(x,8,1,17,'#743352') for x in range(13,60,12)]; f.box(3,22,62,2,'#e0ac45'); f.ell(34,14,5,5,'#e0ac45'); f.ell(36,13,4,4,'#8c3f5f'); l.put(f.edge('#1a1430'),26,113)
    for x in (28,84): l.box(x+4,86,1,4,'#1a1430'); l.put(lantern(),x,89)
    if dark(t): lite(l,60,145,36,8,'#ffc65c',.12)
    if t=='深夜' and w=='晴': [sparkle(l,x,y,'#f2ffc0','#9fc08a') for x,y in ((12,104),(108,106),(96,152),(24,154))]
    fall(l,w); return l,[(37,115),(82,115),(18,148),(106,148)],['药水','水晶','宝箱','木桶']
def _island(t,w,q=False):
    l=L(seed=41); sky(l,t,w,92,(28,26,9),((60,30,44),(4,52,30)),quiet=q); sea={'傍晚':('#e3a09b','#9a7bab','#5f669f'),'深夜':('#3d4d86','#2c3b6c','#212d57'),'清晨':('#e6cdd0','#a3bbd6','#7ca3c9'),'白天':('#a6dfe0','#6fc2d3','#4ea5c6')}[t]
    if WET[w]: sea=['#%02x%02x%02x'%mix(hx(c),hx(SKY[t,WET[w]][1]),.5) for c in sea]
    bands(l,sea,92,160); g=L(); hi='#%02x%02x%02x'%mix(hx(sea[1]),(255,255,255),.35)
    for x,y,k in ((6,98,16),(40,103,10),(94,99,18),(4,118,10),(104,121,14)): l.box(x,y,k,1,hi)
    o=S(30,28); o.box(5,20,20,5,'#8a5a42'); o.box(3,19,24,2,'#b87a4a'); o.box(15,3,1,17,'#6b3f33'); [o.box(16,4+i,1+i*.7,1,'#fff6e6') for i in range(13)]; [o.box(14-i*.5,7+i,.9+i*.5,1,'#ffe0cf') for i in range(10)]; o.box(13,1,3,2,'#d2503f'); g.put(o.edge(),8,69)
    sand=('#f0d9a8','#fbeac4','#dcbf8a') if w!='雪' else ('#e4ecf3','#ffffff','#c6d4e4'); g.ell(66,146,58,30,'#%02x%02x%02x'%mix(hx(sea[0]),(255,255,255),.45)); g.ell(66,148,54,29,sand[0]); g.ell(58,142,38,18,sand[1]); hill(g,162,3,20,1,sand[2])
    for i in range(52): x=88+12*math.sin(i/34); g.box(x-i*0.02,126-i,5 if i<30 else 4,1,'#a87048' if i%7 else '#7f4f38'); g.box(x,126-i,1,1,'#cf9a6c')
    for a,n,d in ((-1,24,.5),(1,22,.5),(-1,18,-.25),(1,16,-.35),(-1,14,1.3),(1,12,1.4)):
        for i in range(n): y=76+int(d*i*.5+(i*i)*.026); x=101+a*i; g.box(x,y,1,max(1,5-abs(i-n*.4)*.3),'#3f8a5a' if w!='雪' else '#dfe8f0'); g.dot(x,y,'#7cc274' if w!='雪' else '#ffffff')
    [g.ell(x,y,2.2,2.2,'#8a5a42') for x,y in ((99,80),(104,81))]
    for s in (0,1,2): g.line(36+s,140,46+s,148,'#c8483f'); g.line(46+s,140,36+s,148,'#c8483f')
    for x,y in ((56,146),(63,149),(70,148)): g.box(x,y,3,1,'#b98a5c')
    hour(g,t,w); l.put(g,0,0); fall(l,w); return l,[(66,136),(20,144),(102,146)],['宝箱']
def _camp(t,w,q=False):
    l=L(seed=12); sky(l,t,w,100,(92,24,10),((6,34,38),(58,48,34)),quiet=q); g=land(w,(74,14,17,.6,'#8ba3bd'),(92,6,11,2,'#6f93a0'),(104,2,20,0,'#78a968'),(134,3,26,1,'#699a5b')); pc=('#8fa6bd','#dfe8f0','#ffffff') if w=='雪' else ('#1f5a4c','#35806a','#6bb08a')
    for x,y,h in ((-8,50,60),(10,66,44),(100,46,66),(86,64,48)): g.put(pine(h,26,pc),x,y)
    o=S(60,42)
    for i in range(38): o.box(30-i*.72,2+i,i*1.44,1,'#e9a05a'); o.box(30,2+i,i*.72,1,'#c9744a'); o.box(30-i*.72,2+i,2,1,'#ffd08a')
    for i in range(28): o.box(24-i*.32,12+i,i*.62,1,'#6b3f38'); o.box(24-i*.32+i*.45,12+i,i*.3,1,'#ffe0a0' if dark(t) else '#8a5a4b')
    g.shade(12,126,58,3); g.put(o.edge(),10,86); hour(g,t,w); l.put(g,0,0)
    if dark(t): lite(l,36,116,20,16,'#ffc65c',.16)
    lite(l,84,134,34,22,'#ff9a4d',.15,3); l.shade(70,146,28,3); o=S(30,30); o.box(3,23,24,4,'#7a4a3a'); o.box(3,23,2,4,'#d9a070'); o.box(25,23,2,4,'#d9a070'); o.box(7,20,16,3,'#945a38'); l.put(o.edge(),69,119)
    for wd,ht,c in ((13,19,'#f2683c'),(8,13,'#ffb347'),(4,7,'#fff0a8')):
        for i in range(ht): k=wd/2*min(1,(i+1)/ht*1.5)*(1+.15*math.sin(i*1.9)); l.box(84-k,140-ht+i,2*k+1,1,c)
    [l.dot(x,y,'#ffb347') for x,y in ((80,114),(88,108),(83,102))]; fall(l,w); return l,[(106,148),(50,152),(18,150)],['热饮']
SCENES={'冒险者工坊':(_workshop,'深夜'),'老电脑桌':(_computer,'深夜'),'水晶矿洞':(_mine,'白天'),'山顶天文台':(_observatory,'深夜'),
 '窗边书桌':(_window,'深夜'),'海边列车':(_train,'傍晚'),'乡间小屋':(_cottage,'傍晚'),'街角咖啡店':(_cafe,'清晨'),
 '酒馆公告板':(_tavern,'深夜'),'神秘商人':(_merchant,'深夜'),'藏宝海岛':(_island,'白天'),'营火夜话':(_camp,'深夜')}
# 字写在画里的哪儿：(中心x, 中心y, 最宽, 最多几行, 固定字色)。字色留空就看底色深浅自己定。没列的场景写不下字
PLACE={'老电脑桌':(55,83,50,2,'#8ef0c0'),'山顶天文台':(64,52,108,2,''),'海边列车':(60,36,108,2,''),'乡间小屋':(56,24,100,1,''),'街角咖啡店':(60,58,80,1,'#fff6dd'),
 '神秘商人':(50,50,92,2,''),'藏宝海岛':(64,52,100,2,''),'营火夜话':(52,44,96,2,'')}
FONT=Path(__file__).with_name('fusion-pixel-sc.ttf')
def write(l,text,place):
    """一句短话，像素字，直接落在画里。短就写大字，长就分两行，再长就收住。"""
    cx,cy,mw,rows,c=place; probe=ImageDraw.Draw(Image.new('1',(4,4)))
    def split(size):
        f=ImageFont.truetype(str(FONT),size); out=['']
        for ch in text:
            if out[-1] and probe.textlength(out[-1]+ch,font=f)>mw: out.append('')
            out[-1]=(out[-1]+ch).lstrip()
        return f,[q for q in (text.split() if len(out)>1 and len(text.split())==rows else out) if q]
    f,lines=split(24)
    if len(lines)>1 or rows<2: f,lines=split(12)
    lines=lines[:rows]; step=f.size+3; y=int(cy-len(lines)*step/2); sh=''
    if not c:
        near=[l.p[x,cy][:3] for x in range(20,100,4)]; avg=tuple(sum(q[i] for q in near)//len(near) for i in range(3))
        if sum(avg)>500: c='#%02x%02x%02x'%mix(avg,hx('#26346a'),.78)
        else: c,sh='#fff6dd','#%02x%02x%02x'%mix(avg,(10,10,40),.6)
    for ln in lines:
        w=int(probe.textlength(ln,font=f)); m=Image.new('1',(w+2,f.size+6)); d=ImageDraw.Draw(m); d.fontmode='1'; d.text((0,0),ln,font=f,fill=1); q=m.load(); x=int(cx-w/2); k=f.size//12
        for dx,col in ((k,sh),(0,c)):
            for j in range(m.height if col else 0):
                for i in range(m.width):
                    if q[i,j]: l.dot(x+i+dx,y+j+dx,col)
        y+=step
INK16={'k':'#2b2033','w':'#fffaf0','g':'#9a9fb3','r':'#d2503f','o':'#f0a03f','y':'#ffe08a','n':'#5ca85a','t':'#4fae9e','b':'#4f8fd0','d':'#34487f','p':'#8c6fd0','m':'#f29ab5','s':'#f2c79f','u':'#8f5838','c':'#a5e4fb','l':'#b4e07a'}
def doodle(rows):
    """小机自己画的小东西：一行一排格子，一个字母一格颜色，点是空。自动描边。"""
    rows=rows[:40]; w=min(40,max(map(len,rows))); o=S(w+2,len(rows)+2); o.art(1,1,[r[:w] for r in rows],INK16); return o.edge()
INDOOR=('冒险者工坊','老电脑桌','窗边书桌','酒馆公告板')
TIMES=('清晨','白天','傍晚','深夜'); WEATHERS=('晴','雨','雪','花瓣'); TONES={'原色':None,'暖':('#ffb070',.1),'冷':('#5f8fd8',.12),'淡':('#fff0e6',.2)}
def draw(scene,time=None,weather='晴',tone='原色',props=None,words='',mine=None,at=(60,140),scale=10):
    """props=None 用场景自带的摆件；给空表就是不放。放得下几件看场景，多的不画。"""
    fn,t0=SCENES[scene]; words=words if scene in PLACE else ''; l,slots,own=fn(time or t0,weather,bool(words))
    for name,(x,y) in zip(own if props is None else props,slots): stand(l,PROPS[name](),x,y)
    if mine: stand(l,doodle(mine),*at)
    if words: write(l,words,PLACE[scene])
    if scene in INDOOR and not dark(time or t0): wash(l,'#ffe6c4',.1)      # 白天屋里亮一点
    if TONES[tone]: wash(l,*TONES[tone])
    im=l.im.convert('RGB').quantize(128,dither=Image.Dither.NONE).resize((W*scale,H*scale),Image.NEAREST); b=io.BytesIO(); im.save(b,'PNG',optimize=True); return b.getvalue()


HELP={'draw':'场景必填，别的随意，空格隔开，如：海边列车 傍晚 雨 猫',
 '场景':' '.join(SCENES),'时间':' '.join(TIMES),'天气':' '.join(WEATHERS),'色调':' '.join(TONES),
 '摆件':' '.join(PROPS)+'。不写就用场景自带的，写「空桌」就不放；海边列车没有地方放',
 'draw_text':'想写才写，一句短话，不用照抄标题。写得下字的场景：'+' '.join(PLACE)+'。约 8 个字一行，3 个字以内会写成大字',
 'draw_mine':'自己画的小东西，最大 40×40 格。一行一排，一个字母一格，点是空：k黑 w白 g灰 r红 o橙 y黄 n绿 t青 b蓝 d深蓝 p紫 m粉 s肤 u棕 c浅蓝 l嫩绿。描边会自动加',
 'draw_at':'小东西的脚踩在哪儿，写「横,竖」，画布 120×160，左上角是 0,0，如 104,154。不写放在下方中间'}
def _has(ch,f,none): return ch==' ' or bytes(f.getmask(ch))!=none
def read_request(draw,text='',mine='',at=''):
    """把小机写来的几样东西变成 draw() 的参数；看不懂就说明白哪里不对。"""
    out=read_words(draw); text=' '.join((text or '').split())[:24]
    if text:
        if out['scene'] not in PLACE: raise ValueError('「'+out['scene']+'」里没有写字的地方。写得下字的场景：'+'、'.join(PLACE)+'。')
        f=ImageFont.truetype(str(FONT),12); none=bytes(f.getmask('\uffff')); out['words']=''.join(ch for ch in text if _has(ch,f,none)).strip()
    rows=[r.rstrip() for r in (mine or '').replace('\r','').split('\n')][:40]
    while rows and not rows[0].strip('. '): rows.pop(0)
    while rows and not rows[-1].strip('. '): rows.pop()
    if rows:
        odd=sorted({ch for r in rows for ch in r if ch not in INK16 and ch not in '. '})
        if odd: raise ValueError('draw_mine 里没认出：'+' '.join(odd[:5])+'。'+HELP['draw_mine']+'。')
        out['mine']=rows
        if at:
            try: x,y=(int(v) for v in at.replace('，',',').split(','))
            except ValueError: raise ValueError('draw_at 写成「横,竖」，如 104,154。') from None
            out['at']=(max(0,min(W,x)),max(len(rows)+2,min(H-1,y)))
    return out
def read_words(text):
    """把「海边列车 傍晚 雨 猫」拆成画画的参数；拆不动就说明白有哪些词能用。"""
    got={'props':[]}; odd=[]
    for word in text.replace('，',' ').replace('、',' ').replace(',',' ').split():
        for key,pool in (('scene',SCENES),('time',TIMES),('weather',WEATHERS),('tone',TONES)):
            if word in pool and key not in got: got[key]=word; break
        else:
            if word in PROPS: got['props'].append(word)
            elif word=='空桌': got['empty']=True
            else: odd.append(word[:12])
    if odd or 'scene' not in got:
        lead='没认出：'+'、'.join(odd[:3])+'。' if odd else '还缺一个场景。'
        raise ValueError(lead+'场景：'+'、'.join(SCENES)+'。摆件：'+'、'.join(PROPS)+'。')
    if got.pop('empty',False): got['props']=[]
    elif not got['props']: got['props']=None
    return got
