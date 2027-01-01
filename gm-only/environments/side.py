"""Optional set pieces. Local metres, audience to the south, no walking surfaces."""
from math import cos, sin, tau


def rings(m, x, y, z, profile, mat='clay'):
    """Turn a vessel or a canopy, from foot to lip."""
    def ring(r, h):
        return [(x+r*cos(i*tau/16), y+r*sin(i*tau/16), z+h) for i in range(16)]
    for a, b in zip(profile, profile[1:]):
        m.join(mat, ring(*a), ring(*b))


def counter(m, x, y, w, h=1):
    for dx in (-w*.42, w*.42):
        for dy in (-.38, .38):
            m.box('timber', x+dx, y+dy, h/2, .14, .14, h)
        m.box('oak', x+dx, y, .35, .09, .8, .09)
    for i in range(-1, 2):
        m.box('oak', x, y+i*.33, h-.06, w, .32, .12)


def disc(m, x, y, z, r, mat='brass'):
    m.tube(mat, (x, y, z), (x, y-.11, z), r, 20)


def shade(m, cloth, height):
    for x in (-4, 4):
        for y, h in ((.64, height), (3.45, height+.88)):
            m.box('timber', x, y, h/2, .17, .17, h)
            m.beam('oak', (x, y, h-.9), (x*.79, y, h), .07)
        m.beam('timber', (x, .52, height), (x, 3.56, height+.88), .12)
    for y, h in ((.64, height), (3.45, height+.88)):
        m.box('oak', 0, y, h, 8.8, .16, .16)
    for i in range(-6, 7):
        x = i*.66
        mat = cloth if i % 3 else 'linen'
        m.join(mat, *[[(x+dx, y, h+dz) for dx, dz in ((-.33,0),(.33,0),(.33,-.05),(-.33,-.05))]
                      for y, h in ((.36,height+.06), (3.74,height+1.11))])
        m.join(mat, *[[(x-.33,y,height+.06), (x+.33,y,height+.06), (x,y,height-.34)]
                      for y in (.32,.37)])


def fruit(m, x, y, z, mat='ink'):
    for i in range(3):
        for j in range(3-i):
            m.tube(mat, (x+(j-1+i*.5)*.18, y, z+i*.14),
                   (x+(j-1+i*.5)*.18, y, z+i*.14+.15), .09, 8)


def market(m):
    shade(m, 'red', 3.34)
    counter(m, -.45, 1.64, 6.4)
    for i in range(-3, 3):
        m.box('pine', i, 1.55, 1.055, .84, .77, .11)
        for y in (1.35, 1.58, 1.81):
            fruit(m, i, y, 1.11, ('ink','red','reed')[i%3])
    for side in (-1, 1):
        x = side*2
        for k in (-1, 1):
            m.beam('clay', (x+k*.27,.63,2.56), (x+k*.62,.63,2.76), .155)
            m.beam('clay', (x+k*.62,.63,2.76), (x+k*.71,.63,3.03), .09)
            m.beam('rope', (x+k*.36,.63,2.57), (x+k*.36,.63,3.34), .025)
        disc(m, x, .81, 2.52, .42, 'oak')
    for i in range(6):
        rings(m, 3.19, 1, i*.17, [(.39,0),(.48,.165)], 'rope')


def dipping(m):
    m.tube('stone', (0,2,0), (0,2,.55), 1.88, 24)
    m.tube('water', (0,2,.55), (0,2,.58), 1.75, 24)
    for a in (-1, 1):
        for b in (-1, 1):
            x,y = 3.48*a, 2+1.46*b
            m.beam('bark',(x,y,.032),(x*.93,y,1.85),.24)
            m.beam('bark',(x*.93,y,1.85),(x*.54,y,2.62),.22)
            m.beam('oak',(x*.54,y,2.62),(x*.54,2,2.62),.14)
            m.beam('bark',(x*.93,y,1.85),(x*.96,y,3.59),.13)
            rings(m, x*.96, y, 3.3, [(.44,0),(.52,.62),(.08,1.05)], 'leaf')
            rings(m, a*1.38, 2+b*.83, 1.84, [(.23,0),(.68,.42)], 'brass')
            for dx in (-.36,.36):
                m.beam('rope',(a*1.38+dx,2+b*.83,2.16),(a*1.38+dx,2+b*.83,2.73),.029)
            for k in range(6):
                m.box('oak' if k%2 else 'pine', a*(.3+.44*k), 2+.87*b, 2.8,
                      .43, 1.58-.042*(k-2)**2, .14)
    m.tube('brass',(0,2,2.87),(0,2,2.98),.67,24)
    for i in range(12):
        t = i*tau/12
        m.box('brass',1.03*cos(t),2+1.03*sin(t),2.899,.56,.095,.055,t)


