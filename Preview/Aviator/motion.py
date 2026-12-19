"""Sample authored poses in local space. The preview supplies flight displacement separately."""
from math import *
import numpy as np
from mesh import Joint,rotation

clips=[
    ('Breathe','Ожидание',3.6,'Характер'),
    ('Measure','Прикидывает расстояние',2.6,'Характер'),
    ('Chin','Чешет подбородок',2.6,'Характер'),
    ('Map','Сверяется с картой',3.3,'Характер'),
    ('Rest','Болтает лапками',3.6,'Характер'),
    ('Charge','Набирает силу',4.8,'Прыжок'),
    ('Launch','Отталкивание',1.0,'Прыжок'),
    ('ShortFlight','Короткий прыжок',1.3,'Прыжок'),
    ('Flight','Обычный прыжок',1.6,'Прыжок'),
    ('PowerFlight','Мощный прыжок',1.9,'Прыжок'),
    ('SoftLanding','Мягкая посадка',1.35,'Прыжок'),
    ('HeavyLanding','Тяжёлая посадка',1.75,'Прыжок'),
    ('EdgeLanding','На самом краю',2.3,'Прыжок'),
    ('OhNo','Ой, кнопка!',2.25,'Реакции'),
    ('Facepalm','Фейспалм',2.45,'Реакции'),
    ('Stomp','Топот и вздох',2.95,'Реакции'),
    ('Catch','Ловит морковку',1.7,'Морковка'),
    ('Stow','Бросок в сумку',2.25,'Морковка'),
    ('Balance','Теряет равновесие',2.15,'Реакции'),
    ('Tumble','Падение',1.9,'Реакции'),
    ('Umbrella','Зонтик',3.1,'Реакции'),
    ('Record','Новый рекорд',2.9,'Победа'),
    ('Adjust','Поправляет очки',2.5,'Характер')
]

