"""GM only. Summer 42. Scenic mechanisms shown at rest, with no branch selected."""
from math import cos, sin, tau

from dawn import deck
from dusk import lamp, ring


def post(m, x, y, h, foot=0):
    m.box('timber',x,y,(foot+h)/2,.18,.18,h-foot)
    m.box('iron',x,y,foot+.19,.21,.21,.17)
    m.box('oak',x,y,h-.18,.22,.22,.09)


def awning(m, x, width, high, cloth):
    """Water gathers along a slack valance between two brass-capped poles."""
    for side in (-1,1):
        u=x+side*(width/2-.12)
        post(m,u,.49,high-.46)
        post(m,u,3.5,high)
        m.beam('oak',(u,.46,high-.52),(u,3.5,high-.09),.064)
        m.tube('brass',(u,.49,high-.47),(u,.49,high-.32),.088)
    m.box('timber',x,.45,high-.53,width,.15,.12)
    for i in range(12):
        a=x-width/2+i*width/12
        b=a+width/12
        shade=cloth if i%4 else 'linen'
        for j in range(5):
            def stitch(s, t):
                return s,.28+.68*t,high-.48+.1*t-.25*sin(t*tau/10)
            m.face(shade,[stitch(a,j),stitch(b,j),stitch(b,j+1),stitch(a,j+1)])
        m.face(shade,[stitch(b,0),stitch(a,0),((a+b)/2,.29,high-.74)])


def bench(m, x, y, w, h=1):
    for dx in (-w*.39,w*.39):
        for dy in (-.38,.38):
            m.box('timber',x+dx,y+dy,h/2,.11,.12,h)
        m.box('pine',x+dx,y,h-.21,.15,1,.12)
    for j in range(4):
        m.box('oak',x,y+(j-1.5)*.27,h-.065,w,.264,.13)


def stair(m, x, count, h, w):
    for i in range(count):
        y=.42+3.22*i/count
        top=h*(i+1)/count
        m.box('ash',x,y,top/2,w,3.2/count,top)
        m.box('stone',x,y,top,w+.06,3.22/count,.055)
    for side in (-1,1):
        u=x+side*(w/2-.09)
        for j in range(0,count,2):
            z=h*(j+1)/count
            post(m,u,.42+3.22*j/count,z+.92,z)
        m.beam('oak',(u,.42,.9+h/count),(u,3.64,.9+h+h/count),.073)


def tub(m,x,y,base,r,h,fill='ink'):
    for i in range(16):
        a=i*tau/16
        m.box('pine' if i%3 else 'oak',x+r*cos(a),y+r*sin(a),base+h/2,.061,.38*r,h,a)
    for z in (base+.08,base+h-.09):
        m.tube('iron',(x,y,z),(x,y,z+.054),r+.04,16)
    m.tube(fill,(x,y,base+h-.035),(x,y,base+h-.03),r-.02,16)


def ferry(m):
    awning(m,-2.88,3.95,3.3,'rust')
    bench(m,-2.85,1.22,3.44)
    for n in range(5):
        x=-4.1+n*.57
        m.tube('clay',(x,1.15,1),(x,1.15,1.05),.254)
        m.tube('rope',(x,1.15,1.05),(x,1.15,1.15),.19,9)
        if n<4:
            m.tube('brass',(x,1.15,1.15),(x,1.15,1.22),.105,7)
    lamp(m,-3.64,.62,2.74)
    stair(m,3.44,9,2.33,2.52)
    # Keep the high flight separate from the low, doubled chain.
    for x in (-.37,1.58):
        post(m,x,2.55,4.14)
    m.box('timber',.61,2.54,4,2.45,.29,.3)
    for i in range(14):
        m.beam('iron',(-.62+i*.165,2.47,4.19),(-.46+i*.165,2.47,4.19),.068 if i%2 else .04)
    deck(m,-.75,1.95,.91,3.78,1.13)
    for x in (-.58,1.79):
        post(m,x,1.16,1.56)
    m.beam('iron',(-.58,1.16,1.16),(-.42,.82,1.16),.062)
    m.beam('iron',(1.79,1.16,1.16),(1.58,.82,1.16),.062)
    for i in range(23):
        t=i/22
        if i:
            m.beam('iron',(-.42+2*(t-1/22),.82,1.16-.65*sin((t-1/22)*tau/2)),
                   (-.42+2*t,.82,1.16-.65*sin(t*tau/2)),.03)
        m.tube('iron',(-.42+2*t,.75,1.16-.65*sin(t*tau/2)),
               (-.42+2*t,.88,1.16-.65*sin(t*tau/2)),.092 if i%2 else .067,8)
    m.box('teal',.47,1.1,1.19,1.57,.34,.073)


