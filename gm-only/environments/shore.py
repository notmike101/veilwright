"""Original shoreline dressing. All solids and walk planes stay owned by banks.build."""
from math import sin, cos, pi, tau

from carve import dressing

PILOTS = ('B06','C01')


def paving(m, plank, x, y, grade, rng):
    def skin(mat, pts, h=0):
        m.face(mat, [(x+u,y+v,grade(y+v)+h) for u,v in pts])

    skin('ink',[(-1,-1),(1,-1),(1,1),(-1,1)],-.014)
    n = 7 if plank else 5
    for i in range(n):
        a,b = i*2/n-.992,(i+1)*2/n-1.008
        if plank:
            cuts = [-1,1] if rng.random()<.72 else [-1,rng.choice((-.33,.28)),1]
            for lo,hi in zip(cuts,cuts[1:]):
                l,r = lo+.006,hi-.006
                mat = rng.choice(('pine','oak','oak','oak','oak','bark'))
                skin(mat,[(l,a),(r,a),(r-.004,b),(l+.007,b)])
                if i%3==0:
                    u = l+.078
                    skin('iron',[(u,a+.06),(u+.035,a+.06),(u+.035,a+.094),(u,a+.094)],.002)
        else:
            cuts = [-1,rng.uniform(-.42,-.2),rng.uniform(.24,.43),1] if i%2 else [-1,rng.choice((-.24,.27)),1]
            for lo,hi in zip(cuts,cuts[1:]):
                l,r = lo+.009,hi-.009
                q = rng.uniform(.026,.089)
                mat = rng.choice(('stone','stone','stone','ash','slate','stone'))
                if y==-5 and x in (-6,2):
                    mat = 'lime' if i in (0,4) else 'ash'
                skin(mat,[(l,a+q),(l+.05,a),(r-q,a),(r,a+.033),
                          (r,b-q),(r-.066,b),(l+q,b),(l,b-.04)])


def rope(m, a, b, sag=.22, width=.027, mat='rope'):
    last = a
    for i in range(1,9):
        t = i/8
        x,y,z = (u+t*(v-u) for u,v in zip(a,b))
        point = x,y,z-sag*4*t*(1-t)
        m.tube(mat,last,point,width,5)
        last = point


def spar(m,a,b,r=.13):
    m.tube('timber',a,b,r,8)


def wheel(m,x,y,h,r):
    for j in range(16):
        a,b = j*tau/16,(j+1)*tau/16
        p = (x+r*cos(a),y,h+r*sin(a))
        m.tube('iron',p,(x+r*cos(b),y,h+r*sin(b)),r*.084,6)
        if j%2==0:
            m.beam('oak',(x,y,h),p,r*.053)
    m.tube('brass',(x,y-.14,h),(x,y+.14,h),r*.14,8)


def case(m,x,y,z,w,d,h):
    m.box('timber',x,y,z+h/2,w,d,h)
    for j in (-1,1):
        m.box('iron',x+j*w*.36,y,z+h/2,.046,d+.022,h+.02)
        m.box('pine',x,y,z+h/2+j*(h/2-.045),w+.03,d+.03,.07)
    for i in range(4):
        m.box('oak',x,y-d/2,z+.08+(i+.5)*(h-.16)/4,w-.06,.018,(h-.16)/4-.008)
    # Forged drop handle, two staples 20 cm apart.
    for i in (-.10,.10):
        m.box('brass',x+i,y-d/2-.035,z+h*.58,.04,.082,.128)
    m.beam('iron',(x-.11,y-d/2-.066,z+h*.52),(x+.11,y-d/2-.066,z+h*.52),.024)


def cask(m,x,y,z,r):
    for i in range(4):
        a,b = i*.68,(i+1)*.68
        m.join('oak' if i!=2 else 'pine', *[[(x+cos(t*pi/6)*r*(.84+.16*sin(k*pi/2.72)),
                   y+sin(t*pi/6)*r*(.84+.16*sin(k*pi/2.72)),z+k*r) for t in range(12)] for k in (a,b)])
    for k in (.20,.79,2,2.5):
        m.tube('iron',(x,y,z+k*r),(x,y,z+(k+.13)*r),r*(.89+.16*sin(k*pi/2.72)),12)
    m.box('timber',x,y,z+2.73*r,1.59*r,.14*r,.04,.6)