def sat(x): return min(1.,max(0.,x))
def ease(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def between(a,b,u): return np.array(a)*(1-u)+np.array(b)*u
def segment(v):
    x,y,z=v
    return (degrees(atan2(z,hypot(x,y))),0,degrees(atan2(-x,y)))

def pose(i,u,duration):
    pose_data=np.array([j.bind for j in Joint.all.values()])
    def setj(name,p=None,r=None,s=None):
        data=pose_data[Joint.all[name].index]
        if p is not None: data[0]=p
        if r is not None: data[1]=r
        if s is not None: data[2]=np.maximum(.001,s)
    def on(a,b,c,d):
        return ease(a,b,u)*(1-ease(c,d,u))
    def pulse(a,b,c):
        return on(a,b,b,c)
    t=u*duration
    phase=u*2*pi
    wave=sin(phase)
    sign=(-1,1)
    sides=((-1,'L'),(1,'R'))
    # Contact frame, torso, face, secondary motion.
    lift=sway=lean=turn=tilt=compress=reach=0.
    pitch=-3.+2*sin(phase)
    yaw=-7.+6*wave
    roll=3.*cos(phase)
    ears=sweep=fan=wind=look_x=look_y=shock=sad=0.
    smile=.78+.12*cos(phase)
    blink=max(pulse(.217,.24,.264),pulse(.74,.764,.788))
    wink=0.
    focus=0.
    glasses=0.
    paws=np.array([(s*.427,-.172+.026*wave,.397) for s in sign])
    feet=np.array([(s*.232,.119,.079) for s in sign])
    soles=np.array([[0.,s*10,0] for s in sign])
    def hand(k,target,w=1.):
        paws[k]=between(paws[k],target,w)
    def reach_face(k,point,w=1.):
        # Keep paws on the same spot even as the head nods or turns.
        target=np.array((0,.57-.06*compress,.10))+rotation((pitch,yaw,roll))@point
        hand(k,target,w)
        # Sweep around the cheek during the reach, keeping the wrist outside the face.
        paws[k]+=(4*w*(1-w))*np.array([sign[k]*.161,0,.187])

    def sparkles(a,b,base_y=1.57):
        for j in range(7):
            v=sat((u-a)/(b-a)*1.3-.30*(j%3)/2)
            angle=j*2*pi/7+.24
            rad=.67+.72*sqrt(v)
            pos=(cos(angle)*rad,base_y+sin(angle)*rad+.22*v,.29+.3*cos(angle))
            setj('Spark'+str(j),pos,(0,0,45+v*80),sin(pi*v)*(.74+.14*(j%4)))

    def sweat(f):
        for (s,k) in sides:
            setj('Drop.'+k,(s*(.65+.32*f),1.77+.28*sin(pi*f)-.13*f,.17), (0,0,-s*44),sin(pi*f))

    # The first five loops return to a common comfortable rest pose.
    if i==1:
        ears=11*pulse(.325,.38,.50)-9*pulse(.405,.46,.54)
        yaw+=7*pulse(.40,.54,.70)
        look_x=.72*sin(phase)
        for k in range(2): paws[k,1]+=.024*sin(phase*2+k)
    elif i==2:
        watch=on(.08,.27,.76,.96)
        lean=13*watch
        pitch-=16*watch
        yaw+=17*watch+6*watch*sin(phase*2)
        focus=watch
        smile*=1-watch
        look_x=.91*watch
        fan=-9*watch
        sweep=12*watch
        reach_face(0,[-.424,.223,.702],watch)
        hand(1,[.474,-.283,.048],watch)
    elif i==3:
        think=on(.06,.285,.78,.96)
        scratch=think*sin(phase*5)
        pitch-=9*think
        roll+=12*think
        yaw-=11*think
        look_x=-think
        look_y=think
        smile*=1-think
        ears=14*think
        fan=9*think
        reach_face(0,[-.13,-.432+.042*scratch,.557+.032*scratch],think)
        hand(1,[.039,-.178,.492],think)
    elif i==4:
        fetch=on(.015,.113,.17,.317)
        unfold=on(.147,.334,.8,.93)
        read=on(.275,.432,.777,.945)
        look=read*sin(phase*3)
        yaw+=12*look-38*fetch
        roll-=7*look
        pitch+=25*read+7*fetch
        smile*=1-unfold
        ears=12*look
        sweep-=9*read
        look_x=look
        look_y=-read
        hand(0,[-.48,-.10,-.31],fetch)
        for n,s in enumerate(sign):
            hand(n,[s*.352,.037+.021*s*look,.797],unfold)
        pos=between([-.49,.951,-.29],[0,.977,.899],unfold)
        setj('Map',pos,(-15*read,-40*(1-unfold),3*look),(unfold*unfold,unfold,unfold))
        setj('SatchelFlap',r=(33*fetch,0,0))
    elif i==5:
        sit=on(.033,.23,.806,.975)
        lean=-10*sit
        pitch+=7*sit
        yaw-=17*sit
        sweep+=10*sit
        compress=.84*sit
        lift=-.010*sit
        blink=max(blink,on(.39,.425,.508,.55))
        for n,s in enumerate(sign):
            kick=sin(phase*4)*s
            feet[n]+=np.array([.043*s,.119+.108*kick,.343+.049*kick])*sit
            soles[n,0]=(-50-24*kick)*sit
            hand(n,[s*.379,-.207,.363],sit)
    elif i in (6,7,8,9,10):
        # Force uses the same min-to-max duration as the game's 1..7 slider.
        power=(1-abs(2*u-1)) if i==6 else (1-ease(.155,.4,u)) if i==7 else 0
        air=0. if i==6 else ease(.20,.52,u) if i==7 else 1.
        strength={6:0.,7:.81,8:.15,9:.54,10:1.}[i]
        apex=sin(pi*u) if i>=8 else 0
        dive=2*u-1 if i>=8 else -1
        wind=air*(.34+.63*strength)
        tremor=ease(.766,1,power)*sin(phase*22)
        compress=1.23*power-.47*pulse(.19,.35,.585)*(i==7)
        lean=19*power+(7+strength*33+12*dive)*air
        pitch=-3-20*power-air*(12+16*strength+5*dive)
        sweep=44*power+air*(20+36*strength+6*apex)+2.5*tremor
        fan=-8*power-(5+strength*8)*air
        yaw=-6+6*air
        roll+=1.2*tremor
        focus=.91*power+.43*strength*air
        smile=.8*(1-power)+.15*air
        look_y=.48*power-.84*dive*air
        blink=0
        for n,s in enumerate(sign):
            hand(n,[s*.469,-.237,-.143],power)
            # Tiny hops tuck both feet. Long jumps have a leading paw and trailing leg.
            if i==8: target=[s*.294,-.069,.514]
            elif i==10 or i==7: target=[s*.4,.221,.837] if n==0 else [.443,.042,.76]
            else: target=[s*.646,-.035+.067*s,.4-.126*s]
            hand(n,target,air)
            soles[n,0]=air*(27+27*strength+14*s-24*max(0,dive))+.8*tremor
            feet[n]+=air*np.array([s*.028,.045+.084*apex-.068*s,.037-(.249+.15*s)*strength+.192*max(0,dive)])
            if i==8:
                feet[n]+=[0,.084*apex,.069*apex]
            elif i==7:
                feet[n,1]-=.131*pulse(.221,.402,.58)
    elif i in (11,12,13):
        hard=1 if i==12 else .48
        contact=.207 if i!=13 else .144
        approach=1-ease(.01,contact,u)
        squash=pulse(contact-.065,contact+.067,contact+.29)
        settle=pulse(contact+.202,contact+.312,contact+.518)
        follow=pulse(contact+.05,contact+.182,contact+.406)
        compress=hard*(1.34*squash-.34*settle)
        lean=21*approach+hard*(20*squash-8*settle)
        pitch+=hard*(17*squash-13*settle)
        sweep=30*approach+hard*(-28*follow+15*settle)
        fan+=21*hard*follow
        wind=.4*approach+.72*follow*hard
        blink=max(blink,hard*on(contact-.042,contact+.016,contact+.113,contact+.218))
        smile*=1-.97*follow
        glasses=hard*9*follow
        for n,s in enumerate(sign):
            feet[n,2]+=.154*approach
            soles[n,0]-=25*approach
            hand(n,[s*.36,-.107,.553],approach)
            hand(n,[s*.488,-.33,.16],squash)
        if i==13:
            edge=on(.115,.23,.626,.893)
            wobble=sin(phase*3.1)*edge
            lean+=21*edge+11*wobble
            pitch+=7*edge
            look_y=-edge
            shock=edge
            tilt-=8*wobble
            ears+=9*wobble
            hand(0,[-.738,.019+.2*wobble,.069],edge)
            hand(1,[.709,-.028-.187*wobble,.032],edge)
            soles[1,0]+=36*edge
            feet[1,1]+=.108*edge
            feet[1,2]-=.136*edge
            sweat(sat((u-.186)*2.46))
    elif i==14:
        alarm=on(.041,.184,.692,.94)
        gasp=pulse(.033,.185,.516)
        shake=sin(phase*5)*on(.27,.371,.697,.839)
        compress=.43*pulse(.0,.075,.149)-.16*gasp+.45*on(.46,.69,.76,.96)
        tilt=4*shake
        lean=-10*gasp+12*alarm*ease(.344,.67,u)
        roll+=8*shake
        pitch+=-14*gasp+11*alarm*ease(.426,.65,u)
        shock=alarm
        smile+=.27*alarm
        fan=19*alarm
        ears=16*shake
        sweep+=29*alarm
        for n,s in enumerate(sign):
            reach_face(n,[s*.698,.163,.269],alarm)
        sweat(sat((u-.138)*2.75))
    elif i==15:
        hide=on(.073,.242,.685,.942)
        sink=on(.225,.52,.753,.978)
        pitch+=19*sink
        lean+=9*sink
        yaw+=6*sin(phase*3)*sink
        sweep+=32*sink
        fan+=23*sink
        sad=hide
        blink=max(blink,hide)
        reach_face(0,[-.168,.097-.159*sink,.659],hide)
        hand(1,[.437,-.339,.089],hide)
    elif i==16:
        angry=on(.022,.151,.426,.541)
        sigh=on(.423,.563,.797,.972)
        stomp=pulse(.032,.174,.259)+pulse(.277,.359,.441)
        beat=pulse(.195,.268,.335)+pulse(.376,.462,.576)
        sad=max(angry,sigh)
        focus=angry
        feet[0]+=[0,.226*stomp,.116*stomp]
        soles[0,0]=-17*stomp
        compress=.49*beat+.46*sigh
        sweep+=39*sigh-9*beat
        fan+=26*sigh
        pitch+=13*sigh+9*beat
        yaw-=24*sigh
        look_y=.93*sigh
        roll-=10*sigh
        blink=max(blink,on(.431,.48,.578,.631))
        for n,s in enumerate(sign):
            hand(n,[s*.47,-.194,-.011],angry)
            hand(n,[s*.34,-.353,.292],sigh)

    elif i in (17,18):
        if i==17:
            catch=ease(.038,.43,u)
            show=on(.022,.114,.664,.914)
            hold=on(.094,.369,.676,.936)
            hug=pulse(.376,.507,.785)
            p=between((.156,1.428,1.398),(.0,1.003,.723),catch)
            p[1]+=.294*sin(pi*catch)-.071*hug
            pitch+=15*catch*show-12*sin(pi*catch)
            yaw+=8*show
            look_y=show*(.72-1.42*catch)
            compress=.27*hug
            smile+=.22*show
            for n,s in enumerate(sign): hand(n,[s*.173,.033-.056*hug,.622+.092*(1-catch)],hold)
            setj('Carrot',p,(0,0,45*(catch-1)),show)
            sparkles(.405,.954,1.16)
        else:
            arm=on(.01,.166,.313,.537)
            toss=sat((u-.256)/.502)
            prep=pulse(.134,.229,.31)
            open_bag=on(.34,.54,.756,.903)
            lean=-8*sin(toss*pi)+9*prep
            pitch-=29*sin(toss*pi)
            look_y=sin(toss*pi)
            yaw-=28*open_bag
            roll-=12*sin(toss*pi)
            fan=13*open_bag
            hand(0,[-.464,.018+ease(.227,.46,u)*.428-.09*prep,.567],arm)
            hand(1,[.46,-.20,.12],open_bag)
            arc=sin(toss*pi)
            p=(-.468-.927*arc+.41*toss,.988+1.336*arc-.153*toss-.118*prep,.72-1.24*toss)
            setj('Carrot',p,(toss*355,0,-13-188*toss),on(0,.134,.67,.794)*.9)
            setj('SatchelFlap',r=(82*open_bag,0,0))
            sparkles(.69,.979,1.04)
    elif i==19:
        struggle=on(.014,.19,.68,.982)
        wiggle=sin(phase*2.35)*struggle
        tilt+=26*wiggle
        roll+=-16*wiggle
        ears=18*wiggle
        fan+=21*struggle
        sway=-.135*wiggle
        shock=struggle
        yaw+=23*wiggle
        look_y=-struggle
        for n,s in enumerate(sign):
            hand(n,[s*.693,.096+s*.194*cos(phase*5),.144],struggle)
            feet[n,1]+=.197*max(0,s*wiggle)
            soles[n,2]=19*s*max(0,s*wiggle)
        sweat(sat((u-.162)*1.8))
    elif i==20:
        panic=ease(.03,.259,u)
        flop=sin(phase*3)
        shock=panic
        pitch-=24*panic
        lean=-13*panic
        roll+=14*flop*panic
        tilt=17*sin(phase)*panic
        sweep-=12*panic
        fan+=15*panic
        wind=panic
        blink=max(blink,ease(.744,.891,u))
        for n,s in enumerate(sign):
            hand(n,[s*.816,.547+.213*s*flop,.315],panic)
            feet[n,1]+=.123*s*flop*panic
            feet[n,2]+=(.142+.182*s*flop)*panic
            soles[n,0]=(-21-31*s*flop)*panic
        sweat(sat((u-.135)*2.1))
    elif i==21:
        pull=on(.048,.236,.84,.99)
        unfurl=on(.215,.343,.797,.91)
        tug=pulse(.265,.362,.49)
        rock=sin(phase*2)*unfurl
        tilt+=7*rock
        yaw+=13*rock
        roll+=5*rock
        wind=.55*pull
        pitch-=13*pull
        look_y=.82*pull
        fan+=15*pull
        sweep+=29*pull
        compress=-.28*tug
        shock=pulse(.113,.241,.413)
        # Carry the shaft in front of the ear on the visible side.
        grip=np.array([-.824,.369,.402])
        hand(0,grip,pull)
        hand(1,[.638,-.115,.128],pull)
        handle=rotation((0,0,tilt))@(grip+[0,.929,0])
        setj('Umbrella',handle,(0,0,tilt-11),pull)
        setj('Canopy',(0,1.787,0),(0,0,0),(.077+1.055*unfurl+.102*tug,.777+.27*unfurl,.077+1.055*unfurl+.102*tug))
        for n,s in enumerate(sign):
            feet[n,2]+=(.028+.092*rock*s)*pull
            soles[n,0]=(16+14*s*rock)*pull
    elif i==22:
        prep=pulse(.017,.13,.255)
        hop=on(.132,.299,.58,.753)
        land=pulse(.653,.755,.894)
        compress=.88*prep+.64*land-.262*hop
        roll=10*hop*sin(phase*2)
        yaw-=19*hop
        pitch-=11*hop
        smile+=.31*hop
        sweep+=22*hop
        fan+=16*hop
        blink=max(blink,on(.27,.334,.416,.489))
        wind=hop
        for n,s in enumerate(sign):
            hand(n,[s*.819,.465+.117*s*sin(phase*3),.29],hop)
            feet[n]+=np.array([.114*s,.012+.089*(1+s),-.179])*hop
            soles[n,0]=33*hop
        sparkles(.234,.921)
    elif i==23:
        slip=on(.104,.253,.489,.664)
        adjust=on(.277,.444,.641,.843)
        glasses=49*slip-5*pulse(.581,.672,.802)
        pitch+=9*pulse(.054,.127,.266)-8*adjust
        yaw-=23*on(.095,.365,.788,.961)
        wink=pulse(.638,.743,.851)
        roll+=9*adjust
        smile+=.162*adjust
        reach_face(0,[-.504,.417-.386*slip,.444+.123*slip],adjust)
        setj('Spark0',(-.532,1.99,.532),(0,0,u*175),1.35*pulse(.659,.767,.89))


    breath=.016*sin(phase*2)
    bank=lean*.55 if i in (6,7,8,9,10,13,20) else 0
    setj('Body',(sway,.539+lift-.09*compress+breath,0),(bank,turn,tilt),
         (1+.086*compress,1-.112*compress+.009*wave,1+.065*compress))
    setj('Chest',(0,.393,0),(lean-bank,0,0))
    setj('Tail',(0,-.195+.022*sin(2*phase),-.48),(0,0,14*wave))
    setj('Head',(0,.57-.06*compress,.10),(pitch,yaw,roll))
    setj('Nose',(0,-.133+.006*sin(phase*8),.704))
    setj('Goggles',(0,.002+.023*sin(phase*2)*wind,0),(-50+glasses,0,1.3*wind*sin(phase*4)))
    setj('Smile',s=(max(.001,1-sad)*(1-.49*shock),max(.001,smile)*(1-sad),max(.001,smile*2)*(1-sad)))
    setj('Lips',s=1-max(shock,sad))
    setj('Frown',s=sad)
    for n,(s,k) in enumerate(sides):
        flap=sin(phase*2+s*.72)
        setj('Ear.'+k,r=(-17-sweep+4*flap+ears*s,s*4,-s*(18+fan+4*sin(phase+s*.4))))
        blink_amount=max(blink,wink if s==-1 else 0)
        openness=(1-blink_amount)*(1-.31*focus)
        setj('Eye.'+k,s=(1+.07*shock,openness*(1+.07*shock),.694*min(1,openness*3)))
        setj('Lid.'+k,s=ease(.67,.96,blink_amount))
        setj('Look.'+k,(-s*.017+look_x*.026,look_y*.031,.043))
        setj('Brow.'+k,(s*.32,.249+.03*shock-.028*focus,.50),(-8,s*24,s*(-27*sad+19*focus)))
        setj('Foot.'+k,feet[n],soles[n])
        thigh=between([s*.225+sway,.369+lift-.078*compress,0],feet[n]+[0,.13,.064],.53)
        setj('Thigh.'+k,thigh,(0,0,0),(1,.99-.12*compress,1))
        shoulder=np.array([s*.278,-.067,.109])
        elbow=between(shoulder,paws[n],.49)+np.array([s*.087,-.072,-.078])
        if i in (2,3,14,15,20,21,22,23):
            guard=ease(-.11,.443,paws[n,1])
            outside=np.array([s*.725,.234,min(.452,paws[n,2])]) if i in (14,20,21,22) else np.array([s*.562,.234,.695])
            elbow=between(elbow,outside,guard)
        for a,b,name in [(shoulder,elbow,'UpperArm.'),(elbow,paws[n],'Forearm.')]:
            length=np.linalg.norm(b-a)
            setj(name+k,(a+b)*.5,segment(b-a),(1,length+.118,1))
        setj('Paw.'+k,paws[n],(-15,8*s,s*7))
    for k,j in [('A',1),('B',-1)]:
        for m in range(4):
            w=sin(phase*(3 if i in (8,9,10,20) else 2)-m*.99+j*1.13)
            a=(10+7*j-.91*lean if m==0 else -1.5)+(12+4*wind)*w
            setj('Ribbon'+k+str(m),r=(a,12 if m==0 else 4*cos(2*phase-m),6*j*w))
    return pose_data

