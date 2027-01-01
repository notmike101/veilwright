"""Third day elevations. River left is downstream. All moving gear shown at rest."""
from math import cos, sin, tau

from dawn import deck, post
from dusk import lamp, ring


def platform(m):
    m.box("slate", 0, 2, .14, 9.4, 3.5, .28)
    deck(m, -4.8, 4.8, .15, 3.85, .6)


def bench(m, x, y, bottom, top, width):
    for i in (-1, 0, 1):
        m.box("oak", x, y+i*.29, top-.055, width, .28, .11)
    for side in (-1, 1):
        a = x + side*(width/2-.16)
        m.box("timber", a, y, (top+bottom)/2, .16, .75, top-bottom)
        m.beam("oak", (a, y, bottom+.1), (a-side*.46, y, top-.12), .075)


def flood(m, z):
    m.box("water", 0, 2, z/2, 9.9, 3.96, z)
    for i in range(28):
        m.box("lime" if i % 8 == 0 else "teal", 3.95*sin(i*7), .16+i*.118,
              z, .42 + i%5*.21, .038, .018, .08*cos(i))


def basket(m, x, y, z):
    for i in range(8):
        m.tube("reed" if i%2 else "rope", (x, y, z+.055*i),
               (x, y, z+.055*i+.054), .32+i*.017)
    for i in range(12):
        a = tau*i/12
        m.beam("oak", (x+.32*cos(a), y+.32*sin(a), z),
               (x+.44*cos(a), y+.44*sin(a), z+.44), .022)
    m.tube("timber", (x, y, z+.44), (x, y, z+.445), .38)


def coat(m, x, y, z, colour):
    # Sleeves hang open so the underarm repairs can be seen against the lining.
    m.box("timber", x, y, z, 1.96, .1, .09)
    for s in (-1, 1):
        m.beam(colour, (x+s*.32, y, z-.14), (x+s*.84, y, z-.92), .21)
        m.beam("rust", (x+s*.45, y-.15, z-.39), (x+s*.57, y-.15, z-.57), .105)
        m.box("brass", x+s*.31, y, z+.05, .05, .17, .17)
        for i in range(5):
            h = 1.86+.07*cos(i*4+s)
            m.box(colour, x+s*(.047+i*.095), y+.045*sin(i*2), z-h/2, .102, .21, h)
        m.beam("ash", (x+s*.3, y-.15, z), (x, y-.16, z-.53), .056)
    for i in range(6):
        m.tube("brass", (x, y, z-.56-i*.18), (x, y-.19, z-.56-i*.18), .039)


def ferry(m):
    flood(m, .31)
    for i in range(10):
        h = .24+i*.224
        for j in range(3):
            m.box(("slate", "stone", "lime")[(i+j)%3], -4.1+1.55*j, .24+.37*i,
                  h/2, 1.54, .37, h)
        m.box("moss" if i<4 else "gravel", -2.55, .069+.37*i, h-.048, 4.58, .055, .08)
    # The fault in the ferry bluff recurs above the rising waterline.
    for i in range(8):
        x = .17+i*.583
        h = 3.65-.19*i+.36*cos(i*1.7)
        m.tube("stone" if i%3 else "lime", (x, 3.52, 0), (x, 3.52, h), .42, 6)
        m.box("moss", x, 3.48, h, .54, .48, .078)
    m.tube("clay", (-2, 1, .69), (-2, 1, 1.01), .29)
    m.tube("rust", (-2, 1, .69), (-2, 1, .74), .32)
    for x in (-4.46, .2):
        post(m, x, .63, 2.42)
        for i in range(6):
            m.box("rope", x, .63, 1.5+i*.055, .39, .39, .046)
    # Six-sided punt, open over the thwart seats.
    rim = [(.46, 1.9), (1.38, 1.07), (3.91, 1.07), (4.88, 1.9),
           (3.91, 2.73), (1.38, 2.73)]
    m.join("timber", *[[(x, y, h) for x, y in rim] for h in (.21, .43)])
    for a, b in zip(rim, rim[1:]+rim[:1]):
        for i in range(4):
            h = .49+i*.13
            m.beam("teal" if i==2 else "oak", (*a, h), (*b, h), .077)
    for x in (1.55, 2.82, 3.74):
        m.box("oak", x, 1.9, .79, .36, 1.65, .12)
    m.beam("rope", (.2, .63, 1.66), (.49, 1.9, .9), .05)
    m.beam("oak", (1.2, .5, .97), (4.17, 3.27, 1.08), .064)
    m.box("timber", 1.2, .5, .97, .68, .25, .08, .75)