def paste(m):
    m.box('clay',0,3.7,1.75,9.67,.37,3.5)
    for i in range(17):
        x=-4.67+i*.56
        h=1.04+i*.248
        m.box('oak',x,2.71,h,.59,2.21,.12)
        m.box('timber',x,1.69,h-.13,.54,.15,.24)
        if i%2==0:
            m.box('brass',x,1.57,h-.13,.069,.08,.071)
    m.beam('timber',(-4.72,1.91,.62),(4.53,1.91,4.73),.165)
    tub(m,-2.45,1.14,0,.92,.92,'teal')
    # Jointed papier-mache figure inverted in the soaking bath.
    m.tube('linen',(-2.4,1.14,.8),(-2.4,1.14,1.27),.32)
    for s in (-1,1):
        knee=(-2.4+s*.46,.91,1.56)
        m.beam('pine',(-2.4+s*.15,1.14,1.23),knee,.083)
        m.beam('pine',knee,(-2.4+s*.65,.85,1.22),.061)
        m.box('red',-2.4+s*.65,.76,1.21,.16,.25,.12)
    bench(m,2.12,1.14,4.41)
    tub(m,1.05,1.14,1,.43,.31,'water')
    m.box('oak',1.05,1.14,1.36,.59,.22,.095)
    post(m,1.96,1.37,2.55,1)
    m.beam('oak',(.92,1.14,2.2),(3.03,1.14,2.55),.052)
    m.tube('brass',(2.99,1.14,2.11),(2.99,1.14,2.53),.17)
    for i in range(7):
        m.beam('rope',(.92,1.14,2.2),(.69+i*.08,1.02,1.73),.011)
    m.box('rope',.93,1.02,1.72,.55,.27,.04)
    m.box('timber',3.18,2.34,3.37,2.12,.13,.14)
    for i in range(3):
        x=2.55+i*.63
        m.beam('rope',(x,2.34,3.38),(x,2.34,4.13+i*.26),.027)
        m.box('linen',x,2.26,2.79,.47,.03,1.18)
        for j in range(2+i):
            m.box('teal',x,2.235,2.36+j*.16,.24,.03,.04)


