"""Build the courier, travel gear, facial controls and animated props."""
from mesh import *

milk='fffbef'
white='ffffff'
fur='fff8f1'
throat='efe1e1'
rose='ff9891'
red='e91b37'
leather='8f4527'
espresso='472033'
ink='2b1422'
gold='ffb538'
brass='cc681a'
cyan='29bcdd'

def head_shape(v,c):
    x,y,z=v.T
    x*=1-.09*y+.048*np.exp(-((y+.32)/.28)**2)
    z+=.115*np.exp(-((y+.32)/.28)**2-(x/.58)**2)*np.maximum(0,z)**2
    tint=np.clip(.15-.16*y,0,1)[:,None]
    col=mix(c,'f2d8e6',tint)
    blush=np.exp(-((abs(x)-.64)/.16)**2-((y+.25)/.105)**2)*np.clip(z*2,0,1)
    col=mix(col,'ff7e83',blush[:,None]*.88)
    return v,col

def iris(v,c):
    t=(.5-.5*v[:,1])[:,None]**1.3
    return v,mix('4a1b29',c,t)

def ear_shape(v,c):
    x,y,z=v.T
    x*=1+.17*y
    z*=1+.13*y
    a=x*x+(y*.85)**2
    mask=np.clip((.46-a)*8,0,1)*np.clip(4*z,0,1)
    color=mix(c,mix('f27b83','ffbbb0',np.clip(.45+y*.6,0,1)[:,None]),mask[:,None])
    color*=1-.13*np.clip(-y[:,None]-.1,0,1)
    z-=.63*np.maximum(0,1-a/.58)*np.maximum(0,z)
    z+=-.9*y**2-.26*y
    return v,color

def tuft(j,p,h,r,c,angles):
    def shape(v,c):
        v[:,0]*=1-.73*v[:,1]
        v[:,2]*=1-.6*v[:,1]
        v[:,2]+=.7*v[:,1]**2
        return v,c
    j.ball(p,(r,h,r*.73),c,angles,form=shape,N=12)

def lens(v,c):
    y=v[:,1,None]
    return v,mix('35f3f6','073563',np.clip(.43+y*.69,0,1))

def make_head(chest):
    head=Joint('Head',chest,(0,.57,.10))
    head.ball((0,0,0),(.683,.605,.621),milk,N=64,M=42,form=head_shape)
    for s,k in [(-1,'L'),(1,'R')]:
        ear=Joint('Ear.'+k,head,(s*.266,.399,-.18),(-17,0,-18*s))
        ear.ball((0,.499,0),(.195,.596,.132),fur,N=40,M=34,form=ear_shape)
        # Cheek tufts sit behind the blush.
        for i in range(2):
            tuft(head,(s*(.582-i*.024),-.228-i*.074,-.07),.13-i*.012,.065,fur,(-55,0,s*(-113+i*9)))
        eye=Joint('Eye.'+k,head,(s*.308,.002,.541),(0,23*s,0))
        eye.ball((0,.011,0),(.159,.211,.075),ink,N=26,M=16)
        eye.ball((0,-.004,.012),(.15,.199,.078),white,N=26,M=16)
        iris_node=Joint('Look.'+k,eye,(-s*.017,0,.043))
        iris_node.ball((0,.002,0),(.119,.176,.066),'260f19',N=24,M=16)
        iris_node.ball((0,-.008,.014),(.107,.155,.063),'ffae35',form=iris,N=24,M=18)
        iris_node.ball((-.003,.016,.027),(.086,.126,.059),'200f21',N=22,M=16,shine=.115)
        iris_node.ball((-.041,.09,.078),(.037,.043,.017),white,N=12,M=8)
        iris_node.ball((.047,-.044,.084),(.015,.017,.007),white,N=10,M=6)
        lid=Joint('Lid.'+k,head,(s*.31,-.005,.569),(0,23*s,0),(.001,)*3)
        lid.line([(-.146,-.012,-.018),(0,.035,.01),(.146,-.012,-.018)],[.005,.023,.005],ink,14)
        brow=Joint('Brow.'+k,head,(s*.32,.249,.50),(-8,24*s,0))
        brow.line([(-s*.092,.001,0),(-s*.037,.035,.011),(s*.039,.035,.004),(s*.108,-.009,-.005)],[.012,.025,.021,.005],'582937',12)
        head.ball((s*.083,-.186,.622),(.132,.093,.076),milk,(0,s*13,0),N=18,M=12)
        for i in range(2):
            head.ball((s*(.135+.035*i),-.183-.024*i,.691-.015*i),(.008,.009,.006),'d59d8a',N=8,M=5)
        for i in range(2):
            head.line([(s*(.459+.025*i),-.193-.03*i,.448),(s*.612,-.18-.076*i,.418),
                       (s*(.786-.04*i),-.19-.114*i,.389)],[.005,.007,.001],'fff2ea',7,N=5)
    nose=Joint('Nose',head,(0,-.133,.704))
    def triangle(v,c):
        v[:,0]*=(1+.46*v[:,1])
        return v,c
    nose.ball((0,0,0),(.063,.044,.035),'e6666d',form=triangle)
    nose.ball((-.02,.017,.032),(.018,.007,.006),'ffceb8',N=10,M=6)
    mouth=Joint('Smile',head,(0,-.262,.622),(21,0,0))
    mouth.ball((0,0,0),(.117,.109,.04),'601628',form=triangle,N=20,M=14)
    mouth.ball((.002,-.059,.024),(.071,.034,.018),'ff6976',N=16,M=10)
    for s in (-1,1):
        mouth.ball((s*.022,.022,.038),(.021,.036,.011),white,power=.52,N=12,M=8)
    lips=Joint('Lips',head,(0,-.270,.658),(21,0,0))
    lips.line([(-.122,.016,-.016),(-.067,-.003,-.004),(0,.014,.006),
               (.067,-.003,-.004),(.122,.016,-.016)],[.004,.012,.009,.012,.004],'5c2730',17)
    frown=Joint('Frown',head,(0,-.292,.656),(22,0,0),(.001,)*3)
    frown.line([(-.103,-.041,-.015),(0,.004,.012),(.103,-.041,-.015)],[.006,.018,.006],'462235',15)
    for i in range(3):
        tuft(head,((i-1)*.067,.551,.022),.121+.025*(i%2),.061,fur,(-35,0,20-18*i))
    goggles(head)
    return head

