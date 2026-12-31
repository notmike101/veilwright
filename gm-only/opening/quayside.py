"""GM only. The old rope walk, summer houses and low water outside the playable bank."""
from math import atan, hypot, sin
from random import Random

from props import _box, _cord, _loft, _rod


def _edge(side, gate):
    """Run the coping clockwise. A lowered sill and a rope mark each closed way out."""
    def at(u, d, h):
        return ((u,d,h), (d,-u,h), (-u,-d,h), (-d,u,h))[side]

    for i in range(-8, 8):
        x = (i+.5)*1.55
        h = .16 if i in (gate, gate+1) else .36 + .035*sin(i*31+side)
        # Clipped corners and a sloping lip leave a shadow line between stones.
        _loft("Coping","Flint", [[at(x+w*a,12.45+r*b,z) for a,b in
              ((-.89,-1),(.89,-1),(1,-.78),(1,.78),(.89,1),(-.89,1),(-1,.78),(-1,-.78))]
              for w,r,z in ((.774,.286,.02),(.774,.30,h-.042),(.734,.255,h))])
    for i in range(-4, 4):
        x = i*3.1
        top = 1.12 if 2*i in (gate,gate+2) else .93
        _rod("Pile","Walnut",at(x,12.4,0),at(x,12.4,top),.157,n=9)
        _rod("Binding","Hemp",at(x,12.4,top-.12),at(x,12.4,top-.04),.17,n=9)
        _rod("Head","Flat cut",at(x,12.4,top),at(x,12.4,top+.012),.136,n=9)
        sag = .095 if 2*i == gate else .245
        _cord("Stay","Hemp",[at(x+.775*j,12.4,.76-sag*j*(4-j)/4) for j in range(5)],.036,n=5)


def _house(x,y,h,paint):
    """A three-bay timber house with deep eaves, lapped shakes and a stone plinth."""
    _box("Footing","Flint", x,y,.32, 6.2,4.2,.56,0)
    _box("Oat lime","Flax", x,y,(h+.6)/2, 6,4,h-.6,0)
    _box("Stack","Flint",x+1.9,y+.65,h+.65,.56,.54,2.07,0)
    _box("Pot","Soot",x+1.9,y+.65,h+1.72,.68,.66,.14,0)
    _box("Cornice","Walnut",x,y-2.075,h-.16,6.14,.23,.19,0)
    for i in range(7):
        _box("Awning",paint if i%2 else "Flax",x+(i-3)*.45,y-2.63,2.5,.449,1.21,.065,0).rotation_euler.x=.22
        _box("Fringe",paint if i%2 else "Flax",x+(i-3)*.45,y-3.20,2.28,.44,.06,.19,0)
    for side in (-1,1):
        _rod("Stave","Walnut",(x+side*1.48,y-3.17,.07),(x+side*1.48,y-3.17,2.48),.06,n=6)
    pitch = .57
    _loft("Gable","Walnut",[[(u,y+v,h-pitch*abs(v)+pitch*2) for v in (-2,2,0)]
                             for u in (x-3,x+3)])
    for i in range(4):
        u = x-3+2*i
        _box("Stud","Soot",u,y-2,h/2+.25,.16,.28,h-.48,0)
        if i==3:
            continue
        door = i == 1
        sill = .54 if door else 1.29
        _box("Reveal","Soot",u+1,y-2.03,sill+.5,.99,.14,1.04 if not door else 1.8,0)
        if door:
            for j in range(3):
                _box("Step","Flint",u+1,y-2.26-.38*j,.29-.086*j,1.4,.39,.50-.172*j,0)
            _box("Leaf",paint,u+1,y-2.125,1.35,.84,.08,1.66,0)
            _box("Latch","Brass",u+1.27,y-2.18,1.29,.29,.07,.085,0)
        else:
            _box("Sill","Oak",u+1,y-2.21,sill,1.44,.49,.12,0)
            for s in (-1,1):
                _box("Shutter",paint,u+1+.58*s,y-2.13,sill+.56,.36,.1,1.03,0)
                _box("Paper","Hemp",u+1+.18*s,y-2.115,sill+.57,.31,.066,.79,0)
    for s in (-1,1):
        for j in range(5):
            d = 2.43-.54*j
            shake = _box("Split shakes",("Walnut","Flat cut","Walnut","Soot","Walnut")[j],
                         x,y+s*d,h+.14+pitch*(2-d),6.92,.62*hypot(1,pitch),.126,0)
            shake.rotation_euler.x = -s*atan(pitch)
            shake.location.z += .024*j
        _box("Barge board","Oak",x+s*3.4,y,h+1.48,.15,.35,.39,0)
    _rod("Ridge","Flat cut",(x-3.55,y,h+1.4),(x+3.55,y,h+1.4),.145,n=8)