def lookout(m):
    platform(m)
    for x in (-4.2, 4.2):
        post(m, x, 3, 5.44)

    def line(x):
        return 4.3+.05*x*x

    for i in range(-10, 10):
        x = .42*i
        m.beam("rope", (x, 3, line(x)), (x+.42, 3, line(x+.42)), .034)
    for x in (-2.4, -.73):
        for i in range(7):
            h = 1.57+.15*sin(i)
            a = x+i*.1
            m.beam("linen", (a, 3, line(a)), (a-.38, 2.68+.06*sin(i*3), line(a)-h), .082)
        m.box("oak", x+.23, 3, line(x+.23), .08, .23, .29)
    post(m, 2.55, 1.58, 4.82)
    for i in range(8):
        m.box("ink", 2.55, 1.34, 2.72+i*.23, 2.23, .16, .224)
    for x in (1.55, 3.55):
        m.box("oak", x, 1.21, 3.54, .09, .12, 2.08)
    bench(m, -1.72, 1.12, .6, 1.47, 3.8)
    for y in (1, 1.28):
        m.tube("bark", (-3.25, y, 1.66), (-1.38, y, 1.66), .184)
    m.beam("oak", (-1.2, .86, 1.53), (-.3, 1.31, 1.53), .05)
    m.box("timber", -.44, 1.26, 1.58, .21, .49, .22, .46)


def hoist(m):
    platform(m)
    for y in (1.47, 3.25):
        for s in (-1, 1):
            m.beam("timber", (s*2.2, y, .61), (0, y, 5.53), .17)
            m.beam("iron", (s*1.6, y, 1.98), (0, y, 4.43), .064)
        m.box("oak", 0, y, 4.32, 1.87, .19, .21)
    m.beam("oak", (0, 1.02, 5.43), (0, 3.63, 5.43), .21)
    m.beam("iron", (0, 1.97, 5.43), (0, 1.97, 5.24), .073)
    ring(m, "brass", 0, 1.97, 4.98, .36, .076)
    m.box("stone", 0, 1.97, 2.85, 1.57, 1.17, 1.01)
    for x in (-.54, .54):
        m.beam("rope", (x, 1.97, 3.4), (0, 1.97, 4.63), .061)
        for z in (2.35, 3.36):
            m.box("iron", x, 1.97, z, .14, 1.31, .088)
        m.box("iron", x, 1.36, 2.85, .14, .09, 1.06)
        m.beam("oak", (x, .26, .74), (x, 3.45, 2.27), .14)
        m.box("timber", x, 3.37, 1.41, .21, .23, 1.64)
    for i in range(13):
        m.box("oak", 0, .31+i*.24, .84+i*.115, 1.76, .21, .14)
    bench(m, -3.32, 1.15, .6, 1.39, 2.22)
    basket(m, -3.4, 1.15, 1.39)
    for i in range(3):
        m.box("linen", -3.4+i*.18, .84, 1.4, .143, .51, .013, .24*i)
        m.tube("clay", (-3.63+i*.22, 1.15, 1.82), (-3.63+i*.22, 1.15, 2), .116)
    post(m, 3.56, 2.32, 3.32)
    m.box("oak", 3.56, 2.11, 2.95, 2.17, .18, .19)
    for x in (2.96, 4.16):
        ring(m, "rope", x, 1.98, 2.43, .51, .074)