def goggles(head):
    g=Joint('Goggles',head,(0,.002,0),(-50,0,0))
    # Elliptical stitched leather headband.
    for y,r,col in [(0,.069,'673329'),(.033,.039,'90492a'),(-.033,.039,'90492a')]:
        g.torus((0,y,0),.687,.636,r,col,(90,0,0),N=48,M=10,shine=.06)
    for a in np.linspace(0,2*pi,48,endpoint=False):
        for y in (-.039,.039):
            g.line([(.758*sin(u),y,.706*cos(u)) for u in [a,a+.066]],.0048,'ffbe75',N=5)
    g.line([(-.134,0,.641),(0,.032,.676),(.134,0,.641)],.043,'9f4517',steps=10,N=10)
    g.line([(-.124,.016,.66),(0,.044,.691),(.124,.016,.66)],.018,gold,steps=10,shine=.54)
    for s,k in [(-1,'L'),(1,'R')]:
        frame=Joint('Frame.'+k,g,(s*.291,0,.57),(0,s*22,0))
        frame.ball((0,0,.014),(.279,.241,.124),'532639',power=.78,N=28,M=14)
        for z,r,w,h,c,gloss in [(.05,.037,.237,.199,'ae4d19',.24),(.088,.037,.238,.201,gold,.46),
                                (.121,.019,.221,.184,'6c352c',.23),(.123,.014,.212,.176,'ffe187',.32)]:
            frame.torus((0,0,z),w,h,r,c,N=36,M=9,shine=gloss)
        frame.ball((0,0,.122),(.206,.168,.069),cyan,N=32,M=18,form=lens,shine=.28)
        frame.line([(-.149,.058,.164),(-.096,.098,.165),(-.027,.12,.171)],[.009,.023,.007],'e9ffff',10)
        frame.ball((.103,-.083,.174),(.047,.01,.006),'8cfbff',(0,0,23),N=12,M=6)
        frame.ball((s*.275,0,.048),(.037,.073,.047),brass,power=.56,N=12,M=8)
        frame.ball((s*.278,0,.093),(.024,.024,.016),'ffdc85',N=10,M=8)
        g.torus((s*.684,0,.309),.084,.092,.017,gold,(0,s*63,0),N=20,M=6,power=.34,shine=.48)
        g.ball((s*.735,0,.195),(.023,.024,.021),gold,N=10,M=7)

def carrot(j,p=(0,0,0),scale=1,angle=0):
    def shape(v,c):
        v[:,0]*=1+.64*v[:,1]
        v[:,2]*=1+.64*v[:,1]
        return v,mix('ff5711',c,.5+.48*v[:,1,None])
    j.ball(p,np.array([.114,.264,.105])*scale,'ffb02a',(0,0,angle),N=18,M=14,form=shape)
    for i in (-1,0,1):
        j.ball(np.array(p)+np.array([.07*i,.307-.033*abs(i),0])*scale,np.array([.049,.119,.039])*scale,
               'a4de35' if i==0 else '55b939',(0,0,-36*i),N=12,M=8)
    for i in range(3):
        x=(-1)**i*(.061-.016*i)
        h=.139-.10*i
        j.line([np.array(p)+np.array([x*k,h+k*.011,(.111-i*.019)*(1-.18*k)])*scale for k in (0,.5,1.3)],
               .008*scale,'d94c0d',N=5)