def winch(m,x,y,z):
    for dx in (-.53,.53):
        for sign in (-1,1):
            spar(m,(x+dx,y+sign*.53,z),(x+dx,y,z+1.04),.09)
        m.box('timber',x+dx,y,z+.11,.25,1.42,.22)
    m.tube('oak',(x-.82,y,z+.89),(x+.82,y,z+.89),.19,9)
    for j in range(8):
        u=x-.36+j*.09
        m.tube('rope',(u,y,z+.89),(u+.081,y,z+.89),.27,10)
    m.beam('iron',(x-.8,y,z+.9),(x-.8,y-.38,z+1.1),.041)
    m.beam('brass',(x-.8,y-.38,z+1.1),(x-.57,y-.38,z+1.1),.038)


def clutter(m,mark,x,y,z,rng):
    if mark=='t':
        dressing(m,mark,x,y,z,rng)
        case(m,x-.52,y-.33,z,.65,.69,.57)
    elif mark=='c':
        case(m,x-.13,y,z,1.35,.88,.73)
        case(m,x-.34,y+.07,z+.74,.68,.54,.43)
        m.box('red',x+.29,y-.12,z+.752,.36,.75,.035)
        m.box('red',x+.29,y-.49,z+.59,.36,.04,.32)
    elif mark=='w':
        if y==-3:
            m.box('slate',x,y,z+.18,1.6,1.5,.36)
            m.tube('stone',(x,y,z+.35),(x,y,z+1.02),.56,8)
            m.tube('lime',(x,y,z+.98),(x,y,z+1.15),.72,8)
            m.tube('ink',(x,y,z+1.15),(x,y,z+1.19),.48,10)
            m.tube('brass',(x,y,z+1.19),(x,y,z+1.25),.29,8)
        else:
            for dx,dy,r in ((-.42,-.37,.31),(.26,.36,.45),(.43,-.45,.29)):
                cask(m,x+dx,y+dy,z,r)
    elif mark=='p':
        if (x,y) in ((-2,-9),(6,-3)):
            winch(m,x,y,z)
        elif (x,y) in ((4,-9),(8,1)):
            case(m,x,y+.31,z,1.46,.85,.72)
            cask(m,x+.44,y-.46,z,.32)
            cask(m,x-.43,y-.41,z,.28)
        else:
            for i,h in ((-.45,1.21),(0,1.47),(.45,.86)):
                spar(m,(x+i,y,z-.1),(x+i,y,z+h),.18)
                for j in range(3):
                    k=z+h-.27+j*.056
                    m.tube('rope',(x+i,y,k),(x+i,y,k+.05),.2,8)
            wheel(m,x,y-.27,z+.43,.42)
    elif mark=='#':
        for i in range(4):
            m.box(rng.choice(('ash','slate','stone')),x,y,z-1.05+.45*i,1.99,1.98,.44)
        m.box('lime',x,y,z+.55,1.97,1.96,.14)
        if y==1 and x==6:
            for i in range(3):
                cask(m,x-.58+i*.54,y+.23,z+.62,.24)



def crane(m):
    # Broad trestle, suspended purchase and a treadwheel at the water's edge.
    for x in (-3.9,-2.45):
        for y in (.54,3.38):
            spar(m,(x,y,.48),(x,1.96,5.37),.17)
            m.box('iron',x,y,.71,.44,.49,.25)
        spar(m,(x,2,3.94),(x+1.42,1.9,5.14))
    for h in (1.19,3.6,5.1):
        m.box('oak',-3.16,1.96,h,2.27,.26,.22)
    wheel(m,-3.24,1.05,2.6,1.49)
    spar(m,(-3.24,.61,2.6),(-3.24,3.16,2.6),.2)
    spar(m,(-4.59,1.92,4.92),(2.44,1.76,5.69),.16)
    for x in (-3.9,-2.45):
        rope(m,(x,3.38,.66),(2.41,1.76,5.69),.22,.04)
    for x in (2.12,2.39):
        m.beam('rope',(x,1.76,5.68),(x,1.76,3.33),.035)
    wheel(m,2.25,1.76,3.33,.22)
    for x in (1.63,2.87):
        m.beam('rope',(2.25,1.76,3.32),(x,1.76,2.12),.033)
    case(m,2.25,1.76,1.67,1.32,.88,.91)
    for i in (-.53,.53):
        m.box('rope',2.25+i,1.76,2.14,.058,.98,1)
    # Overlapping canvas panels on the starboard load.
    for i in range(9):
        x=2.27+i*.23
        m.face('red' if i%4 else 'linen',[(x,.72,.74),(x+.23,.72,.74),
            (x+.23,3.16,2.78),(x,3.16,2.78)])