def yard(m):
    for x in (-4.38,4.38):
        for y in (1.56,3.5):
            post(m,x,y,5.45)
            m.beam('oak',(x,y,3.37),(x*.65,y,5.23),.115)
    for y in (1.56,3.5):
        m.box('timber',0,y,5.23,9.66,.31,.34)
    for x in (-2.45,2.1):
        ring(m,'iron',x,1.32,5.16,.38,.055)
        m.beam('rope',(x,1.33,5.22),(x,1.33,3.91),.041)
    m.box('linen',-.15,1.47,2.79,5.76,.115,2.28)
    for i in range(7):
        x=-2.83+i*.89
        m.box('teal',x,1.38,2.81,.14,.08,2.18)
        if i<6:
            m.box('timber',x+.45,1.36,3.12,.46,.084,.76)
            m.box('brass',x+.45,1.3,3.12,.033,.04,.73)
    for h in (1.66,3.88):
        m.box('oak',-.15,1.38,h,5.94,.26,.17)
    m.box('timber',-.83,1,1.78,1.21,1.14,.13)
    m.box('oak',-.83,.95,2.03,1.07,.88,.48)
    m.box('iron',-.83,.46,2.03,.24,.085,.073)
    # Empty cart and displaced chock.
    deck(m,-4.12,-.16,.81,2.75,.78)
    for x in (-3.37,-.93):
        m.tube('iron',(x,.22,.66),(x,2.88,.66),.095)
        ring(m,'timber',x,.45,.66,.597,.063)
        for i in range(9):
            t=tau*i/9
            m.beam('pine',(x,.45,.66),(x+.597*cos(t),.45,.66+.597*sin(t)),.034)
    m.box('oak',-2.58,.46,.08,.36,.28,.16)
    m.beam('rope',(2.1,1.3,5.12),(3.67,1.3,5.12),.05)
    m.beam('rope',(3.67,1.3,5.12),(3.67,1.3,1.57),.05)
    for i in range(4):
        m.box('slate',3.67,1.3,.88+i*.23,.86,.64,.22)
    for x in (3.35,3.99):
        m.box('iron',x,1.3,1.2,.07,.72,.96)


def house(m):
    m.box('lime',0,3.61,2.31,9.66,.46,4.62)
    for i in range(13):
        x=-4.44+i*.74
        m.box('stone' if i%3 else 'slate',x,3.31,.42,.73,.41,.84)
        m.box('oak',x,3.19,4.51,.29,1.33,.22)
        for j in range(4):
            y=2.47+j*.35
            z=4.59+j*.16
            m.face('clay' if (i+j)%4 else 'rust',[(x-.37,y,z),(x+.37,y,z),
                   (x+.37,y+.36,z+.17),(x-.37,y+.36,z+.17)])
    for x in (-4.56,-1.21,1.21,4.56):
        post(m,x,3.12,4.61)
    for h in (.87,3.05,4.28):
        m.box('timber',0,3.07,h,9.56,.27,.19)
    for i in range(8):
        x=-4.06+i*1.16
        for s in (-1,1):
            m.beam('red',(x,3,3.15),(x+s*.57,3,3.72),.067)
            m.beam('red',(x+s*.57,3,3.72),(x,3,4.2),.067)


def hatch(m):
    house(m)
    stair(m,0,9,2.18,1.95)
    m.box('ink',-2.88,3,1.98,2.94,.19,1.98)
    for x in (-3.61,-2.15):
        for i in range(5):
            m.box('teal' if i else 'pine',x+(i-2)*.28,2.83,2,.27,.16,1.83)
        for z in (1.36,2.66):
            m.box('iron',x,2.71,z,1.37,.09,.14)
        m.beam('oak',(x-.57,2.71,1.41),(x+.57,2.71,2.61),.071)
    bench(m,-2.81,2.32,3.56)
    for x in (1.51,4.28):
        post(m,x,.84,3.39)
    m.box('oak',2.89,.77,2.03,2.91,.19,1.95)
    for i in range(3):
        x=1.98+i*.91
        m.box('linen',x,.62,2.18,.74,.03,1.17-i*.14)
        m.tube('brass',(x,.56,2.62),(x,.63,2.62),.052)
    lamp(m,-4.34,2.77,3.18)


def vines(m,x,y):
    for dx in (-1.46,1.46):
        post(m,x+dx,y,2.17)
    for z in (.93,1.85):
        m.beam('rope',(x-1.46,y,z),(x+1.46,y,z),.027)
    for i in range(5):
        u=x-1.21+i*.6
        m.beam('bark',(u,y,.04),(u-.11,y,.93),.069)
        m.beam('bark',(u-.11,y,.93),(u+.12,y,1.89),.045)
        for j in range(5):
            dx=(-1)**j*.13
            z=.92+j*.22
            m.box('leaf' if (i+j)%3 else 'moss',u+dx,y,z,.39,.26,.16,j*.41)
        m.tube('ink',(u,y-.13,.62),(u,y-.13,.96),.096,6)