def backpack(chest):
    bag=Joint('Satchel',chest,(0,-.143,-.377),(-9,0,0))
    for s in (-1,1):
        chest.line([(s*.232,-.014,-.26),(s*.243,.086,-.072),(s*.254,.069,.18),
                    (s*.276,-.107,.285),(s*.34,-.277,.145),(s*.297,-.321,-.26)],
                    .047,leather,26,N=9)
        chest.ball((s*.26,-.033,.268),(.055,.058,.027),gold,(22,s*19,0),power=.42,N=10,M=8)
    bag.ball((0,0,0),(.359,.314,.168),'633228',power=.46,N=28,M=18)
    bag.ball((0,0,-.018),(.351,.300,.172),'b8612c',power=.46,N=28,M=18)
    bag.torus((0,-.061,-.175),.291,.191,.012,'763424',power=.45,N=30,M=7)
    flap=Joint('SatchelFlap',bag,(0,.269,.006))
    flap.ball((0,-.054,-.096),(.379,.129,.15),'b35920',power=.59,N=24,M=14)
    flap.ball((0,-.166,-.191),(.368,.151,.073),'783526',power=.47,N=24,M=16)
    flap.ball((0,-.149,-.199),(.361,.154,.075),'d47934',power=.47,N=24,M=16)
    for x in np.linspace(-.27,.27,12):
        flap.line([(x,-.274,-.251),(x+.023,-.274,-.251)],.006,'ffbf6b',N=5)
    for s,k in [(-1,'L'),(1,'R')]:
        bag.ball((s*.232,-.115,-.198),(.045,.127,.027),'763525',power=.47,N=12,M=10)
        bag.torus((s*.232,-.10,-.228),.052,.048,.011,gold,N=16,M=6,power=.37)
        bag.ball((s*.232,-.195,-.224),(.014,.014,.007),'ffde7d',N=10,M=6)
        side=Joint('Badge.'+k,bag,(s*.354,0,-.032),(0,s*90,0))
        side.ball((0,0,0),(.132,.152,.025),'77342a',N=18,M=10)
        side.torus((0,0,.012),.131,.15,.012,gold,N=22,M=7)
        carrot(side,(0,-.025,.024),.396)
    medallion=Joint('Post',flap,(0,-.158,-.275),(0,180,-20))
    medallion.ball((0,0,0),(.153,.139,.025),'ffda85',N=22,M=12)
    medallion.ball((0,0,.006),(.135,.125,.027),'914029',N=22,M=12)
    carrot(medallion,(0,-.024,.033),.367)

def scarf(chest):
    knot=Joint('Scarf',chest,(0,.055,0))
    knot.torus((0,0,0),.388,.345,.115,'ad102c',(90,0,0),N=40,M=12,shine=.07)
    knot.torus((0,.045,0),.397,.354,.112,'f8203c',(90,0,-5),N=40,M=12,shine=.055)
    knot.torus((0,-.035,.04),.402,.353,.068,'e50f34',(93,0,7),N=40,M=10,shine=.08)
    knot.ball((-.214,.043,-.377),(.154,.136,.128),red)
    for k,ang in [('A',16),('B',-7)]:
        last=knot
        for i in range(4):
            w=.110 if k=='A' else .082
            j=Joint('Ribbon'+k+str(i),last,(-.233,.052,-.415) if i==0 else (0,0,-.244),
                    (ang,-2 if k=='B' else 12,0) if not i else (0,0,0))
            col='ef1730' if k=='A' else 'ba0c2e'
            j.ball((0,0,-.124),(.037,w,.168),col,N=16,M=10,power=.54,shine=.063,form=lambda v,c:(v+np.stack([.21*v[:,1]**2,.065*np.cos(v[:,2]*pi),np.zeros(len(v))],axis=1),c))
            if i==3:
                for q in range(-2,3):
                    j.ball((0,q*w*.374,-.292),(.026,w*.144,.078-.01*(q%2)),col,N=8,M=6,power=.76)
                j.ball((0,0,-.209),(.042,w*1.002,.013),'ff6252',N=10,M=6,power=.5)
            last=j

