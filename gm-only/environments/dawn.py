"""Morning stage elevations. View from the apron (-Y); all structure behind the collision line."""
from math import cos, pi, sin, tau


def deck(m, left, right, front, back, top):
    width = right - left
    count = round(width / .32)
    for i in range(count):
        x = left + (i + .5) * width / count
        m.box("oak" if i % 4 else "timber", x, (front+back)/2, top-.055,
              width/count-.009, back-front, .11)
    for y in (front+.12, back-.12):
        m.box("timber", (left+right)/2, y, top-.22, width, .22, .22)


def post(m, x, y, h):
    m.box("stone", x, y, .2, .5, .48, .4)
    m.box("timber", x, y, (h+.4)/2, .31, .31, h-.4)
    for z in (.48, h-.22):
        m.box("iron", x, y, z, .34, .34, .105)
        m.tube("brass", (x, y-.16, z), (x, y-.19, z), .035, 8)


def wing(m):
    # The two rope ends are visibly different, even before the company raises the river.
    m.box("stone", 0, 2, .2, 9.5, 3.7, .4)
    deck(m, -4.84, 4.84, .1, 3.9, .73)
    for y in (1.08, 3.5):
        m.box("timber", 0, y, 4.72, 9.78, .3, .28)
        for side in (-1, 1):
            x = side*4.28
            post(m, x, y, 4.84)
            m.beam("oak", (x, y, 3.15), (side*2.88, y, 4.65), .12)
            m.beam("timber", (side*4.8, y, 4.72), (0, y, 5.74), .14)
            m.beam("oak", (side*2.3, y, 4.72), (0, y, 5.74), .075)
    for x in (-4.28, 4.28):
        m.beam("oak", (x, 1.08, 4.55), (x, 3.5, 4.55), .075)
    for i in range(-5, 6):
        x = i*.78
        a, b = (x-.38, .91, 4.66), (x+.38, .91, 4.66)
        m.face("red" if i % 2 else "rust", [a, (x, .88, 4.12), b])
        m.beam("brass", (x, .88, 4.12), (x, .88, 4.01), .026)
    m.beam("oak", (-3.52, 2.4, 3.85), (3.52, 2.4, 3.51), .075)

    def fold(i, t):
        x = (i-24)*.14
        wave = sin(i*pi/4)
        return x, 2.4+wave*(.03+.18*t), 3.68-.048*x-(2.37+.17*cos(i*pi/8))*t

    for lo, hi, mat in ((0, .75, "teal"), (.75, .82, "linen"), (.82, 1, "teal")):
        for i in range(48):
            m.face(mat, [fold(i, lo), fold(i, hi), fold(i+1, hi), fold(i+1, lo)])
    for side in (-1, 1):
        x = side*3.28
        m.tube("rope", (x, 2.4, 3.68-.048*x), (x, 2.4, 4.72), .04)
        m.beam("oak", (x, 1, 4.7), (x, 3.58, 4.7), .1)
        m.tube("rope", (x, 1.56, 4.73), (x, 1.56, 2.4), .045)
    for x in (-3.86, -2.7):
        m.box("oak", x, 1.56, 1.14, .16, .19, .88)
        m.tube("rope", (-3.28, 1.56, 2.4), (x, 1.56, 1.6), .035)
    m.box("timber", -3.28, 1.56, 1.59, 1.64, .28, .13)
    m.tube("linen", (3.28, 1.56, 2.4), (3.28, 1.56, 2.24), .055)
    m.box("moss", 3.18, 1.04, 1.36, 1.64, .15, 1.26, -.34)
    for x in (2.6, 3.76):
        m.tube("iron", (x-.1, .93, .78), (x+.1, .86, .78), .065)
    m.tube("oak", (0, .95, 1.3), (0, .95, 1.4), .37)
    for i in range(3):
        x, y = cos(i*tau/3), sin(i*tau/3)
        m.beam("timber", (.29*x, .95+.29*y, .73), (.18*x, .95+.18*y, 1.33), .052)


