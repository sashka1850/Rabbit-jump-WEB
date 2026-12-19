"""One sRGB colour atlas for the entire kit. Pixel coordinates start at top left."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

SIZE = 1024
PALETTE = {
    'lemon':'e5eb30','lime':'bbd112','blade':'99b408','green':'679010',
    'ivy':'45640d','soil':'60321e','seam':'452939','bark':'8c461f',
    'oak':'cd722e','maple':'efa84c','honey':'ffc24a','brass':'fb9419',
    'bronze':'b85b1b','lip':'ffdc73','gun':'403344','black':'251d2c',
    'steel':'776574','silver':'c0afbb','cream':'fff7e7','pink':'ffcabf',
    'amber':'ff9703','sun':'ffdb14','red':'f02909','redside':'bb1807',
    'ice':'54faff','blue':'067afa','deep':'1d4bb4','dirt':'553338',
    'sand':'ffb766','reed':'839908','rim':'653719','white':'fffdf4',
}
# Insets keep filters away from unrelated texels.
TILES = {'lawn':(8,8,496,496),'wood':(10,522,748,236)}
for i in range(4):
    TILES['rock'+str(i)]=(522+256*(i%2),10+256*(i//2),236,236)
    TILES['leaf'+str(i)]=(5+192*i,774,182,244)

def pixel(key):
    i=list(PALETTE).index(key)
    return ((784+32*(i%8))/SIZE,1-(544+64*(i//8))/SIZE)

def uv(key,u,v):
    x,y,w,h=TILES[key]
    return ((x+w*u)/SIZE,1-(y+h*v)/SIZE)

def build(filename):
    rng=np.random.default_rng(7461)
    def noise(h,w,scale):
        n=gaussian_filter(rng.normal(size=(h,w)),scale,mode='wrap')
        return n/n.std()
    def rgb(a):
        return Image.fromarray(np.uint8(np.clip(a,0,255)))
    result=Image.new('RGB',(SIZE,SIZE))
    y,x=np.mgrid[:512,:512]
    turf=noise(512,512,24)*8+noise(512,512,6)*6+noise(512,512,1)*8
    edge=np.clip(((abs(x-256)/244)**3+(abs(y-256)/244)**3-.57)*2.1,0,1)
    grass=rgb([172,189,12]+turf[:,:,None]*[1,.74,.34]+edge[:,:,None]*[28,9,3])
    draw=ImageDraw.Draw(grass,'RGBA')
    for _ in range(26500):
        a,b=rng.integers(0,512,2)
        dx,dy=rng.integers(-2,4),rng.integers(1,6)
        c=['#fffba866','#82950975','#fffe6690','#6177064a'][rng.integers(4)]
        draw.polygon([(a-1,b),(a+1,b+1),(a+dx,b-dy)],fill=c)
    result.paste(grass,(0,0))
    y,x=np.mgrid[:256,:256]
    for i,base in enumerate([(133,86,82),(149,99,86),(117,82,92),(166,111,85)]):
        n=noise(256,256,17)*8+noise(256,256,4)*5+noise(256,256,.9)*4+noise(256,256,.2)*5
        rock=rgb(base+n[:,:,None]*[1,.92,.89])
        draw=ImageDraw.Draw(rock,'RGBA')
        for _ in range(540):
            a,b=rng.integers(0,256,2)
            r=1+rng.exponential(1.7)
            color=['#fdd7a62e','#3d293d30','#fcb36e44'][rng.integers(3)]
            draw.polygon([(a-r,b),(a,b-r*.76),(a+r*1.5,b-r*.4),(a+r,b+r*.45),(a-r*.2,b+r*.7)],fill=color)
        for _ in range(5):
            p=rng.uniform(0,256,2)
            direction=rng.normal(size=2)*9
            for j in range(5):
                q=p+direction+rng.normal(size=2)*4
                draw.line([tuple(p),tuple(q)],fill='#351e392d',width=1)
                draw.line([tuple(p+1),tuple(q+1)],fill='#ffb48543',width=1)
                p=q
        result.paste(rock,(512+i%2*256,i//2*256))
    y,x=np.mgrid[:256,:768]
    t=y+noise(256,768,(20,76))*6+noise(256,768,(7,35))*.94
    for a,b in [(135,65),(519,95),(265,167),(686,206)]:
        r=np.sqrt(((x-a)*.31)**2+(y-b)**2)
        t+=16*np.exp(-r**2/270)
    n=7*noise(256,768,(1,25))+14*np.sin(t*.37)+5*np.cos(t*2.35)+noise(256,768,0)*4
    n+=13*np.cos((y-53)*math.pi/128)
    wood=rgb([186,95,33]+n[:,:,None]*[1,.86,.54])
    draw=ImageDraw.Draw(wood,'RGBA')
    for a,b in [(135,65),(519,95),(265,167),(686,206)]:
        for i in [3,6,9]:
            draw.ellipse([a-3*i,b-i,a+3*i,b+i],outline='#6c311355',width=2)
    result.paste(wood,(0,512))
    y,x=np.mgrid[:256,:192]
    u,v=abs(x-96)/96,y/256
    for i,base in enumerate([(172,201,12),(142,181,9),(104,150,13),(200,213,11)]):
        wave=v*4.5+.68*u**1.4
        n=12*np.cos(wave*math.tau)+noise(256,192,.65)*3
        n+=23*np.exp(-((wave%1-.1)/.037)**2)
        n+=32*np.exp(-u**2/.0018)-20*u+20-63*v
        leaf=rgb(base+n[:,:,None]*[1,.81,.21])
        result.paste(leaf,(192*i,768))
    draw=ImageDraw.Draw(result)
    for i,value in enumerate(PALETTE.values()):
        a,b=768+32*(i%8),512+64*(i//8)
        draw.rectangle((a,b,a+31,b+63),fill='#'+value)
    result.save(Path(filename))
