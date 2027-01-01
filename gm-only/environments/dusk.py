"""GM only. Evening sets, in metres. All working parts are visual, not triggers."""
from math import cos, sin, tau


def ring(m, material, x, y, z, radius, gauge):
    points = [(x + radius*cos(i*tau/20), y, z + radius*sin(i*tau/20)) for i in range(20)]
    for a, b in zip(points, points[1:] + points[:1]):
        m.tube(material, a, b, gauge, 6)


def lamp(m, x, y, top):
    m.tube("iron", (x, y, top), (x, y, top-.27), .02)
    m.tube("light", (x, y, top-.65), (x, y, top-.27), .145, 6)
    for z in (top-.65, top-.27):
        m.tube("brass", (x, y, z-.04), (x, y, z+.04), .19, 6)
    for dx in (-.14, .14):
        m.box("iron", x+dx, y, top-.46, .03, .05, .38)


def trough(m):
    # The drying arcade still has the hooks, comb and hanks of a working ropewalk.
    m.box("stone", 0, 2.68, .25, 9.5, 2.12, .5)
    for x in (-4.4, 0, 4.4):
        for y in (1.92, 3.55):
            m.box("timber", x, y, 1.96, .23, .23, 3.12)
            m.box("iron", x, y, .65, .27, .27, .19)
            dx = -.85 if x > 0 else .85
            m.beam("oak", (x, y, 2.32), (x+dx, y, 3.38), .09)
    for z in (1.2, 2.35, 3.4):
        m.box("timber", 0, 3.56, z, 9.4, .18, .18)
    m.box("oak", 0, 1.92, 3.4, 9.5, .26, .21)
    for i in range(26):
        x = (i-12.5)*.37
        m.beam("slate" if i % 7 else "moss", (x, 1.49, 3.6), (x, 3.74, 4.31), .18)
    for i in range(6):
        x = -3.8 + .54*i
        m.tube("iron", (x, 1.67, 3.35), (x, 1.96, 3.35), .04)
        for j in range(2):
            ring(m, "rope", x, 1.7+.06*j, 3.14, .19, .035)
        for dx in (-.11, .11):
            m.tube("rope", (x+dx, 1.7, 3.03), (x+dx, 1.63, 1.37+.15*(i % 3)), .061)
        m.box("red", x, 1.67, 2.15, .36, .14, .09)
    lamp(m, 3.65, 1.85, 3.37)

    # Iron-strapped oak trough, waterline just below the graduated rim.
    m.box("timber", 0, 1.07, .43, 8.95, 1.53, .86)
    m.box("water", 0, 1.07, .9, 8.8, 1.4, .08)
    for y in (.26, 1.88):
        m.box("oak", 0, y, .87, 9.05, .2, .27)
    for x in (-4.47, 4.47):
        m.box("oak", x, 1.07, .9, .15, 1.53, .24)
    for i in range(-4, 5):
        m.box("iron", i, .22, .5, .095, .2, 1)
        for z in (.19, .77):
            m.tube("brass", (i, .085, z), (i, .14, z), .03)
    for i in range(-21, 22):
        m.box("lime", i*.2, .27, 1.01, .024, .18 if i % 5 == 0 else .085, .018)
    for x in (-.54, .53, 1.6):
        for j in range(6):
            y = .72+j*.1
            m.tube("oak", (x-.48, y, .981), (x+.48, y, .981), .049, 7)
        for dx in (-.28, .28):
            m.box("rope", x+dx, .97, 1.035, .036, .62, .04)
    for side in (-1, 1):
        m.beam("rust", (-3.32, 1.07+.71*side, .98), (-3.32, 1.07+.22*side, 1.43), .11)
    m.box("red", -2.19, .97, 1, .46, .97, .15)
    for y in (.67, .97, 1.27):
        m.box("linen", -2.19, y, 1.1, .45, .09, .07)
    m.beam("brass", (.12, 1.89, 1.03), (.96, .36, 1.03), .04)


def singers(m):
    # Cutaway half-timber guest room behind the travelling cloth.
    m.box("stone", 0, 2.03, .21, 9.5, 3.74, .42)
    m.box("lime", 0, 3.29, 2.15, 9.24, .46, 3.52)
    for x in (-4.48, -1.5, 1.5, 4.48):
        m.box("timber", x, 3, 2.2, .23, .3, 3.68)
    for x in (-4.48, 4.48):
        m.box("clay", x, 1.9, 2.06, .29, 2.34, 3.28)
        m.box("timber", x, .72, 2.22, .23, .24, 3.88)
        m.beam("oak", (x, .72, 3), (x*.81, .72, 4), .1)
    m.box("timber", 0, .72, 4, 9.5, .36, .25)
    for i in range(7):
        y = .5+i*.48
        m.box("rust" if i%3 else "clay", 0, y, 4.17+i*.17, 9.78, .57, .2)
    for x in (-3.06, 3.06):
        m.box("ink", x, 2.95, 2.14, 2.09, .16, 2.48)
        for i in range(4):
            for j in range(3):
                m.box("light", x+(i-1.5)*.47, 2.84, 1.41+j*.71, .41, .06, .63)
        m.box("oak", x, 2.77, .94, 2.27, .43, .16)
        lamp(m, x, .75, 3.99)
    m.tube("brass", (-2.92, .43, 3.49), (2.92, .43, 3.49), .065)
    for x in (-2.68, 2.68):
        m.tube("rope", (x, .72, 4), (x, .43, 3.45), .036)
    m.box("linen", 0, .46, 2, 5.18, .055, 2.97)
    # Sewn scenery, seen from the audience side. Brass hem weights catch the light.
    for i in range(-6, 7):
        x = i*.4
        ring(m, "brass", x, .41, 3.43, .095, .021)
        m.box("teal", x, .39, .94, .399, .048, .67+.11*cos(i*2))
        m.box("brass", x, .4, .59, .08, .1, .14)
    for i in range(5):
        m.box("clay", -2.23+i*.22, .32, 1.13+i*.09, .225, .06, .24+i*.18)
    m.face("slate", [(-1.25,.31,1.18),(.69,.31,1.18),(.28,.31,2.29),(-.57,.31,2.12)])
    for x in (-.49, .19):
        m.box("red", x, .26, 1.38, .57, .04, .35)
    for x in (1.55, 1.94):
        m.box("timber", x, .36, 2.03, .06, .045, 1.65)
    for i in range(7):
        m.box("timber", 1.745, .31, 1.3+.22*i, .49, .04, .05)
    m.box("linen", -.6, .19, 1.14, .17, .07, .21, .21)