def build():
    root=Joint('Courier')
    body=Joint('Body',root,(0,.539,0))
    body.ball((0,.033,0),(.43,.503,.392),fur,N=32,M=24,
              form=lambda v,c:(v*np.stack([1-.165*v[:,1],np.ones(len(v)),1-.165*v[:,1]],1),c))
    body.ball((0,-.01,.227),(.322,.365,.192),milk,N=24,M=16)
    chest=Joint('Chest',body,(0,.393,0))
    make_head(chest)
    scarf(chest)
    backpack(chest)
    tail=Joint('Tail',body,(0,-.195,-.48))
    tail.ball((0,0,0),(.208,.199,.224),milk,N=18,M=12)
    for a in np.arange(6)*pi/3:
        tail.ball((.128*cos(a),.128*sin(a),-.036),(.095,.092,.116),fur,N=10,M=8)
    for s,k in [(-1,'L'),(1,'R')]:
        thigh=Joint('Thigh.'+k,root,(s*.226,.295,.052))
        thigh.ball((0,0,0),(.204,.238,.219),fur,N=19,M=13)
        foot=Joint('Foot.'+k,root,(s*.232,.119,.079))
        foot.ball((0,.012,.061),(.178,.125,.265),fur,N=20,M=12)
        for i in range(-1,2):
            foot.ball((i*.089,-.002,.232-.023*abs(i)),(.079,.095,.105),milk,N=12,M=10)
            foot.ball((i*.087,-.076,.224-.022*abs(i)),(.045,.025,.051),'ffa295',N=10,M=7)
        foot.ball((0,-.088,.041),(.099,.03,.096),'ffafa7',N=12,M=8)
        for b in ['UpperArm.','Forearm.']:
            arm=Joint(b+k,chest)
            arm.ball((0,0,0),(.10,.5,.104),fur,N=14,M=10)
        paw=Joint('Paw.'+k,chest)
        paw.ball((0,0,0),(.119,.122,.125),milk)
        for i in [-1,0,1]:
            paw.ball((i*.056,.015,.082-.013*abs(i)),(.051,.079,.065),fur,N=10,M=8)
        paw.ball((-s*.093,-.012,.017),(.054,.078,.073),milk,N=10,M=8)
    props(root)
    return root

def props(root):
    off=(.001,)*3
    gift=Joint('Carrot',root,(0,1.1,.7),s=off)
    carrot(gift)
    chart=Joint('Map',root,(0,1,.75),s=off)
    for i in [-1,0,1]:
        chart.ball((i*.253,0,-.041*abs(i)),(.145,.245,.023),'ffe2a1' if i!=0 else 'fff0c1',
                   (0,17*i,0),N=16,M=10,power=.20)
    chart.line([(-.35,-.173,-.031),(-.143,-.019,.032),(.018,-.133,.03),(.225,.053,-.001),
                (.35,-.018,-.035)],.028,'59c2b9',steps=24)
    chart.line([(-.24,.088,.004),(-.08,.129,.036),(.026,.061,.036),(.144,-.142,.022)],
               .011,'c88033',steps=16)
    for t in [-1,1]:
        chart.line([(.137,.076+t*.053,.029),(.257,.076-t*.053,-.004)],.015,'cc3326')
    sunshade=Joint('Umbrella',root,(0,1.3,0),s=off)
    sunshade.line([(0,.085,0),(0,0,0),(.04,-.093,0),(.113,-.103,0),(.142,-.043,0)],.024,'9b4826',42)
    sunshade.line([(0,0,0),(0,1.794,0)],.016,gold)
    canopy=Joint('Canopy',sunshade,(0,1.787,0))
    canopy.ball((0,.027,0),(.051,.067,.051),gold)
    for i in range(10):
        pts=[]; faces=[]
        for j in range(8):
            f=(j+.001)/7
            for k in range(7):
                a=(i+k/6)*pi/5
                d=sin(k*pi/6)
                radius=.81*f*(1+.035*d)
                pts.append([radius*cos(a),-.365*(f**2.5)+.095*d*f**6,radius*sin(a)])
                if k*j:
                    b=len(pts)-1
                    faces.extend([(b-8,b-1,b),(b-8,b,b-7)])
        canopy.add(pts,faces,'f53142' if i%2 else 'fff0c9')
        canopy.line(pts[::7],.007,'ffa435',N=6)
        canopy.ball(pts[-1],(.028,)*3,gold,N=8,M=6)
    for i in range(7):
        spark=Joint('Spark'+str(i),root,(0,1,0),s=off)
        for t in [0,90]:
            spark.ball((0,0,0),(.042,.142,.03),'ffb400',(0,0,t),N=10,M=8,power=1.42)
            spark.ball((0,0,.014),(.029,.11,.022),'fffa9d',(0,0,t),N=10,M=8,power=1.42)
    for s,k in [(-1,'L'),(1,'R')]:
        bead=Joint('Drop.'+k,root,(0,1,0),s=off)
        bead.ball((0,0,0),(.046,.089,.048),'4ed5ff',form=lambda v,c:(v*np.stack([1-.55*v[:,1],np.ones(len(v)),1-.55*v[:,1]],1),c))
        bead.ball((-.016,.005,.046),(.01,.023,.009),'dcffff',N=8,M=6)