def ruin(m):
    # A carved landing and balustrade climbing past the old tide pillars.
    for x in (-4.54,-.36):
        for i in (0,3,6,9):
            y,h=.31+i*.37,.24+i*.224
            m.box('slate',x,y,h+.52,.29,.3,1.04)
            m.box('lime',x,y,h+1.04,.38,.38,.12)
        m.beam('brass',(x,.24,1.39),(x,3.76,3.52),.055)
    for x in (1.03,4.28):
        spar(m,(x,.26,.3),(x,.26,3.16),.09)
    rope(m,(1.03,.26,3.11),(4.28,.26,3.11),.25)
    for j in range(9):
        x=1.18+.35*j
        h=3.09-.25*(1-((x-2.65)/1.625)**2)
        m.face('red' if j%3 else 'linen',[(x-.155,.26,h),(x-.03,.17,h-.55),(x+.155,.26,h)])


def pier(m,x,y):
    spar(m,(x,y,-1.65),(x,y,.42),.163)
    m.tube('iron',(x,y,.23),(x,y,.33),.173,8)
    m.tube('rope',(x,y,.02),(x,y,.16),.176,8)


def edge(m,a,b,grade,wood,rng):
    x,y=a
    u,v=b
    dx,dy=u-x,v-y
    if wood:
        # Deck ends just above water, diagonal bracing under each stringer.
        m.beam('timber',(x,y,-.16),(u,v,-.16),.2)
        m.beam('oak',(x,y,-1.16),(u,v,-.18),.102)
        if x in (-3,-1) and u in (-3,-1) and -8<=y<=-4:
            m.beam('lime',(x,y,.017),(u,v,.017),.045)
    else:
        for i in range(4):
            for l,r in ([(0,1)] if i%2==0 else [(0,.5),(.5,1)]):
                coords=[(x+dx*t-dy*q,y+dy*t+dx*q) for t,q in ((l,-.02),(r,-.02),(r,.09),(l,.09))]
                m.join(rng.choice(('ash','stone','slate')), *[[(p,q,grade(q)-i*.43+s) for p,q in coords]
                                                            for s in (-.44,-.03)])


def arch(m,x,y,z,r):
    for side in (-1,1):
        u=x+side*(r+.46)
        m.box('slate',u,y,z*.5-1,1.45,2.25,z+2)
        for j in range(8):
            m.box('stone' if j%2 else 'ash',u,y,z-4.6+.61*j,1.55,2.5,.57)
        m.box('lime',u,y,z,1.99,2.85,.34)
        m.box('slate',u,y,z-3.4,2.24,3.3,1.3)
    for i in range(17):
        a,b=(i+.01)*pi/17,(i+.99)*pi/17
        span=[(ang,d) for ang,d in ((a,r),(a,r+.96),(b,r+.96),(b,r))]
        m.join('lime' if i==8 else ('stone' if i%3 else 'ash'),
               *[[(x+d*cos(ang),v,z+d*sin(ang)) for ang,d in span] for v in (y+.99,y-1.0)])
    m.box('ash',x,y,z+r+1,2*r+1.9,2.5,.46)
    m.box('moss',x,y,z+r+1.25,2*r+1.8,2.28,.12)


def rock(m,x,y,z,r,h,rng,mat):
    ring = [(r*rng.uniform(.95,1.04)*cos(i*tau/7),r*.85*sin(i*tau/7)) for i in range(7)]
    m.join(mat,*[[(x+u*k+dx,y+v*k,z+height) for u,v in ring]
                 for k,dx,height in ((1,0,0),(.68,.12*r,h))])