def shadow(m):
    for i in range(-8,9):
        x = i*.49
        h = 5.25-.22*abs(i)
        m.box('pine', x, 2.94, h/2, .48, .17, h)
    for a in (-1,1):
        m.beam('timber', (0,2.94,5.36),(a*4.6,2.94,3.29),.19)
        m.box('timber', a*4, 2.19, 1.95, .22, .22, 3.9)
        m.beam('oak',(a*4,2.2,1.83),(a*4,.55,.06),.088)
    m.box('timber',0,2.24,3.62,8.56,.22,.17)
    for i in range(16):
        x = -4+i*.5
        def fold(u):
            return [(u, 1.88+.12*cos(4*u)+dy, h)
                    for dy, h in ((0,.75+.13*u), (0,3.55), (.05,3.55), (.05,.75+.13*u))]
        m.join('linen',fold(x+.5),fold(x))
        m.beam('rope',(x,1.88+.12*cos(4*x),3.5),(x,2.24,3.71),.035)
    for i in range(4):
        m.box('pine',2.52,1,.085+i*.17,2.8,1,.17)
    for i in range(4):
        fruit(m,1.6+.58*i,1,.68,'reed')


def theatre(m):
    for i in range(-8,9):
        h = 4.08-i*.153
        x = .48*i
        m.box('leaf',x,2.98,h*.5,.47,.25,h)
        m.box('reed',x,2.98,h,.476,1.88,.21)
        m.box('oak',x,2.03,h-.11,.46,.11,.18)
    disc(m, -2.45, 2.78, 3.41, .85)
    for i in range(12):
        t = i*tau/12
        m.beam('linen',(-2.45+.95*cos(t),2.76,3.41+.95*sin(t)),
               (-2.45+1.25*cos(t),2.76,3.41+1.25*sin(t)),.042)
    for a in (-1,1):
        m.box('oak',a*.42,1,.35,.14,.17,.7)
        m.box('timber',a*.42,.86,.1,.28,.55,.2)
        m.beam('red',(a*3.88,1.38,2.32),(0,1.38,1.85),.052)
        m.box('timber',a*3.88,1.38,1.28,.18,.18,2.56)
    for i,h in enumerate((.86,1.27,1.69,2.51,2.11,2.88,2.29)):
        m.box('slate' if i%2 else 'stone',(i-3)*.32,1,(h+.55)/2,.317,.78,h-.55)


def kiln(m):
    for x, h in ((-2.35,5.43),(1.05,3.76)):
        rings(m,x,2.44,0,[(1.38,0),(1.42,1.83),(.61,2.85),(.49,h-.24),(.63,h)],'rust')
        for z in (.52,1.66,h-.4):
            m.tube('iron',(x,2.44,z),(x,2.44,z+.095),1.44 if z<2 else .578,20)
        m.box('ink',x,1.04,.58,1.08,.29,1.16)
        disc(m,x,1.18,1.13,.54,'ink')
        for i in range(9):
            t = i*tau/16
            m.beam('clay',(x+.53*cos(t),1,1.13+.53*sin(t)),(x+.82*cos(t),1,1.13+.82*sin(t)),.116)
        for i in range(-3,4):
            m.box('light',x+.122*i,.87,.25,.095,.07,.47-.06*abs(i))
    counter(m,3.53,1.4,2.33)
    for i in (-1,0,1):
        for j in range(2+i):
            rings(m,3.53+i*.73,1.4,1+j*.22,[(.14,0),(.34,.21),(.34,.25)],'teal' if i else 'linen')


