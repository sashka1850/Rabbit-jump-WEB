"""Both chevron plates share one construction and one pair of glyphs."""
import math
from math import sin,cos,pi,tau
from mathutils import Vector as V, Matrix
from shapes import Mesh, FRONT, Z, IDENT, YAXIS, XAXIS
from meadow import grass

AXLE=-1.41
SPAN=1.36
PAD=2.42

def panel(m,p,w,h,d,r,color,wood=False):
    # Three nested outlines produce a radiused corner and a thin chamfer.
    verts=[]
    uvs=[]
    rings=[]
    for depth,inset in [(d/2,.016),(-d/2+.028,0),(-d/2,.029)]:
        ids=[]
        for j in range(4):
            cx=(1 if j in [0,3] else -1)*(w/2-r)
            cz=(1 if j<2 else -1)*(h/2-r)
            for k in range(4):
                a=(j+k/3)*pi/2
                x=cx+cos(a)*(r-inset)
                z=cz+sin(a)*(r-inset)
                ids.append(len(verts))
                verts.append(p+V((x,depth,z)))
                uvs.append((.25+x/w*.38,.7-z/h*.43))
        rings.append(ids)
    faces=[rings[0][::-1],rings[-1]]
    for a,b in zip(rings,rings[1:]):
        faces.extend([(a[j-1],a[j],b[j],b[j-1]) for j in range(len(a))])
    m.add(verts,faces,color,False,uvs if wood else None)

def badge(m,x,y,z,scale):
    p=V((x,y,z))
    w,h=1.575*scale,.772*scale
    panel(m,p,w+.045,h+.045,.159,.119,'bark')
    panel(m,p+FRONT*.05,w,h,.14,.109,'brass')
    panel(m,p+FRONT*.096,w-.077,h-.077,.088,.084,'wood',True)
    for s in (-1,1):
        for t in (-1,1):
            q=p+V((s*(w*.5-.155),-.152,t*(h*.5-.142)))
            m.disc(q,.065,.037,'gun',8)
            m.egg(q+FRONT*.017,(.051,.032,.051),'silver',7,4)
        # Extrude each chevron as a single bent strip with chamfered corners.
        glyph=[(-.143,.156),(-.048,.25),(.164,.045),(.164,-.045),(-.048,-.25),(-.143,-.156),(.019,0)]
        vs=[]
        for depth,k in [(.14,1),(.207,1),(.227,.886)]:
            for a,b in glyph:
                vs.append(p+V((s*scale*(.29+k*a),-depth,b*scale*k)))
        fs=[list(range(7)),list(range(14,21))]
        for i in range(2):
            for j in range(7):
                a=i*7+j
                b=i*7+(j+1)%7
                fs.append((a,b,b+7,a+7))
        m.add(vs,fs,lambda i:'lip' if i==1 else ('bronze' if i<9 else 'honey'))

def wheel(x):
    m=Mesh()
    center=V((x,0,AXLE))
    m.disc(center,.128,2.95,'gun',14)
    for sign in (-1,1):
        rot=YAXIS if sign==1 else Matrix.Rotation(-pi/2,3,'X')
        outward=FRONT*sign
        pt=lambda y:center+outward*y
        m.disc(pt(1.295),.569,.29,'gun',24,rot,.048)
        m.disc(pt(1.431),.522,.064,'black',20,rot)
        if sign==-1:
            m.disc(pt(1.524),.43,.144,'brass',20,rot)
            m.disc(pt(1.612),.169,.065,'steel',16,rot)
            continue
        # Raised tread, six fasteners and a steel hub.
        for j in range(12):
            a=tau*j/12
            mat=Matrix.Rotation(-a,3,'Y')
            v=V((cos(a),0,sin(a)))
            m.block(pt(1.307)+v*.563,(.068,.252,.146),'gun',.016,mat,segments=1)
        m.disc(pt(1.491),.432,.158,'bronze',26,rot)
        m.disc(pt(1.532),.416,.132,'honey',26,rot,.027)
        m.disc(pt(1.602),.36,.018,'brass',26,rot)
        for j in range(8):
            a=tau*j/8
            v=V((cos(a),0,sin(a)))
            m.block(pt(1.5)+v*.449,(.125,.149,.143),'honey',.025,Matrix.Rotation(-a,3,'Y'),segments=1)
            if sign>0:
                m.egg(pt(1.613)+v*.306,(.029,.023,.029),'lip',6,3)
        m.disc(pt(1.603),.195,.078,'bronze',18,rot)
        m.disc(pt(1.649),.172,.108,'gun',18,rot)
        m.disc(pt(1.708),.133,.075,'steel',16,rot)
        m.egg(pt(1.747),(.083,.041,.083),'silver',10,5)
    return m.object('WheelLeft' if x<0 else 'WheelRight',center)