def bank(m,x,y,r,h,rng):
    rock(m,x,y,-1.79,r,h,rng,rng.choice(('slate','ash','stone')))
    rock(m,x+.12*r,y,-1.82+h,.72*r,.18*r,rng,'gravel')
    for i in range(3):
        u=x+r*rng.uniform(-.43,.5)
        v=y+r*rng.uniform(-.4,.35)
        rock(m,u,v,h-1.76,r*.26,r*.22,rng,rng.choice(('leaf','moss')))
    if r>2 and rng.random()<.41:
        a=h-1.77
        s=rng.uniform(2.4,5.2)
        spar(m,(x,y,a),(x+.38,y,a+s),.11)
        for i in range(5):
            u,v=x+1.07*cos(i*2.4),y+1.12*sin(i*2.4)
            b=a+s+i*.38
            spar(m,(x+.21,y,a+s*.56),(u,v,b),.055)
            rock(m,u,v,b-.12,1.6,1.17,rng,'leaf' if i<4 else 'moss')


def waterside(m,wood,rng):
    if wood:
        # Floats on a submerged haul net leave the full rectangle visibly open.
        for j in range(7):
            y = -7.72+j*.57
            rope(m,(-2.96,y,-.57),(-1.04,y,-.57),.17,.021)
            for x in (-2.68,-1.32):
                m.tube('rust' if j%2 else 'lime',(x,y,-.66),(x,y,-.46),.11,7)
        for x in (-2.66,-2.22,-1.78,-1.34):
            m.beam('rope',(x,-8,-.69),(x,-4,-.69),.022)
        # Slung drying lines beyond the east rail.
        for y in (-10,-5):
            spar(m,(11.23,y,-1.54),(11.23,y,2.36),.083)
        rope(m,(11.23,-10,2.31),(11.23,-5,2.31),.43)
        for i in range(17):
            y=-9.83+.27*i
            top=2.31-.43*(1-((y+7.5)/2.5)**2)
            for j in (-1,1):
                m.beam('rope',(11.23,y,top),(11.23,y+j*.53,.4),.018)
            m.tube('clay' if i%3 else 'linen',(11.23,y,top-.1),(11.23,y,top+.08),.083,6)
        for x in range(-11,12,2):
            pier(m,x,-16.14)
        for x in (-11.15,11.15):
            for y in range(-16,3,2):
                pier(m,x,y)
            for y in (-14,-10,-6,-2):
                rope(m,(x,y,.22),(x,y+2,.22),.3,.043)
        for x,y in ((-3,-4),(-3,-8),(-1,-4),(-1,-8)):
            spar(m,(x,y,-1.54),(x,y,.22),.104)
        # Layered sail profiles beyond the water channel.
        for x,y,h in ((-16,6,8),(11,12,7),(17,-3,10)):
            # Raised ends, sheer strake and ribs, with one loose triangular sail.
            outline = [(-4,0),(-2.26,-1.13),(1.84,-1.13),(3.85,0),(1.84,1.13),(-2.26,1.13)]
            for z,k,l,mat in ((-1.63,.66,1,'timber'),(-.43,1,1.03,'teal'),(-.29,1.03,1.04,'oak')):
                top = -.43 if z < -1 else z+.14
                m.join(mat,*[[(x+u*q,y+v*q,t) for u,v in outline] for q,t in ((k,z),(l,top))])
            for sign in (-1,1):
                for j in range(6):
                    m.box('iron',x-1.92+j*.68,y+sign*1.14,-.72,.084,.12,1.05)
                spar(m,(x+sign*2.3,y,-.35),(x+sign*4.3,y,.49),.11)
            case(m,x+1.47,y,-.14,1.33,1.29,.7)
            spar(m,(x,y,-.71),(x,y,h),.146)
            spar(m,(x-2.81,y,h*.84),(x+2.81,y,h*.84),.082)
            if h==10:
                m.face('red',[(x-3,y,.59),(x+2.56,y,.59),(x+2.56,y,h*.83)])
                spar(m,(x-3,y,.59),(x+2.56,y,h*.83),.056)
            else:
                def row(j):
                    t=j/8
                    return [(x+sign*(2.66-.61*t),y-.69*sin(pi*t),h*(.829-.67*t)) for sign in (-1,1)]
                for i in range(8):
                    m.face('linen' if i!=6 else 'rust',row(i+1)+row(i)[::-1])
            for sign in (-1,1):
                rope(m,(x,y,h*.96),(x+sign*3.1,y,-.55),.1)
            m.face('red',[(x,y,h),(x,y,h-.63),(x+2,y,h-.48)])
    else:
        # A lean-to along the blocked west wall. No colliding eaves over the path.
        for y in (-5.83,-2.3,1.23):
            for x,h in ((-12.84,3.46),(-11.19,2.47)):
                spar(m,(x,y,.32),(x,y,h),.091)
            spar(m,(-12.84,y,3.46),(-11.19,y,2.47),.074)
        for i in range(20):
            y=-5.9+i*.36
            mat='red' if i%5 else 'linen'
            m.face(mat,[(-12.91,y,3.62),(-11.04,y,2.46),
                        (-11.04,y+.36,2.46),(-12.91,y+.36,3.62)])
            m.face(mat,[(-11.04,y,2.46),(-11.04,y+.18,2.18),(-11.04,y+.36,2.46)])
        for j in range(5):
            case(m,-11.74,-5+j*1.13,.62,.93,.91,.58)
        for x in (-10,0,10):
            arch(m,x,9,3.45,4.04)
        # Carry the upper landing beyond the stair and buttress both ends of the arcade.
        for x in (-18,18):
            for j in range(3):
                bank(m,x+2*j*(1 if x>0 else -1),9,4.15,11+j*.4,rng)
        m.box('ash',-2.48,8, .31,4.57,8,3.86)
        for j in range(9):
            m.box('stone',-2.48,4.43+j*.89,2.26,4.58,.88,.085)
            for u in (-4.58,-.4):
                m.box('slate',u,4.43+j*.89,2.64,.44,.87,.73)
                m.box('lime',u,4.43+j*.89,3.04,.53,.87,.12)
        for j in range(6):
            bank(m,-15.8,3-3.1*j,3.2,rng.uniform(2.1,3.38),rng)
        for j in range(16):
            x=rng.choice((-14.5,-5.1,5.2,14.4))+rng.uniform(-1.38,1.38)
            for k in range(rng.randint(3,9)):
                m.face('leaf' if k%2 else 'moss',[(x-.18,7.67,8.93-k*.26),
                        (x+.06,7.54,8.4-k*.26),(x+.19,7.67,8.93-k*.26)])
        for j in range(12):
            x=-8.8+j*1.43
            y=-15.72+rng.uniform(-.38,.24)
            rock(m,x,y,-1.72,1.92,rng.uniform(.5,1.11),rng,'slate')
            if j%4!=1:
                rock(m,x,y,-1.18,1.37,rng.uniform(.21,.59),rng,'gravel')
                for _ in range(14):
                    u,v=x+rng.uniform(-.67,.67),y+rng.uniform(-.38,.58)
                    m.face(rng.choice(('reed','leaf','moss')),[(u-.06,v,-1.12),(u+.06,v,-1.12),
                            (u+rng.uniform(-.31,.28),v+.11,rng.uniform(-.49,.32))])
        for x,y in ((-11,-10),(-10,-13),(9,-13),(10,-11),(12,-9),(12,-6),(13,-3)):
            r=rng.uniform(1.37,1.96)
            rock(m,x,y,-1.82,r,rng.uniform(.64,1.23),rng,'slate')
            rock(m,x+.38,y+.61,-1.74,.92,rng.uniform(.57,1.01),rng,'ash')
    for i in range(12):
        bank(m,-31+i*5.5,19+rng.random()*3,5.28,rng.uniform(3,7),rng)
    for i in range(230):
        x=rng.uniform(-21,21)
        y=rng.uniform(-21,14)
        m.face('teal' if i%11 else 'slate',[(x,y,-1.435),(x+rng.uniform(.28,2.17),y,-1.435),
                                             (x+.08,y+.052,-1.435)])
