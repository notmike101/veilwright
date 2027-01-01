"""Afternoon backdrops. +Y into each blocked set. Working faces look out to -Y."""
from math import cos, sin, tau


def _post(m, x, y, height, base=0):
    m.box("timber", x, y, base + height / 2, .18, .18, height)
    m.box("iron", x, y, base + .22, .2, .2, .09)


def _mill(m):
    # A stepped roof of overlapping pan tiles. The treadle bay has no front wall.
    m.box("stone", 0, 2.18, .19, 9.3, 3.36, .38)
    m.box("lime", 0, 3.59, 1.87, 9.24, .34, 3.1)
    m.box("lime", 2.27, 2.32, 1.85, 4.66, 2.62, 3.04)
    for x in (-4.52, -.12, 4.52):
        _post(m, x, .65, 2.71)
        m.box("stone", x, .65, .29, .38, .38, .58)
        for direction in (-1, 1):
            if abs(x + direction) < 4.6:
                m.beam("oak", (x, .65, 1.81), (x + direction, .65, 2.58), .079)
    m.box("timber", 0, .65, 2.62, 9.43, .24, .25)
    for x in (-4.5, -3, -1.5, 0, 1.5, 3, 4.5):
        m.beam("oak", (x, .21, 2.57), (x, 3.72, 4.1), .106)
    for row in range(8):
        y = .11 + row * .43
        z = 2.73 + row * .19
        for j in range(24):
            x = -4.8 + j * .4
            tone = ("clay", "rust", "clay", "clay", "rust")[(row * 7 + j*j + j * row) % 5]
            m.face(tone, [(x, y, z), (x+.4, y, z), (x+.4, y+.56, z+.19), (x, y+.56, z+.19)])
            m.tube(tone, (x, y, z), (x, y+.56, z+.19), .047, 6)
    m.box("timber", 0, 3.64, 4.18, 9.72, .16, .19)
    m.box("stone", 3.68, 2.76, 4.05, .74, .78, 1.42)
    m.box("clay", 3.68, 2.76, 4.81, .91, .92, .18)
    # Two stones, drive spindle, wrapped wheel, pedal linkage.
    for z, tone in ((.36, "slate"), (.67, "stone")):
        m.tube(tone, (-2.47, 1.52, z), (-2.47, 1.52, z+.29), 1.03, 24)
    m.tube("oak", (-2.47, 1.52, .92), (-2.47, 1.52, 2.99), .102)
    for i in range(12):
        x, y = -2.47 + .92*cos(i*tau/12), 1.52 + .92*sin(i*tau/12)
        m.beam("oak", (-2.47, 1.52, 1.55), (x, y, 1.55), .042)
    for z in (1.49, 1.58):
        m.tube("rope", (-2.47, 1.52, z), (-2.47, 1.52, z+.055), .95, 24)
    m.beam("timber", (-2.47, .59, 1.53), (-.92, .32, .46), .05)
    m.box("oak", -.92, .32, .45, .56, .37, .11)
    m.box("timber", 2.28, .94, 1.76, 3.68, .23, 1.38)
    m.box("oak", 2.28, .56, 1.08, 3.96, .87, .16)
    for x in (.63, 3.93):
        _post(m, x, .36, 1.05)
    # Twenty-one anonymous tabs. The final double score has no return hook.
    for i in range(21):
        x = .58 + i * .17
        m.box("oak" if i < 12 else "linen", x, .79, 1.82, .14, .08, .8)
        m.tube("brass", (x, .73, 2.13), (x, .78, 2.13), .024, 8)
        for j in range(1 + (i >= 12)):
            m.box("ink", x, .743, 1.97 - .14*j, .10, .018, .037)
        if 12 <= i < 20:
            m.box("ink", x+.035, .743, 1.77, .03, .018, .1)


def _ledge(m, x, y, z, w, d, height, seed):
    # Split limestone beds with offset broken faces.
    corners = [(-.94,-.65),(-.49,-1),(.74,-.91),(1,-.47),(.88,.91),(-.78,.92)]
    lo = [(x+a*w/2, y+b*d/2, z) for a,b in corners]
    hi = [(x+a*w*.48, y+b*d*.48, z+height*(.89+.09*cos(i+seed))) for i,(a,b) in enumerate(corners)]
    for i in range(6):
        m.face("stone" if (i+seed) % 3 else "slate", [lo[i-1],lo[i],hi[i],hi[i-1]])
        m.face("moss" if (i+seed) % 5 == 0 else "stone", [hi[i-1],hi[i],(x,y,z+height)])
        m.face("slate", [lo[i],lo[i-1],(x,y,z)])


def _ferry(m):
    for i in range(8):
        m.box("stone" if i % 3 else "slate", -3.59, .37+i*.43, .135*(i+1), 2.55,.45,.27*(i+1))
    for i in range(4):
        _ledge(m, 1.16, 2.43, i*.79, 7.32-i*.37, 2.9, 1.02, i)
    _ledge(m, -1.42, 1.41, 0, 1.85, 2.44, 1.91, 1)
    _ledge(m, 3.63, 1.59, 0, 2.39, 2.85, 2.6, 2)
    _ledge(m, 1.03, 1.59, 1.58, 6.2, 2.85, .65, 3)
    m.box("slate", .81, .94, .28, 3.36, 1.31, .56)
    m.tube("clay", (.59,.65,.56), (.59,.65,.92), .29)
    m.tube("oak", (.59,.65,.92), (.59,.65,.98), .33)
    m.box("red", .59, .33, .84, .15, .04, .22)
    m.beam("rope", (2.65,.73,1.08), (1.56,.37,.58), .026)
    for i in range(3):
        m.tube("rope", (1.55+i*.07,.37,.58), (1.62+i*.07,.37,.58), .06)
    for x in (-2.16, -.23, 1.7, 3.63):
        _post(m, x, 2.04, 1.62, 2.94)
    for z in (3.8, 4.4):
        m.beam("oak", (-2.33,2.04,z), (3.84,2.04,z), .071)
    # A collapsible parasol waiting beside the queue.
    m.tube("oak", (-3.56,1.58,.9), (-3.56,1.58,3.86), .051)
    def rim(i):
        return (-3.56+1.31*cos(tau*i/12), 1.58+1.31*sin(tau*i/12), 3.27)
    for i in range(12):
        a,b = rim(i),rim(i+1)
        m.face(("teal","linen")[i%2], [a,b,(-3.56,1.58,3.8)])
        m.beam("oak", a, (-3.56,1.58,3.8), .019)
        m.face("teal",[b,a,((a[0]+b[0])/2,(a[1]+b[1])/2,3.09)])