def vine(m, x, y, h, mat='ink'):
    m.beam('bark',(x,y,.04),(x+.29,y,h*.66),.165)
    for i in range(-2,3):
        dx = x+i*.53
        z = h-.16*abs(i)
        m.beam('bark',(x+.29,y,h*.66),(dx,y,z),.092)
        rings(m,dx,y,z-.09,[(.32,0),(.58,.35),(.12,.79)],'moss' if i%2 else 'leaf')
        m.beam('reed',(dx,y,z+.14),(dx,y-.38,z-.26),.035)
        fruit(m,dx,y-.38,z-.63,mat)


def cave(m):
    for i in range(-6,7):
        h = 3.72+.59*cos(i*1.51)
        base = (2.65-.28*abs(i)) if abs(i)<3 else 0
        x = i*.712
        m.box('stone' if i%2 else 'ash',x,2.73,(base+h)*.5,.705,2+.38*cos(i),h-base)
        for j in range(3):
            m.box('lime',x,2.73,base+.15+j*.19,.715,2.07+.38*cos(i),.066)
    m.box('ink',0,3.84,1.5,3.6,.21,3)
    for i in (-1,1):
        for j in (-1,1):
            m.beam('oak',(i*3.25+j*.81,.49,.05),(i*3.25-j*.81,.49,2.43),.083)
        vine(m,i*3.18,1.09,2.39,'reed')
    for j in (-1,1):
        for k in range(3):
            m.box('water',.32*j,k*.34+.33,.033,.49,.33,.066,j*.19)


def kitchen(m):
    vine(m,-2.64,2.16,4.23)
    for i in range(7):
        for j in range(5):
            m.box('linen' if (i+j)%2 else 'teal',.36+i*.68,.47+j*.68,.062,.67,.67,.124)
    m.box('lime',2.35,3.66,1.67,4.83,.42,3.34)
    for i in range(10):
        m.box('clay',.24+i*.47,2.4,3.42,.463,2.92,.21)
    for x in (.24,4.46):
        m.box('timber',x,1.11,1.75,.19,.19,3.5)
    counter(m,2.4,2.35,3.74)
    rings(m,1.64,2.34,1,[(.38,0),(.48,.32),(.44,.53),(.47,.58)],'brass')
    for i in range(4):
        rings(m,2.47+i*.43,2.33,1,[(.14,0),(.19,.31),(.1,.39)],'teal')
    fruit(m,.98,.81,.125)


def school(m):
    for i in range(-8,9):
        x = i*.484
        h = 4.01+.55*cos(i*.45)
        m.box('leaf',x,2.85,h/2,.48,1.17,h)
        m.box('moss',x,2.82,h,.47,1.51,.6)
        m.box('stone',x,2.07,.17,.39,.64,.34)
        m.beam('brass',(x,1.55,.35),(x,1.22,.72),.024)
        disc(m,x,1.26,.75,.09)
    m.box('rust',3,2.65,2.7,.75,.72,5.4)
    m.box('clay',3,2.65,5.38,.92,.87,.22)
    for a in (-1,1):
        for b in (-1,1):
            m.box('oak',a*.43,1.59,1.7+b*.43,.113,1.55,.113)
        for i in range(6):
            m.box('teal' if i%2 else 'pine',a*(.084+i*.153),2.14,3.29,.15,.21,1.37)
    m.box('pine',0,2.08,1.7,1.06,.12,1.06)
    disc(m,0,2,3.29,.26)
    m.box('brass',0,1.84,3.29,.48,.104,.084)


def larder(m):
    for i in range(13):
        x = -4.17+i*.675
        m.box('timber',x,3.31,2.14,.67,.41,4.28)
        m.box('oak',x,3.24,4.33,.67,1.32,.15)
    m.box('teal',-2.88,3,1.45,2.34,.18,2.9)
    for i in range(3):
        counter(m,-2.88,2-i*.34,2.82,.61+i*.49)
    disc(m,-2.88,2.88,2.19,.21)
    for i in range(9):
        x, h = -1.22+.65*i, .49+.42*i
        counter(m,x,1.95,.64,h)
        rings(m,x,1.79,h,[(.13,0),(.26,.12)],'linen')
        m.box('brass',x,2.22,h+.03,.38,.061,.06,.3)
    for i in range(8):
        m.box('pine',1.55,3,2.77+i*.17,3.7,.35,.128)