def model(m):
    platform(m)
    for x in (-3.9, 3.9):
        post(m, x, 3.34, 3.86)
        m.box("oak", x, 3.12, 3.56, .19, .68, .12)
        lamp(m, x, 3, 3.56)
    for i in range(5):
        h = 1.68+i*.44
        m.beam("pine", (-4.44, 3.13, h), (4.48-i*.39, 3.13, h+.17), .088)
        m.box("red" if i%2 else "linen", -4, 3.13, h, .16, .22, .21)
    bench(m, 0, 1.53, .6, 1.5, 7.2)
    m.box("teal", 0, 1.53, 1.54, 6.96, 1.61, .08)
    for i in range(31):
        m.box("water" if i%4 else "teal", (i-15)*.22, .75+.037*cos(i), 1.22, .22, .083, .68+.09*sin(i))
    for x in (-2.1, 0, 2.1):
        for i in range(6):
            y = 1.03+i*.19
            m.beam("oak", (x-.85, y, 1.69), (x+.85, y, 1.69), .092)
        for dx in (-.63, .63):
            m.box("rope", x+dx, 1.5, 1.77, .093, 1.2, .077)
        m.beam("timber", (x-.43, .68, 1.84), (x+.45, 2.22, 1.85), .048)


def sheds(m):
    flood(m, 1.18)
    for s, paint in ((-1, "red"), (1, "teal")):
        x = s*2.62
        for dx in (-1.7, 1.7):
            post(m, x+dx, 1.44, 3.53)
            post(m, x+dx, 3.57, 3.53)
        m.box("timber", x, 3.57, 3.39, 3.87, .17, .16)
        m.box("timber", x, 3.57, 3.84, .17, .17, 1.03)
        for i in range(17):
            a = x + (i-8)*.22
            h = 3.48+.98*(1-abs(i-8)/9)
            m.box("ash" if i%3 else "pine", a, 1.68, h/2, .213, .17, h)
            for y in (.99, 2.34):
                m.beam("teal" if i%5 else "slate", (a, y, h), (a, y+1.41, h), .143)
        for dx in (-2, 2):
            m.beam("timber", (x+dx, .98, 3.43), (x, .98, 4.5), .12)
        for i in range(6):
            m.box(paint, s*(1.29+i*.19), 1.47, 2.21, .182, .12, 1.99)
        for h in (1.63, 2.82):
            m.box("timber", s*1.76, 1.38, h, 1.23, .1, .136)
        m.box("ink", s*3.39, 1.55, 2.62, .83, .11, .81)
        for i in range(4):
            m.box("iron", s*(3.1+i*.19), 1.43, 2.62, .04, .11, .92)
        m.beam("rope", (s*4.32, 1.44, 3.2), (s*.41, .38, 1.22), .036)


def brush(m):
    flood(m, .43)
    m.tube("stone", (-2.9, 2, 0), (-2.9, 2, .64), 1.68)
    m.beam("bark", (-3.35, 2, .5), (-2.59, 1.93, 2.92), .39)
    for i in range(10):
        a = tau*i/10
        x, y, h = -2.59+1.68*cos(a), 2+1.42*sin(a), 4.13+.79*sin(3*a)
        m.beam("bark", (-2.59, 1.93, 2.67), (x, y, h), .134)
        for j in range(4):
            t = x+.09*j
            m.beam("leaf" if j%3 else "reed", (x, y, h),
                   (t-.54, y+.07*j, h-1.23-.74*sin(i+j)), .086)
    prev = None
    for i in range(18):
        x = -.6+i*.306
        y = 1.24+.025*(i-9)**2
        m.beam("bark", (x, y, .12), (x, y, 1.65+.21*sin(i)), .064)
        if prev:
            for j in range(6):
                z = .56+.15*j
                m.beam("pine" if j%2 else "reed", (*prev, z), (x, y, z), .063)
        prev = x, y
    for i in range(4):
        m.beam("pine", (.24, 1.65+i*.31, .61), (3.3, 1.84+i*.31, .61), .15)
    m.tube("oak", (2.32, .59, .28), (2.32, .59, .82), .32)
    ring(m, "iron", 2.32, .59, .8, .31, .032)
    m.tube("water", (2.32, .59, .82), (2.32, .59, .84), .28)