def inspection(m):
    # A green-topped gallery and an exposed retaining wall beside the stair.
    for row in range(6):
        for i in range(5):
            x = -1.44+i*1.18+.17*(row%2)
            m.box("stone" if (i+row)%4 else "slate", x, 2.48, .19+row*.39, 1.16, 2.54, .38)
    for i in range(8):
        m.box("stone", -3.42, .4+i*.435, .15*(i+1), 2.61, .44, .3*(i+1))
        m.box("lime", -3.42, .24+i*.435, .3*(i+1), 2.62, .13, .036)
    m.box("oak", .97, 2.45, 2.4, 6.54, 2.82, .17)
    for i in range(6):
        x = -2.1+i*1.21
        m.box("timber", x, .99, 1.85, .2, .25, 3.7)
        m.box("iron", x, .99, 2.41, .24, .29, .25)
        if i < 5:
            m.beam("oak", (x, .99, 1.5), (x+.89, .99, 2.39), .093)
    m.box("moss", .93, .99, 3.59, 6.41, .29, .17)
    m.box("teal", .93, .99, 3.06, 6.21, .11, .12)
    for x in (3.55, 4.4):
        m.tube("oak", (x, .22, .078), (x, 1.15, 3.56), .078)
    for i in range(10):
        y = .26+i*.083
        m.tube("oak", (3.52, y, .22+i*.31), (4.43, y, .22+i*.31), .054)
    # Freestanding post, hinged tally board and inspection hoop.
    m.box("timber", -.55, .55, 2.36, .29, .33, 4.72)
    m.box("oak", .16, .55, 4.55, 2.73, .26, .19)
    m.beam("timber", (-.55, .55, 3.54), (.56, .55, 4.55), .09)
    ring(m, "iron", 1.23, .55, 3.79, .62, .074)
    m.tube("brass", (1.23, .55, 4.51), (1.23, .55, 4.37), .085)
    for i in range(4):
        m.box("oak", -.55, .28, 1.56+i*.26, 2.24, .18, .25)
    for i in range(9):
        m.box("ink", -1.41+i*.18, .158, 1.87, .044, .04, .46)
    m.beam("moss", (-1.44, .089, 1.8), (-.17, .089, 2.15), .061)
    lamp(m, 2.39, .94, 3.6)


def repeater(m):
    # Split trestle. The front crank drives three vertical spindles through the deck.
    for side in (-1, 1):
        for y in (1.04, 3.44):
            m.box("stone", side*4, y, .26, .95, .92, .52)
            m.beam("timber", (side*4, y, .42), (side*2.86, y, 5.74), .16)
            m.beam("oak", (side*4, y, .42), (-side*3.41, y, 3.26), .116)
            m.box("brass", side*3.39, y, 3.18, .45, .45, .24)
        m.beam("oak", (side*2.86, 1.04, 5.69), (side*2.86, 3.44, 5.69), .12)
        m.beam("timber", (side*4, 1.04, .42), (side*3.38, 3.44, 3.26), .14)
    for z in (3.12, 5.69):
        m.box("timber", 0, 1.04, z, 7.48, .31, .27)
    m.box("timber", 0, 3.44, 3.12, 7.48, .31, .27)
    for i in range(18):
        m.box("oak", (i-8.5)*.43, 2.18, 3.31, .41, 3.32, .12)
    for x in (-2.05, 0, 2.05):
        m.tube("iron", (x, 1.04, 2.81), (x, 1.04, 5.81), .093)
        for y, size, mat in ((.93,.91,"iron"),(.79,.84,"brass"),(.66,.23,"oak"),(.53,.12,"brass")):
            m.tube(mat, (x, y, 4.47), (x, y-.15, 4.47), size, 32)
        for i in range(8):
            a = i*tau/8
            m.tube("iron", (x+.73*cos(a), .65, 4.47+.73*sin(a)),
                   (x+.73*cos(a), .58, 4.47+.73*sin(a)), .044, 8)
    m.tube("iron", (0, 1.04, 0), (0, 1.04, 3.08), .17)
    m.tube("iron", (0, .38, 1.61), (0, 1.31, 1.61), .16)
    ring(m, "oak", 0, .42, 1.61, .88, .091)
    for i in range(6):
        a = i*tau/6
        m.beam("brass", (0, .42, 1.61), (.91*cos(a), .42, 1.61+.91*sin(a)), .055)
    m.tube("oak", (.88, .12, 1.61), (.88, .48, 1.61), .085)
    for x in (-2.19, 2.19):
        lamp(m, x, .8, 3.12)


def build(scene, m):
    {"A09": trough, "A10": singers, "A11": inspection, "A12": repeater}[scene](m)