def relay(m):
    for x in (-4.24,-.91):
        for y in (1.25,3.4):
            post(m,x,y,3.39)
        for a,b in ((.11,2.6),(2.6,.11)):
            m.beam('oak',(x,1.25,a),(x,3.4,b),.071)
    for x,u in ((-4.24,-.91),(-.91,-4.24)):
        m.beam('oak',(x,3.4,.12),(u,3.4,2.61),.093)
    deck(m,-4.51,-.64,1,3.71,2.61)
    for y in (1.25,3.4):
        m.box('pine',-2.57,y,3.37,3.63,.14,.11)
    for x in (-3.78,-3.06):
        m.beam('oak',(x,.22,.03),(x,1,2.94),.061)
    for j in range(9):
        m.box('pine',-3.42,.29+j*.08,.29+j*.3,.69,.11,.08)
    post(m,-3.51,2.61,5.84,2.6)
    for i in range(10):
        a=-3.49+i*.28
        y=2.6+.27*sin(.8*i)
        v=2.6+.27*sin(.8*(i+1))
        m.face('linen' if i<5 else 'ink',[(a,y,4.36),(a+.28,v,4.36),(a+.28,v,5.57),(a,y,5.57)])
    vines(m,2.53,2.68)
    for i in range(4):
        x=.64+i*1.16
        tub(m,x,.91,0,.41,.54,'bark')
        m.beam('bark',(x,.91,.51),(x-.39,.91,1.97),.045)
        for j in range(4):
            m.box('leaf',x-.39+.14*(-1)**j,.91,1.67+j*.12,.36,.23,.13,j)


def train(m):
    m.box('water',0,2,.06,9.88,3.92,.12)
    m.box('clay',-4.31,2,.43,1.22,3.96,.86)
    post(m,-4.31,.61,2.95,.86)
    m.box('red',-4.31,.61,2.28,.24,.24,.29)
    for i in range(3):
        x=-2.25+2.78*i
        for j in range(7):
            u=x+(j-3)*.35
            m.tube('timber' if j%3 else 'pine',(u,.43,.29),(u,3.78,.29),.172)
        for y in (.8,3.14):
            m.box('oak',x,y,.52,2.45,.21,.15)
            for dx in (-.95,.95):
                m.box('rope',x+dx,y,.44,.09,.32,.4)
            if i:
                m.beam('rope',(x-1.83,y,.58),(x-.98,y,.58),.058)
        if i!=1:
            for dx in (-.97,.97):
                post(m,x+dx,3.14,2.68,.56)
                m.beam('oak',(x+dx,.8,.56),(x+dx,3.14,2.58),.07)
            for j in range(7):
                a=x-1.05+.3*j
                m.face('ash' if j%3 else 'ink',[(a,.8,.66),(a+.3,.8,.66),
                       (a+.3,3.14,2.68),(a,3.14,2.68)])
            m.box('timber',x,3.14,2.55,2.29,.17,.17)
    m.beam('rope',(-4.31,.61,1.17),(-3.17,.8,.57),.063)
    m.beam('pine',(-4.56,2.57,3.71),(.62,.77,.58),.077)
    m.beam('oak',(-4.53,2.57,.86),(-4.53,2.57,3.71),.113)
    m.beam('oak',(-4.53,2.57,2.57),(-3.32,2.12,3),.071)
    m.tube('iron',(.45,1.44,.47),(.73,1.44,.96),.29)
    ring(m,'iron',.7,1.44,.97,.29,.033)