def shelter(m):
    platform(m)
    for i in range(-13, 14):
        h = 2.77 if abs(i)<4 else 4.72-.064*abs(i)
        m.box("gravel" if i%3 else "lime", i*.34, 3.39, h/2, .333, .29, h)
    for x in (-4.42, -1.21, 1.21, 4.42):
        post(m, x, 3.18, 4.73-.14*abs(x))
    m.box("light", 0, 3.49, 3.62, 2.36, .12, 1.8)
    for i in range(-3, 4):
        m.box("timber", .28*i, 3.31, 3.61, .055, .18, 1.91)
    for s in (-1, 1):
        m.beam("timber", (s*4.72, 3, 3.84), (0, 3, 4.82), .184)
        lamp(m, s*3.74, 2.97, 4.05)
    m.box("oak", 0, 3.18, 2.72, 2.8, .66, .14)
    m.box("iron", .83, 2.86, 2.37, .128, .09, .75)
    bench(m, 0, 2.53, .6, 1.16, 3.87)
    for z in (1.38, 1.78, 1.89):
        m.beam("water", (.83, 2.81, z), (.83, 2.81, z+.065), .03)
    for i in range(9):
        m.box("linen", -1.35+i*.12, 2.4, 1.24+.04*cos(i), .12, .89, .12)
        m.box("linen", -1.35+i*.12, 2, 1.05, .12, .11, .42+.17*sin(i))
    bench(m, 3.25, 1.21, .6, 1.53, 2.22)
    for x in (2.62, 3.23, 3.84):
        m.tube("clay", (x, 1.21, 1.53), (x, 1.21, 1.78), .249)
        m.tube("light", (x, 1.21, 1.78), (x, 1.21, 1.79), .211)


def walk(m):
    flood(m, .72)
    deck(m, -4.72, 4.72, 1.22, 3.84, 1.8)
    for x in (-4.35, 0, 4.35):
        post(m, x, 3.52, 3.32)
        post(m, x, 1.45, 2.16)
        m.beam("timber", (x, 1.45, .62), (x, 3.49, 1.71), .133)
    m.box("pine", 0, 3.52, 3.11, 9.42, .19, .18)
    for i in range(5):
        x = -4+i*.46
        m.beam("oak", (x, 1.47, 1.8), (x+1.24, 3.55, 5.41-.26*i), .062)
        m.beam("iron", (x, 1.47, 1.8), (x+.073, 1.59, 2.01), .077)
    for i in range(9):
        m.box("red", -.54+i*.084, 3.36+.046*sin(i*2), 2.63, .088, .09, 1.13+.22*cos(i))
    for x in (1.2, 2.5, 3.8):
        ring(m, "rope", x, 3.33, 2.61, .48, .059)
        m.box("teal", x, 1.79, 1.95, 1.1, .77, .31)
        for dx in (-.32, .32):
            m.box("rope", x+dx, 1.79, 1.97, .063, .8, .33)


def tailor(m):
    platform(m)
    for x in (-3, -.22):
        post(m, x, 2.57, 3.67)
        m.beam("oak", (x, 2.57, 2.7), (x, 1.87, 3.48), .084)
    m.box("oak", -1.61, 1.95, 3.48, 3.19, .17, .147)
    coat(m, -1.61, 1.94, 3.48, "ink")
    m.box("slate", -1.34, 1.78, 2.29, .29, .08, .36)
    bench(m, 2, 1.44, .6, 1.59, 4.23)
    for i, colour in enumerate(("rust", "teal", "ink", "linen")):
        x = .38+i*.47
        m.tube("oak", (x, 1.46, 1.59), (x, 1.46, 2.17), .065)
        for j in range(7):
            z = 1.61+j*.06
            m.tube(colour, (x, 1.46, z), (x, 1.46, z+.057), .176)
    for i in range(8):
        m.box("red" if i%2 else "rust", 3.08+i*.11, 1.37, 1.68, .114, .98, .16)
        m.box("red", 3.08+i*.11, .89, 1.32, .114, .12, .72+.07*cos(i))