def _river(rng):
    # The atlas supplies deep, broken colour. Short streaks run west with the Olt.
    _box("Olt","Felt",0,-17,.034,43,9,.068,0)
    for _ in range(60):
        x,y = rng.uniform(-19.9,19.9),rng.uniform(-21.3,-12.8)
        w = rng.uniform(.12,.71)
        for j in range(rng.randint(1,3)):
            _box("Wake","Peacock" if j==0 else "Tin",x-.29*j,y-.079*j,.068+j*.001,
                 w,.055/(1+j),.012,0)
            w *= .65
    for j in range(11):
        _box("Jetty", "Oak" if j%3 else "Walnut", -1.55,-12.86-.31*j,.115,2.96,.3,.128,0)
    for x in (-2.87,-.23):
        _box("Tie","Soot",x,-14.4,.088,.22,3.6,.17,0)
        for y in (-14.13,-15.89):
            _rod("Pile","Walnut",(x,y,0),(x,y,.53),.113,n=9)
            _rod("Binding","Hemp",(x,y,.37),(x,y,.47),.127,n=9)
    hull = []
    for i in range(-6,7):
        t = i/6
        x,y = -2.8+3.6*t,-17.2+.25*t
        width,h = .65-.58*t*t,.44+.29*t**4
        hull.append([(x,y+width*a,h+b) for a,b in
                     ((-1,0),(-.66,-.42),(.66,-.42),(1,0),(.87,0),(.53,-.3),(-.53,-.3),(-.87,0))])
    _loft("Hollowed poplar","Walnut",hull)
    for i in (0,3):
        _cord("Gunwale","Oxide",[row[i] for row in hull],.041,n=6)
    for i in (3,6,9):
        _rod("Seat","Oak",hull[i][0],hull[i][3],.096,n=6)
    _cord("Painter","Hemp",[(-2.87,-15.89,.44),(-4,-16.35,.13),hull[1][3]],.024,n=5)


def _screens(rng):
    # Layer the bank above the yards. Exposed timber booms break the low-water edge.
    for s in (-1,1):
        for i in range(8):
            y = -10.5+3*i
            h = rng.uniform(1.65,2.48)
            _box("Earthwork","Flint",s*20.93,y,h/2,1.14,3,h,0)
            for j in range(3):
                _box("Deadman","Walnut",s*20.29,y-1+j,h*.51,.24,.17,h*1.02,0)
            _box("Ribband","Oak",s*20.14,y,h-.28,.11,3,.16,0)
        for i in range(5):
            x = s*(4.8+i*3.9)
            y = -20.9+.19*i
            h = rng.uniform(.86,1.76)
            _rod("Boom pile","Soot",(x,y,0),(x,y,h),.18,n=8)
            _rod("Lashing","Hemp",(x,y,h-.24),(x,y,h-.11),.207,n=8)
            if i:
                _rod("Boom","Walnut",(x,y,.22),(x-s*3.9,y-.19,.22),.18,n=8)
                _cord("Tether","Hemp",[(x,y,.83),(x-s*1.9,y-.1,.48),
                                        (x-s*3.9,y-.19,.83)],.04,n=5)


def _horizon(rng):
    # Beyond the walk mesh. Keep at least 19.85 m of scenery beyond each rope.
    _box("Channel","Felt",0,-26.75,.031,64,10.5,.062,0)
    _box("Far bank","Flint",0,26.75,.033,64,10.5,.066,0)
    for side in (-1,1):
        _box("Ridge","Flint",side*26.75,0,.032,10.5,43,.064,0)
    for i in range(46):
        a,b = rng.uniform(-28,28), rng.uniform(22,30)
        x,y = ((a,b),(b,a),(-b,a))[i%3]
        if y < -20:
            continue
        h = rng.uniform(2.7,5.6)
        _rod("Stem","Walnut",(x,y,.03),(x,y,h*.65),.14,n=6)
        for j in range(2):
            base = h*(.25+j*.26)
            width = rng.uniform(.63,1.24)
            _loft("Crowns","Peacock" if j else "Felt",
                  [[(x+u*w,y+v*w,z) for u,v in ((1,0),(.5,.83),(-.51,.8),(-1,.1),(-.4,-.87),(.43,-.77))]
                   for w,z in ((width*.56,base),(width,base+.48),(.11,base+.46*h))])


def build():
    """Add only visual meshes, in the deck's east, north, up coordinates."""
    rng = Random(932)
    _box("Terrace","Flint",0,16.825,.038,43,9.35,.076,0)
    _box("Quay","Flint",0,-12.325,.045,43,.35,.09,0)
    for s in (-1,1):
        _box("Bank","Flint",s*16.825,0,.041,9.35,24.30,.082,0)
    for side, gate in enumerate((0,-4,0,0)):
        _edge(side,gate)
    _river(rng)
    _screens(rng)
    _horizon(rng)
    for row in ((-15,16.4,2.86,"Oxide"),(-5,17.6,3.37,"Peacock"),
                (6.9,16.7,2.93,"Blue"),(16.5,18.4,3.56,"Peacock")):
        _house(*row)
    # West drying lines, east timber yard. Both keep a clear lane beyond the rope.
    for y in (-10,-4,3,9):
        for x in (-19,-15):
            _rod("Prop","Walnut",(x,y,.05),(x,y,2.42),.1,n=7)
        _cord("Wash line","Hemp",[(-19+i,y,2.28-.07*i*(4-i)) for i in range(5)],.031,n=5)
        for i,paint in enumerate(("Flax","Peacock","Oxide","Hemp")):
            drop = rng.uniform(.63,1.31)
            def cloth(t):
                d = y+.23*t*t
                return [(-19+u,d+v,2.28-.07*k*(4-k)-drop*t)
                        for u,v,k in ((i+.07,-.04,i),(i+.93,-.04,i+1),
                                      (i+.93,.04,i+1),(i+.07,.04,i))]
            _loft("Drying cloth",paint,[cloth(t) for t in (1,.45,0)])
    for u,v,n in ((15,-7,3),(18.7,-5,5),(15.3,.9,4),(17.5,8.5,5)):
        for j in range(n):
            for i in range(n-j):
                x = u+.46*(i-(n-1-j)/2)
                z = .30+.399*j
                a,b = v-rng.uniform(2,2.6),v+rng.uniform(2,2.6)
                _rod("Spar","Walnut",(x,a,z),(x,b,z),.23,n=8)
                _rod("Saw cut","Oak",(x,a-.012,z),(x,a,z),.196,n=8)