def bargain(m):
    awning(m,-1.84,5.97,3.69,'teal')
    bench(m,-2,1.21,4.89)
    for i in range(3):
        x=-3.64+i*1.59
        for j in range(3):
            m.box('stone' if j%2 else 'slate',x,.97,1.065+j*.13,.34-j*.04,.26,.128,.21*j)
        for j in range(2):
            a=x+j*.42
            m.beam('pine',(a,2,.05),(a,2.64,1.61),.063)
            m.beam('pine',(a,2.64,1.61),(a+j*.33,3.28,3.17),.063)
        m.tube('brass',(x+.47,1,1),(x+.47,1,1.064+i*.04),.102)
    m.box('oak',-1.78,3.19,2.76,5.87,.19,.21)
    for x in (-4.67,1):
        m.beam('oak',(x,3.48,2.11),(x,3.19,2.76),.071)
    m.box('oak',2.81,.97,.46,2.72,1.31,.92)
    for j in range(5):
        m.box('pine',2.81,.97,.96+j*.08,2.78,1.31-j*.17,.079)
    for x in (1.72,2.81,3.9):
        m.box('iron',x,.97,.48,.15,1.39,.96)
        for j in range(5):
            m.box('iron',x,.97,.98+j*.08,.15,1.34-j*.17,.076)
        m.box('brass',x,.26,.82,.21,.06,.22)
    for side in (-1,1):
        for j in range(4):
            m.beam('oak',(2.38,2.91+side*(.38+j*.11),.16+j*.22),
                   (4.7,2.91,.56+j*.22),.13)
            m.beam('oak',(2.38,2.91+side*(.38+j*.11),.16+j*.22),
                   (.29,2.91,.56+j*.22),.13)
    m.box('timber',2.38,2.91,.07,3.4,.65,.14)


def practice(m):
    for s in (-1,1):
        x=s*3.12
        for dx in (-1,1):
            post(m,x+dx,2.79,2.5)
            m.beam('timber',(x+dx,.29,.14),(x+dx,2.8,2.46),.12)
            for i in range(5):
                y=.48+i*.46
                m.tube('brass',(x+dx,y,.25+i*.42),(x+dx,y,.55+i*.42),.061)
        for i in range(9):
            y=.29+i*.31
            z=.14+i*.29
            if s<0 or i%3==0:
                m.box('pine' if i%2 else 'oak',x,y,z,2.66,.28,.25)
        m.beam('iron',(x-1,2.71,.08),(x+1,2.71,2.49),.079)
    for x in (-1.41,1.41):
        post(m,x,2.54,3.62)
    m.box('ink',0,2.49,2.33,3,.17,2.47)
    for x in (-.68,.68):
        for z in (1.44,2.14):
            m.box('lime',x,2.37,z,1.01,.024,.043)
        for dx in (-.48,.48):
            m.box('lime',x+dx,2.37,1.79,.043,.024,.72)
    for i in range(16):
        t=tau*i/32
        u=t+tau/32
        m.beam('lime',(1.24*cos(t),2.37,2.17+1.21*sin(t)),
               (1.24*cos(u),2.37,2.17+1.21*sin(u)),.019)
    bench(m,0,.94,2.16)
    for i in range(4):
        ring(m,'rope',.49,.76+i*.085,1.42,.38,.041)
    m.tube('reed',(-.49,.91,1),(-.49,.91,1.24),.27)
    m.tube('reed',(-.49,.91,1.24),(-.49,.91,1.3),.4)
    m.box('linen',-.49,.91,1.32,.32,.32,.02,.23)


def sheds(m, rain):
    from noon import _sheds
    _sheds(m)
    if rain:
        for x in (-4.31,-.83,.83,4.31):
            lamp(m,x,1.16,2.77)
            for i in range(7):
                y=.64+i*.47
                u=x+(.38 if abs(x)>2 else -.38)*(1 if x>0 else -1)
                m.tube('water',(u,y,1.91+.15*(i%4)),(u,y,2.8),.017,5)
        post(m,-3.27,.39,4.49)
        m.box('pine',-2.71,.38,4.37,1.62,.15,.14)
        m.beam('oak',(-3.27,.39,3.66),(-2.57,.39,4.37),.07)
        m.beam('rope',(-2.2,.39,4.37),(-2.2,.39,3.32),.037)
        m.tube('iron',(-2.2,.39,2.94),(-2.2,.39,3.35),.31)
        ring(m,'brass',-2.2,.37,3.4,.23,.032)
    else:
        tub(m,-3.41,.71,0,.61,.94,'pine')
        for x in (.8,4.44):
            post(m,x,.34,2.36)
        m.beam('pine',(.8,.34,2.32),(4.44,.34,2.32),.061)
        for i in range(12):
            x=1.61+i*.16
            m.box('linen' if i%5 else 'red',x,.26,1.74,.162,.08,1.27+.09*sin(i))
        for j in range(3):
            m.tube('clay',(3.98,.41,.23*j),(3.98,.41,.23*j+.26),.32-j*.018)