def claims(m):
    platform(m)
    for s in (-1, 1):
        for i in range(7):
            for j in range(3):
                x = s*(2.42+j*.91+.16*(i%2))
                m.box("clay" if (i+j)%3 else "rust", x, 3, .18+i*.36, .901, 1.19, .352)
        lamp(m, s*3.52, 2.43, 2.34)
    for i in range(21):
        def vertex(a, r, y):
            return r*cos(a), y, 2.52+r*sin(a)
        a, b = i*tau/42, (i+.977)*tau/42
        m.join("lime" if i==10 else "clay",
               *[[vertex(t, r, y) for t, r in ((a, 2), (b, 2), (b, 2.78), (a, 2.78))]
                 for y in (2.4, 3.6)])
    bench(m, 0, 1.14, .6, 1.54, 5.2)
    m.beam("brass", (0, 1.15, 1.54), (0, 1.15, 3.14), .072)
    m.beam("iron", (-1, 1.15, 3), (1, 1.15, 3), .061)
    for s in (-1, 1):
        m.tube("brass", (s, 1.15, 2.09), (s, 1.15, 2.17), .42)
        for j in range(3):
            a = j*tau/3
            m.beam("rope", (s, 1.15, 3), (s+.41*cos(a), 1.15+.41*sin(a), 2.17), .019)
        m.box("linen", s*1.88, 1.14, 1.56, .83, .7, .04)
        for j in range(6):
            m.box("ink", s*1.88, .91+.083*j, 1.581, .56+.12*cos(j), .027, .006)


def practice(m):
    platform(m)
    for x in (-3.6, 2.42):
        post(m, x, 2.57, 4.17)
        m.beam("pine", (x, 2.57, 3), (-.59, 2.57, 4.02), .09)
    m.box("oak", -.59, 2.57, 4.04, 7.13, .24, .21)
    coat(m, -2.43, 2.47, 4.02, "teal")
    bench(m, 0, 2.43, .6, 1.18, 1.21)
    basket(m, 0, 2.43, 1.18)
    for s in (-1, 1):
        m.beam("rope", (0, 2.43, 4.04), (.41*s, 2.43, 1.61), .034)
    for i in range(6):
        m.box("linen", 1.84+i*.23, 2.36, 3.03, .221, .17, 1.36)
    m.box("iron", 2.42, 2.24, 2.52, 1.67, .12, .091)
    bench(m, 2.84, 1, .6, 1.4, 2.25)
    m.tube("clay", (2.28, 1, 1.4), (2.28, 1, 1.73), .17)
    m.beam("oak", (2.92, 1, 1.46), (3.8, 1, 1.46), .042)
    m.tube("oak", (2.92, 1, 1.4), (2.92, 1, 1.52), .14)


def account(m):
    platform(m)
    m.box("timber", 0, 3.27, 4.23, 9.19, .17, .18)
    for s in (-1, 1):
        post(m, s*4.29, 3.27, 4.42)
        lamp(m, s*2.24, 3.26, 4.2)
        for i in range(14):
            x = s*(2.51+i*.15)
            m.beam("teal" if i else "linen", (x, 3.26, 4.22),
                   (.51*x+s*2.03, 3.03+.077*cos(i*3), .61), .115)
        x = s*1.34
        bench(m, x, 1.64, .6, 1.21, 1.17)
        for i in range(-3, 4):
            h = 1.36-.043*i*i
            m.box("pine", x+.15*i, 2, 1.21+h/2, .136, .13, h)
            m.tube("brass", (x+.15*i, 2, 1+h), (x+.15*i, 1.91, 1+h), .04)
        m.box("red", x, 1.55, 1.29, .96, .72, .16)
    bench(m, 0, 1.61, .6, 1.44, 1.19)
    for i in range(5):
        z = 1.44+i*.068
        m.tube("brass" if i==4 else "clay", (0, 1.61, z), (0, 1.61, z+.068), .24+i*.052)
    m.tube("water", (0, 1.61, 1.78), (0, 1.61, 1.79), .398)
    m.beam("oak", (-.21, 1.78, 1.803), (.24, 1.49, 1.803), .029)


def build(scene, m):
    {"C01": ferry, "C02": lookout, "C03": hoist, "C04": model,
     "C05": sheds, "C06": brush, "C07": shelter, "C08": walk,
     "C09": tailor, "C10": claims, "C11": practice, "C12": account}[scene](m)