def roots(m):
    for i in range(15):
        x = (i-7)*.47
        h = 2.97+.21*x
        m.box('leaf',x,2.26,h/2,.461,.62,h)
        m.box('reed',x,2.26,h,.462,1,.22)
    for a in (-1,1):
        for i in range(5):
            m.beam('bark',(a*(2.02+i*.53),.51,.23),(a*3.48,1.77,1.65),.218)
        m.beam('bark',(a*3.48,1.77,1.45),(a*3.6,1.88,4.41),.55)
        m.beam('bark',(a*3.6,1.88,4.11),(a*2.25,1.96,4.85),.33)
    m.box('stone',3.5,1.27,3.93,.27,.165,.93)
    for i in range(8):
        rings(m,3+.14*i,1.09,2.2+.29*sin(i),[(.04,0),(.16,.15),(.025,.22)],'red')
    m.box('oak',-.45,1.85,1.76,2.5,.22,1.44)
    m.box('slate',-.45,1.72,1.76,2.31,.061,1.25)
    for i in range(6):
        x = -1.38+i*.36
        m.beam('linen',(x,1.68,1.59),(x+.18,1.68,1.9+.09*sin(i)),.022)
        m.beam('linen',(x+.18,1.68,1.9+.09*sin(i)),(x+.26,1.68,1.77),.022)


def inn(m):
    m.box('lime',-.87,3.35,2.52,6.52,.82,5.04)
    for x in (-4,-1.92,.18,2.28):
        m.box('timber',x,1.11,2.57,.21,.21,5.14)
        m.beam('oak',(x,1.11,1.58),(x,2.33,2.51),.14)
    for z in (2.52,5.14):
        for i in range(13):
            m.box('pine' if z<3 else 'rust',-3.96+i*.52,2.12,z,.513,3.13,.19)
    for i in range(25):
        m.box('oak',-3.91+i*.25,1.1,3.05,.07,.09,.94)
    m.box('timber',-.85,1.1,3.53,6.43,.19,.16)
    for i in range(17):
        m.box('rust' if i%2 else 'red',-1.83+i*.25,1.88+.08*cos(i*2),1.17,.26,.14,2.31)
    m.box('oak',3.33,1.11,4.82,2.53,.24,.21)
    disc(m,3.76,1.12,4.52,.36,'iron')
    disc(m,3.76,1,4.52,.11)
    for i in (-1,1):
        m.beam('rope',(3.76+i*.34,.99,4.52),(3.76+i*.34,.99,.49),.029)
    m.box('oak',3.76,1.13,.43,1.74,1.06,.14)


def harvest(m):
    for i in (-1,1):
        vine(m,i*2.87,2.64,3.18)
        m.box('pine',i*1.48,1.63,1.42,.21,.21,2.84)
        for j in range(9):
            m.beam('bark',(i*1.49,1.64,.46+j*.24),(i*2.29,1.41+.16*j,.81+j*.24),.084)
    for i in range(14):
        rings(m,0,1.35,.37+i*.113,[(.821-.04*i,0),(.79-.04*i,.093)],'rope')
    for i in (-1,1):
        m.box('bark',i*.23,1.35,.21,.11,.12,.42)
    rings(m,0,1.35,1.83,[(.45,0),(.21,.27),(.35,.54),(.25,.78)],'pine')
    rings(m,0,1.35,1.65,[(.57,0),(.35,.49)],'red')
    rings(m,0,1.35,2.52,[(.61,0),(.24,.16),(.17,.36)],'reed')