def reel(m):
    # A wet streak crosses the split shelf and finds a gutter above the wardrobe.
    m.box("slate", -2.43, 2.3, .12, 4.73, 3.1, .24)
    for x in (-4.43, -.44):
        for y in (1.13, 3.54):
            post(m, x, y, 4.44)
    deck(m, -4.84, .03, .66, 3.89, 2.76)
    m.box("timber", -2.43, 3.54, 4.24, 4.6, .21, .18)
    m.beam("timber", (-4.43, 1.13, .5), (-.44, 1.13, 2.53), .1)
    m.box("oak", -2.43, 1.13, 3.62, 4.51, .13, .14)
    for i in range(4):
        x = -3.92 + .45*i
        m.box("oak", x, 1.13, 3.18, .08, .11, .84)
    m.tube("clay", (-1.29, 1.35, 2.76), (-1.29, 1.35, 3.27), .32)
    m.tube("teal", (-1.29, 1.35, 3.271), (-1.29, 1.35, 3.287), .29)
    m.box("teal", -1.29, .95, 2.77, .26, .59, .02)
    m.beam("oak", (-3.8, .5, 1.87), (.26, .5, 2.32), .095)
    for x in (-1.42, -1.36, -1.21):
        m.tube("teal", (x, .65, 2.75), (x, .5, 2.16), .017)
    for x in (.16, .88):
        m.beam("oak", (x, .19, .08), (x, 1.16, 3.42), .061)
    for i in range(9):
        m.tube("oak", (.14, .26+.1*i, .32+.34*i), (.9, .26+.1*i, .32+.34*i), .043)
    m.box("stone", 2.98, 2.13, .21, 3.7, 3.22, .42)
    cx, cz = 2.99, 1.89
    for y in (.59, 3.28):
        for x in (1.61, 4.37):
            m.beam("timber", (x, y, .39), (cx, y, cz), .135)
    m.tube("iron", (cx, .1, cz), (cx, 3.57, cz), .22)
    m.tube("timber", (cx, 1.12, cz), (cx, 2.84, cz), .68)
    for i in range(17):
        y = 1.13+i*.1
        m.tube("rope", (cx, y, cz), (cx, y+.087, cz), .765)
    for y in (.97, 2.97):
        for i in range(16):
            a, b = tau*i/16, tau*(i+1)/16
            p = (cx+1.31*cos(a), y, cz+1.31*sin(a))
            m.beam("oak", p, (cx+1.31*cos(b), y, cz+1.31*sin(b)), .115)
            if i % 2 == 0:
                m.beam("rust", (cx, y, cz), p, .098)
    m.tube("brass", (cx, .08, cz), (cx, .3, cz), .29)
    m.beam("iron", (1.59, .26, .29), (2.19, .6, 1.02), .069)
    m.box("rust", 1.59, .26, .25, .59, .41, .12)


def bay(m):
    # Longitudinal retaining wall. Leave one speaking slot in course four.
    m.box("stone", 0, 2, .17, 9.64, 3.8, .34)
    for i in range(10):
        for j in range(4):
            if (i, j) != (3, 1):
                m.box("stone" if (i+j) % 4 else "slate", 0, .56+.94*j,
                      .56+.45*i, .86, .923, .438)
    m.box("lime", 0, 2, 4.86, 1.06, 3.86, .19)
    for x in (-4.36, -1.02, 1.02, 4.36):
        post(m, x, 3.37, 4.45)
    m.box("timber", 0, 3.37, 4.41, 9.56, .28, .21)
    m.box("rust", -2.7, 3.29, 2.31, 3.15, .17, 3.91)
    # Painted likeness. The annulus shares the panel plane, no real tether.
    def mark(x, z):
        return -2.7+x, 3.18, z
    def point(a, r):
        return mark(r*cos(a), 3.33+r*sin(a))
    for i in range(24):
        a, b = i*tau/24, (i+1)*tau/24
        m.face("brass", [point(a, .56), point(b, .56), point(b, .42), point(a, .42)])
    m.face("teal", [mark(-1.2, .42), mark(1.2, .42), mark(.38, 2.36), mark(-.38, 2.36)])
    for s in (-1, 1):
        for strip in (((.27, 2.14), (.96, 2.46), (.72, 2.52), (.25, 2.35)),
                      ((.96, 2.46), (.45, 3.06), (.29, 2.94), (.72, 2.52))):
            m.face("linen", [mark(s*x, z) for x, z in strip[::s]])
    m.tube("clay", (-2.7, 3.13, 2.55), (-2.7, 3.19, 2.55), .29)
    for x in (-1.73, -1.05):
        m.beam("oak", (x, .62, .4), (x, 2.36, 4.17), .07)
    for i in range(10):
        m.beam("oak", (-1.71, .76+i*.161, .7+i*.35), (-1.07, .76+i*.161, .7+i*.35), .054)
    m.box("timber", 2.74, 3.4, 2.24, 3.28, .21, 3.69)
    m.box("oak", 2.74, 2.61, 1.68, 3.19, .43, .28)
    for i in range(5):
        x = 1.5+.6*i
        m.tube("rope", (x, 2.68, 1.67), (x, 3.33, 4.35), .042)
        m.beam("iron", (x, 2.61, 1.38), (x, 2.1, 2.25), .065)
        m.tube("brass", (x, 2.06, 2.22), (x, 2.06, 2.38), .101)
    m.tube("timber", (1, 2.67, .34), (1, 2.67, 5.92), .067)
    m.face("red", [(1, 2.68, 5.9), (1, 2.68, 5.39), (2.72, 2.41, 5.25), (2.42, 2.48, 5.71)])
    for x in (1.16, 3.94):
        m.box("timber", x, 1.04, .72, .19, .69, .78)
    m.box("oak", 2.55, 1.04, 1.16, 3.48, .89, .12)
    for x in (1.74, 3.36):
        m.box("oak", x, 1, 1.49, .08, .14, .54)
    m.box("oak", 2.55, 1, 1.77, 1.8, .16, .12)
    for i, mat in enumerate(("rope", "ink", "red")):
        x = 2.08+i*.47
        m.tube(mat, (x, .91, 1.78), (x, .83, 1.27), .023)