def loft(m):
    for x in (-4.6,.21):
        for y in (.41,3.57):
            post(m,x,y,4.19)
            m.beam('oak',(x,y,3.09),(x+(.86 if x<0 else -.86),y,4.07),.092)
    for y in (.41,3.57):
        m.box('timber',-2.19,y,4.04,5.44,.21,.26)
    deck(m,-4.78,.44,.25,3.74,2.24)
    for i in range(4):
        x=-4.03+1.21*i
        for dx in (-.46,.46):
            m.box('oak',x+dx,2.02,2.48,.1,2.5,.41)
        for j in range(7):
            m.box('pine',x,1+j*.34,2.39,.93,.21,.073)
        m.beam('iron',(x,.41,4),(x,.41,3.38),.023)
        m.tube('iron',(x,.41,3.08),(x,.41,3.41),.23)
        tub(m,x,1.32,0,.5,1.04,'linen')
    vines(m,2.77,3.22)
    vines(m,2.77,.6)
    for i in range(4):
        m.box('reed',1.48+i*.84,1.87,.046,.78,1.84,.092)


def gate(m):
    house(m)
    stair(m,1.17,9,2.32,1.43)
    for x in (-4.43,-.45,2.12,4.54):
        post(m,x,.86,3.64)
    m.box('timber',-2.44,.86,3.54,4.58,.28,.24)
    for i in range(14):
        x=-4.27+i*.28
        m.box('oak' if i%4 else 'pine',x,.84,1.46,.268,.18,2.92)
        for z in (.42,2.36):
            m.box('iron',x,.7,z,.28,.08,.18)
            m.tube('brass',(x,.62,z),(x,.67,z),.044,7)
    for x in (-3.43,-1.51):
        m.beam('timber',(x-.79,.58,.51),(x+.79,.58,2.28),.076)
    m.box('timber',3.33,.86,3.54,2.86,.28,.24)
    m.box('slate',3.33,1.88,3.73,2.91,3.13,.16)
    lamp(m,4.24,.85,3.52)
    m.beam('rope',(-.31,.81,3.54),(-.31,.81,.92),.044)
    ring(m,'brass',-.31,.81,.77,.15,.03)
    bench(m,3.36,1.21,2.12,.91)
    m.tube('stone',(3.33,.71,1.53),(3.33,1.01,1.53),.62,24)
    ring(m,'iron',3.33,.71,1.53,.61,.041)
    m.tube('iron',(3.33,.48,1.53),(3.33,1.52,1.53),.087)
    m.beam('iron',(3.33,.48,1.53),(3.57,.48,1.32),.042)
    m.beam('timber',(3.57,.48,1.32),(3.41,.48,.22),.052)
    m.box('pine',3.41,.49,.19,.42,.64,.089)
    for j in range(18):
        if j not in (3,7,8):
            m.box('iron',2.49+.1*j,.61,.93,.066,.09,.15)


def build(scene,m):
    sets = {'B01':ferry, 'B02':paste, 'B03':yard, 'B04':hatch,
            'B05':relay, 'B06':train, 'B07':bargain, 'B08':practice,
            'B09':lambda m:sheds(m,False), 'B10':loft, 'B11':gate,
            'B12':lambda m:sheds(m,True)}
    sets[scene](m)