def wash(m):
    for i in range(-4,5):
        m.box('slate',i,3.35,2.36+.4*sin(i),.99,1.2,4.72+.8*sin(i))
    m.box('lime',0,1.46,.38,5.3,2.52,.76)
    m.box('water',0,1.46,.77,4.92,2.23,.04)
    for i in range(32):
        t = tau*i/16
        x,y,z = 1.44*cos(t),1.62+.97*sin(t),.88+i*.123
        m.box('reed',x,y,z,.57,.37,.13,t+tau/4)
        m.beam('water',(x,y,z+.06),(x,y,z+.4),.046)
    for i in (-1,1):
        m.beam('linen',(3*i,1.98,.01),(3*i,1.98,4.3),.18)
        m.beam('linen',(3*i,1.98,4.27),(1.32*i,1.98,4.27),.18)


def skies(m):
    for x in (-4.25,4.25):
        m.box('timber',x,2.03,2.32,.18,.21,4.64)
    for y in (1,2.97):
        m.box('oak',0,y,4.56,8.83,.14,.14)
        for i in range(-2,3):
            x = i*1.68
            z = 2.06+.45*cos(i*2+y)
            m.beam('rope',(x,y,z),(x,y,4.56),.034)
            for j in range(3):
                rings(m,x,y,z+j*.48,[(.81,0),(.61,.38),(.09,.66)],'water' if j%2 else 'teal')
                disc(m,x,y-.65,z+j*.48+.2,.113,'linen')
    for x in (-4.25,4.25):
        m.box('oak',x,2.03,4.47,.18,2.38,.15)
    counter(m,0,1,2.44,.66)
    m.box('brass',0,1,.715,1.94,.87,.11)


def palms(m):
    for a in (-1,1):
        x = a*2.38
        rings(m,x,2.14,0,[(1.31,0),(.84,.74),(.89,1.17)],'slate')
        for j in range(11):
            m.box('reed' if j%2 else 'rope',x,2.14,1.23+j*.16,1.53+j*.13,.65,.153)
        for i in range(-1,3):
            dx = x+a*(i-.5)*.66
            h = 4.44+.52*cos(i)
            m.tube('reed',(dx,2.14,2.87),(dx,2.14,h),.276)
            m.tube('reed',(dx,2.14,h),(dx+.12*a,1.39,h+.46),.249)
            for j in range(5):
                z = 3.02+(h-3.02)*j/5
                m.tube('rope',(dx,2.14,z),(dx,2.14,z+.08),.29)
        m.beam('reed',(x-a,2.05,1.89),(x-a*1.89,1.25,2.94),.29)
        if a>0:
            m.box('brass',x-a*1.89,1.25,3,.59,.6,.58)
        else:
            disc(m,x-a*1.89,1.25,3,.38)
        disc(m,x,1.81,2.05,.68,'rust')
        for k in range(9):
            disc(m,x+.51*cos(k*tau/9),1.69,2.05+.51*sin(k*tau/9),.04)


def studio(m):
    shade(m,'teal',3.74)
    for i in (-1,0,1):
        x = 2.55*i
        for a in (-1,1):
            m.beam('oak',(x+.98*a,2.28,.04),(x,2.28,3.12),.086)
        m.beam('pine',(x,2.28,3.12),(x,3.6,.04),.084)
        m.box('oak',x,2.11,1.98,1.87,.24,2.13)
        m.box('linen',x,1.97,1.98,1.72,.05,1.98)
        disc(m,x+.16*i,1.94,2.27,.42,'ink')
        m.box('ink',x+.54*i,1.9,2.22,.24,.13,.17)
        m.box('teal',x,1.9,1.39,1.21,.12,.65)
    counter(m,0,.86,3.6,.8)
    for i in (-1,0,1):
        rings(m,i,.86,.8,[(.19,0),(.34,.26)],'lime')
        m.tube('water',(i,.86,1.06),(i,.86,1.09),.31)


SETS = dict(X01=market, X02=dipping, X03=shadow, A13=theatre, A14=kiln,
            B13=cave, B14=kitchen, Y01=school, Y02=larder, Y03=roots,
            C13=inn, C14=harvest, Z01=wash, Z02=skies, Z03=palms, Z04=studio)


def build(scene, m):
    SETS[scene](m)