def _sheds(m):
    m.box("water", 0, 2.33, .065, 9.84, 3.33, .13)
    for side in (-1,1):
        x = side*2.62
        door = x-side*.86
        for j in range(7):
            px=x+(j-3)*.55
            m.tube("timber",(px,.84,.27),(px,3.84,.27),.268)
        m.box("oak",x,2.25,.59,4.03,3.19,.15)
        for j in range(3):
            _post(m,x+(j-1)*1.81,1.29,2.32,.65)
        m.box("timber",x,3.57,1.72,3.78,.18,2.15)
        m.box("timber",x+side*1.79,2.45,1.72,.18,2.26,2.15)
        for j in range(9):
            m.box("teal" if j%4 else "oak",x+side*(.1+j*.19),1.32,1.72,.18,.14,2.14)
        m.box("linen",door,2.25,.82,1.23,1.96,.31)
        m.box("red" if side < 0 else "teal",door,1.73,.995,1.29,.87,.063)
        m.box("timber",x,1.21,2.77,3.96,.18,.22)
        for end in (-1,1):
            e=x+end*2.11
            for j in range(8):
                y=.56+j*.4
                m.face("slate" if j%3 else "timber",[(x,y,3.71),(e,y,2.81),(e,y+.41,2.81),(x,y+.41,3.71)][::end])
            m.beam("oak",(x,.55,3.71),(e,.55,2.81),.088)
        m.tube("oak",(x,.46,3.7),(x,3.87,3.7),.105)
        m.face("clay",[(x-2,1.28,2.83),(x+2,1.28,2.83),(x,1.28,3.69)])
        # Four two-handled frame saws per shed.
        for j in range(4):
            u=x+side*(.24+j*.41)
            for z in (1.41,2.49):
                m.box("oak",u,1.01,z,.38,.094,.074)
                m.tube("brass",(u-.14,.94,z),(u-.14,1,z),.031,6)
            m.box("iron",u-.14,1.01,1.96,.061,.05,1.08)
            m.box("oak",u+.12,1.01,1.96,.054,.05,1.08)
            m.beam("rope",(u,1.01,2.52),(u,1.13,2.83),.024)
        _ledge(m,side*.43,.47,0,.75,.82,.55,1)
        m.tube("iron",(side*.43,.47,.4),(side*.43,.47,.73),.092)
        m.beam("rope",(side*.43,.47,.65),(side*.84,1.29,1.21),.041)
    for i in (-1,1):
        m.beam("oak",(-1.76+i*.31,.09,.04),(-1.76+i*.31,.8,.72),.052)
    for i in range(3):
        m.box("oak",-1.76,.17+i*.22,.12+i*.21,.69,.09,.063)
        m.box("oak",1.76+(i-1)*.33,.49,.29,.32,.87,.58)


def _turn(m):
    # A return flight crossing behind a limestone nose. Hung iron below.
    for i in range(7):
        m.box("stone",4.55-i*.52,1.22,.121*(i+1),.54,1.86,.242*(i+1))
    m.box("slate",.37,2.04,.847,1.65,3.45,1.694)
    for i in range(8):
        h=1.694+.237*(i+1)
        m.box("stone",-.7-i*.525,2.94,h/2,.54,1.76,h)
    for j in range(3):
        _ledge(m,-.58,1.87,j*.96,3.08-j*.31,2.37,1.29,j)
    for x,z in ((-4.38,3.59),(-2.55,2.64),(-.67,1.93),(.71,1.69),(2.61,1.21),(4.54,.24)):
        _post(m,x,2.14,1,z-.03)
    for a,b in (((-4.38,2.14,4.41),(-.67,2.14,2.76)), ((.71,2.14,2.51),(4.54,2.14,1.06))):
        m.beam("rope",a,b,.057)
    m.box("timber",-3.29,1.06,1.02,3.17,1.41,.24)
    for x in (-4.61,-1.97):
        _post(m,x,1.62,2.99)
        _post(m,x,.59,1)
        m.beam("timber",(x,1.64,2.92),(x,.22,2.58),.074)
    m.box("oak",-3.29,1.53,2.43,3.09,.12,.28)
    m.face("red",[(-4.92,.14,2.66),(-1.66,.14,2.66),(-1.66,1.91,3.11),(-4.92,1.91,3.11)])
    for i in range(8):
        x=-4.55+i*.36
        m.beam("iron",(x,1.51,2.47),(x,1.21,2.43),.028)
        m.box("iron",x,1.29,1.96,.093,.029,.94)
        m.box("brass",x,1.24,2.29,.11,.035,.054)
        m.box("oak",x,.81,1.19,.26,.81,.085)


def build(scene, m):
    {"A05": _mill, "A06": _ferry, "A07": _sheds, "A08": _turn}[scene](m)
