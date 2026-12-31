"""Static original costume and blocking maquettes. Local front is -Y."""
from math import cos, sin, tau
from mathutils import Vector
from setwork import beam, finish, mesh, orb, palette, part, rope


def lathe(name, levels, mat, fold=0, x=0, y=0):
    n=32
    pts=[]
    for z,w,d in levels:
        for i in range(n):
            a=tau*i/n
            f=1+fold*sin(10*a+z)
            pts.append((x+cos(a)*w*f, y+sin(a)*d*f, z))
    faces=[tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))]
    for j in range(len(levels)-1):
        for i in range(n):
            p=j*n+i
            q=j*n+(i+1)%n
            faces.append((p,q,q+n,p+n))
    ob=mesh(name,pts,faces,mat)
    for face in ob.data.polygons[2:]:
        face.use_smooth=True


def link(a,b,d,mat):
    v,w=Vector(a),Vector(b)
    ob=orb((v+w)/2,(d,d,(v-w).length+d*.53),mat)
    ob.rotation_euler=(v-w).to_track_quat("Z","Y").to_euler()


def build(style):
    if "skin" not in palette:
        for name,color in {"skin":(.53,.238,.103),"copper":(.292,.103,.055),
                           "sable":(.024,.014,.011),"lips":(.227,.038,.02),
                           "snow":(.7,.64,.49),"boots":(.086,.034,.018),
                           "plum":(.18,.036,.081)}.items():
            finish(name,color)
    tunic,face,hair={
        "river":("blue","copper","sable"), "mask":("paint","skin","sable"),
        "reed":("rope","copper","bark"), "rust":("madder","skin","bark"),
        "moss":("moss","copper","snow"),"traveller":("plum","skin","sable"),
        "amber":("honey","copper","bark")}[style]
    accent="wave" if style=="river" else "madder" if style in ("mask","amber") else "linen"
    for s in (-1,1):
        x=s*(.081 if style=="river" else .128)
        y=s*.062
        link((s*.094,0,.94),(x,y-.053,.53),.187,"slate")
        link((x,y-.053,.53),(x,y,.118),.136,"slate")
        lathe("Gaiter",[(.061,.076,.09),(.128,.069,.075),(.35,.085,.087),(.399,.1,.1),(.414,.102,.102)],"boots",x=x,y=y)
        lathe("Cuff",[(.36,.1,.1),(.412,.104,.104)],"oak",x=x,y=y)
        orb((x,y-.061,.063),(.156,.302,.125),"boots")
    lathe("Doublet",[(.664,.273,.191),(.86,.213,.15),(1.026,.169,.12),(1.237,.217,.147),(1.34,.235,.126),(1.385,.119,.105)],tunic,.033)
    if style=="river":
        lathe("Ceremonial train",[(.022,.46,.346),(.18,.425,.34),(.55,.34,.256),(.97,.194,.15)],"blue",.086)
        for z,w,d,m in [(.049,.465,.356,"gold"),(.112,.453,.35,"wave"),(.174,.435,.344,"gold")]:
            lathe("Braid",[(z,w,d),(z+.022,w,d)],m,.086)
        for i in range(16):
            a=i*tau/16
            rope([(.199*cos(a),.168*sin(a),.91),(.334*cos(a-.12),.267*sin(a-.12),.52),(.445*cos(a-.23),.359*sin(a-.23),.196)],.009,"wave")
    if style in ("traveller","amber","rust"):
        lathe("Overmantle",[(1.198,.298,.202),(1.355,.273,.18),(1.415,.142,.143)],"boots",.04)
        for i in range(17):
            a=i*tau/17
            orb((.236*cos(a),.148*sin(a),1.32),(.127,.117,.144),hair)
        pts=[]
        for j in range(10):
            for i in range(12):
                a=.21+i*.245
                pts.append(((.265+j*.012)*cos(a)+.028*sin(j*.52),.1+(.14+.02*j)*sin(a)+.034*sin(9*a),1.322-j*.113+.025*cos(7*a)))
        mesh("Cape",pts,[(j,j+1,j+13,j+12) for j in range(108) if j%12<11],tunic)
        if style=="traveller":
            beam((-.23,.17,.45),(.31,.18,1.54),.068,"iron")
            beam((.127,.18,1.386),(.28,.18,1.31),.041,"gold")
            orb((.31,.18,1.54),(.078,.078,.078),"gold")
        else:
            orb((0,.305,1.045),(.41,.193,.48),"bark")
            for i in (-1,1):
                orb((.135*i,.366,1.14),(.053,.11,.31),"oak")
    lathe("Sash",[(.913,.208,.154),(1.007,.195,.142)],"boots")
    part("Clasp",(0,-.153,.961),(.122,.032,.089),"gold")
    for i in range(5):
        orb((0,-.148,1.066+i*.056),(.023,.025,.025),"gold")
    link((0,0,1.32),(0,0,1.501),.15,face)
    lathe("Collar",[(1.369,.167,.139),(1.442,.126,.116)],accent,.10)
    # Head, hair, eyebrows and a distinct expression on the singer.
    orb((0,0,1.584),(.262,.252,.335),face)
    orb((0,-.042,1.502),(.204,.189,.179),face)
    link((0,-.113,1.595),(0,-.154,1.534),.036,face)
    orb((0,-.135,1.482),(.08,.014,.041 if style=="river" else .014),"lips")
    for s in (-1,1):
        orb((.127*s,-.007,1.536),(.048,.048,.08),face)
        orb((s*.048,-.118,1.576),(.04,.017,.022),"snow")
        orb((s*.048,-.126,1.576),(.018,.013,.019),"sable")
        link((.031*s,-.121,1.6),(.088*s,-.099,1.604),.016,hair)
        orb((s*.139,-.019,1.483),(.029,.029,.043),"gold")
    orb((0,.033,1.67),(.293,.277,.217),hair)
    for i in range(11):
        a=i*.39-.386
        orb((.123*cos(a),.116*sin(a),1.598),(.061,.076,.19 if style=="reed" else .263),hair)
    if style in ("mask","river"):
        lathe("Circlet",[(1.652,.154,.142),(1.69,.16,.147)],"gold")
        for i in range(9):
            a=tau*i/9
            link((.138*cos(a),.122*sin(a),1.668),(.264*cos(a),.224*sin(a),1.92+.138*cos(3*a)),.075,accent)
        if style=="mask":
            for s in (-1,1):
                orb((s*.064,-.12,1.577),(.145,.071,.102),"gold")
                orb((s*.057,-.158,1.573),(.071,.013,.03),"indigo")
            link((0,-.167,1.598),(0,-.284,1.487),.066,"paint")
    elif style=="moss":
        orb((0,.15,1.67),(.182,.164,.166),hair)
        beam((-.091,.131,1.608),(.124,.158,1.775),.014,"gold")
    else:
        lathe("Cap",[(1.64,.16,.155),(1.68,.175,.163),(1.77,.144,.121),(1.82,.071,.066)],tunic,.035)
        lathe("Turned brim",[(1.64,.168,.161),(1.7,.177,.165)],accent)
    for s in (-1,1):
        shoulder=(s*.213,0,1.293)
        elbow=(s*.31,-.042,1.024)
        wrist=(s*.29,-.19,.85)
        if style=="river":
            elbow=(s*.399,-.103,1.413+s*.091)
            wrist=(s*.565,-.16,1.612+s*.14)
        elif style in ("moss","reed"):
            elbow=(s*.245,-.041,1.043)
            wrist=(s*.113,-.341,1.176+.092*s)
        elif style in ("mask","rust") and s>0:
            wrist=(.179,-.347,1.228)
        link(shoulder,elbow,.151,tunic)
        orb(shoulder,(.195,.207,.186),tunic)
        link(elbow,wrist,.118,accent)
        orb(wrist,(.086,.098,.104),face)
        for i in range(4):
            start=Vector(wrist)+Vector((s*(i-1.5)*.017,-.036,.015))
            end=start+Vector((s*.02,-.071,.027 if style=="river" else -.033))
            link(start,end,.019,face)
        link(wrist,(wrist[0]-.055*s,wrist[1]-.049,wrist[2]+.031),.026,face)