def cable():
    m=Mesh()
    # Helical strands run behind the visible pair of wheels.
    m.disc((0,0,AXLE),.061,6.1,'gun',8,XAXIS)
    for i,c in enumerate(('steel','gun','silver','steel')):
        pts=[]
        for j in range(65):
            a=j*tau*8/64+i*pi*.5
            pts.append((-3.05+6.1*j/64,.072*cos(a),AXLE+.072*sin(a)))
        m.tube(pts,.052,c,5)
    return m.object('Cable')

def board(m,z,wood):
    verts=[]
    uvs=[]
    for h,e in [(-.179,.053),(-.126,0),(.126,0),(.179,.053)]:
        for i in range(32):
            a=tau*(i+.5)/32
            x=(2.116-e)*math.copysign(abs(cos(a))**.45,cos(a))
            y=(1.197-e)*math.copysign(abs(sin(a))**.45,sin(a))
            verts.append((x,y,z+h))
            uvs.append((.5+.22*x+.023*y,wood+.224-h*1.14))
    fs=[list(range(32))[::-1],list(range(96,128))]
    for j in range(3):
        for i in range(32):
            a=i+j*32
            b=(i+1)%32+j*32
            fs.append((a,b,b+32,a+32))
    m.add(verts,fs,'wood',False,uvs)

def trolley(m,w,d,gray):
    # Two distinct planks. Cut bands of the wood tile at different offsets.
    for i in range(2):
        board(m,-.344-i*.365,.51*i)
    m.block((0,0,-.592),(3.49,1.88,.625),'bark',.17)
    m.block((0,0,-.978),(3.76,1.92,.207),'bark',.05)
    m.block((0,0,-1.147),(3.67,1.98,.175),'wood',.039,wood=.42)
    for s in (-1,1):
        x=s*SPAN
        m.block((x,0,-1.132),(.53,2.398,.764),'gun',.069)
        for t in (-1,1):
            m.block((x,t*1.088,-1.144),(.664,.18,.55),'bronze',.063)
            for z in (-.37,-.735):
                p=V((s*1.55,t*1.121,z))
                m.egg(p,(.043,.038,.043),'gun',8,4)
                m.egg(p+V((0,t*.024,.008)),(.029,.023,.029),'silver',7,3)
    grass(m,w,d,gray)
    m.block((0,-1.254,-.586),(1.24,.32,.5),'bark',.046)
    badge(m,0,-1.406,-.606,.94)
    return [m.object('Deck'),wheel(-SPAN),wheel(SPAN),cable()]

def switch():
    m=Mesh()
    center=V((PAD,-.36,0))
    m.turn(center,[(.95,-.068),(1.034,.004),(1.035,.059),(.99,.112),(.8,.13)],'bronze',28)
    m.disc(center+Z*.09,1.012,.063,'honey',28,IDENT)
    m.turn(center,[(.874,.112),(.862,.186),(.798,.298),(.732,.318)],'gun',28)
    m.disc(center+Z*.297,.766,.061,'lip',28,IDENT)
    m.disc(center+Z*.319,.705,.052,'black',26,IDENT)
    for i in range(12):
        a=tau*i/12
        v=V((cos(a),sin(a),0))
        m.egg(center+v*.844+Z*.199,(.076,.076,.073),'honey',6,3)
    m.block((PAD,-1.512,-.25),(.618,1.164,.42),'bronze',.054)
    badge(m,PAD,-2.047,-.36,.91)
    cap=Mesh()
    cap.turn(center,[(.581,.192),(.63,.349),(.621,.454),(.584,.51),(.529,.536),(.476,.539),(.41,.534),(.24,.543),(0,.545)],'red',32,material='Lacquer')
    return [m.object('Socket'),cap.object('Press',center+Z*.36)]