def wardrobe(m):
    # Low open undercroft. The travelling shoe is not part of the fixed set.
    m.box("timber", 0, 2.06, .15, 9.6, 3.8, .3)
    deck(m, -4.8, 4.8, .16, 3.96, .39)
    deck(m, -4.8, 4.8, 2.63, 3.96, 3.68)
    m.box("lime", 0, 3.7, 1.83, 9.39, .18, 2.92)
    for x in (-4.46, -2.57, 2.57, 4.46):
        post(m, x, 2.9, 3.54)
        m.beam("oak", (x, 2.9, 2.61), (x*.76, 2.9, 3.52), .092)
    for s in (-1, 1):
        m.beam("timber", (s*3.5, .46, 2.8), (s*3.5, 3.32, 2.8), .08)
        post(m, s*3.5, .48, 2.82)
        for i, mat in enumerate(("red", "linen", "teal", "rust", "clay")):
            y = .89+.37*i
            x = s*(3.41+.06*i)
            m.tube("iron", (s*3.5, y, 2.8), (x, y, 2.49), .032)
            m.box(mat, x, y, 2.32, 1.12, .18, .35)
            m.box(mat, x, y, 1.59, .77, .24, 1.32)
            m.box("brass", x, y, 1.96, .81, .27, .078)
            for dx in (-.45, .45):
                m.beam(mat, (x+dx, y, 2.31), (x+dx*1.31, y, 1.67), .12)
    for x in (-1.77, 1.77):
        m.box("oak", x, 1.86, .79, .19, 1.17, .8)
        for y in (.52, 3.11):
            m.box("timber", x, y, .6, .18, .31, .42)
    for y in (.52, 3.11):
        m.box("oak", 0, y, .85, 4.32, .42, .13)
    m.box("oak", 0, 1.86, 1.23, 4.6, 1.43, .14)
    for i in range(6):
        x = (i-2.5)*.73
        for y in (1.46, 2.24):
            m.tube("clay" if i % 3 else "linen", (x, y, 1.3), (x, y, 1.39), .195)
            m.tube("rust", (x, y, 1.388), (x, y, 1.394), .16)
            m.beam("brass", (x+.24, y-.12, 1.33), (x+.27, y+.13, 1.33), .019)
    for x in (-1.48, 0, 1.48):
        m.tube("iron", (x, 2.93, 3.49), (x, 2.93, 2.7), .026)
        m.tube("light", (x, 2.93, 2.33), (x, 2.93, 2.7), .155, 8)
        for z in (2.33, 2.68):
            m.tube("brass", (x, 2.93, z), (x, 2.93, z+.05), .197, 8)


def build(scene, m):
    {"A01": wing, "A02": reel, "A03": bay, "A04": wardrobe}[scene](m)
