"""Original geometry in local metres. +X east, +Y north, +Z up."""
from math import cos, sin, tau, dist, isfinite

PALETTE = dict(timber='553729', oak='ac7141', brass='e7aa51', iron='414752', stone='928677',
               lime='e6cf99', slate='495865', clay='ae6343', rust='964526', teal='247073',
               linen='f7dfa8', red='a93224', rope='bf9861', moss='68703b', water='255461',
               light='ffbc58', ink='221e29', gravel='ad977b', ash='766559', reed='90924c', pine='906039', leaf='426044', bark='614432')


def cross(a, b):
    x,y,z = a
    i,j,k = b
    return y*k-z*j, z*i-x*k, x*j-y*i


def unit(a):
    return tuple(x/dist(a,(0,0,0)) for x in a)


class Mesh:
    def __init__(self):
        self.points, self.faces = {}, []

    def face(self, material, points):
        if material not in PALETTE:
            raise ValueError(material)
        loop = []
        for p in points:
            v = tuple(round(x, 5) for x in p)
            if len(v) != 3 or not all(map(isfinite, v)):
                raise ValueError(v)
            loop.append(self.points.setdefault(v, len(self.points)))
        if len(set(loop)) != len(loop) or len(loop) < 3:
            raise ValueError(points)
        self.faces.append((material, loop))

    def join(self, mat, a, b):
        self.face(mat, a[::-1])
        self.face(mat, b)
        for i in range(len(a)):
            self.face(mat, (a[i-1], a[i], b[i], b[i-1]))

    def box(self, material, x, y, z, w, d, h, yaw=0):
        u,v = cos(yaw),sin(yaw)
        self.join(material, *[[(x+i*w*u-j*d*v, y+j*d*u+i*w*v, z+k*h/2)
                              for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))] for k in (-1,1)])

    def tube(self, material, a, b, radius, sides=12):
        n = unit(tuple(j-i for i,j in zip(a,b)))
        u = unit(cross(n, (1,0,0) if abs(n[2])>.8 else (0,0,1)))
        v = cross(n,u)
        self.join(material, *[[tuple(q+radius*(i*cos(tau*k/sides)+j*sin(tau*k/sides))
                                     for q,i,j in zip(p,u,v)) for k in range(sides)] for p in (a,b)])

    def beam(self, material, a, b, radius):
        self.tube(material, a, b, radius, 6)

    def weld(self):
        # Shared block faces cancel. Coincident outward faces need only one skin.
        unique = {}
        for mat, loop in self.faces:
            key = tuple(sorted(loop))
            if key in unique:
                prior = unique[key][1]
                if prior[(prior.index(loop[0])+1)%len(prior)] == loop[-1]:
                    del unique[key]
            else:
                unique[key] = (mat,loop)
        self.faces = list(unique.values())

    def obj(self):
        lines = ['mtllib ../bank.mtl'] + ['v %.5f %.5f %.5f' % p for p in self.points]
        last = None
        for mat,loop in self.faces:
            if mat != last:
                lines.append('usemtl '+mat)
                last = mat
            lines.append('f '+' '.join(str(i+1) for i in loop))
        return ('\n'.join(lines)+'\n').encode('ascii')


def dressing(m, mark, x, y, z, rng):
    def box(mat, dx, dy, base, w, d, h, angle=0):
        m.box(mat,x+dx,y+dy,z+base+h/2,w,d,h,angle)

    if mark == 's':
        for i in range(-3,4):
            box('oak' if i%2 else 'timber',0,i*.28,0,.22,.27,rng.uniform(2.1,2.3))
        for h in (.35,1.8):
            box('iron',0,0,h,.27,2,.07)
    elif mark == 'w':
        for dx,dy,h in ((-.4,-.32,.97),(.39,.26,1.25)):
            a,b = x+dx,y+dy
            m.tube('oak',(a,b,z),(a,b,z+h),.39)
            for k in (.08,.28,h-.16):
                m.tube('iron',(a,b,z+k),(a,b,z+k+.06),.405)
            box('timber',dx,dy,h,.72,.08,.04)
    elif mark == 'c':
        for i in range(6):
            box('oak' if i%2 else 'timber',0,0,i*.15,1.51,1.09,.145)
        for dx in (-.62,.62):
            box('iron',dx,0,0,.08,1.12,.94)
        box('teal',0,0,.91,.52,1.12,.045)
        box('brass',0,-.56,.66,.18,.04,.25)
    elif mark == 'p':
        for dx in (-.38,0,.38):
            h = rng.uniform(.82,1.5)
            for k,r,mat in ((0,.145,'timber'),(h-.4,.17,'rope'),(h-.075,.156,'iron')):
                m.tube(mat,(x+dx,y,z+k),(x+dx,y,z+(h if k==0 else k+.13)),r)
        m.beam('rope',(x-.7,y-.55,z+.08),(x,y,z+.65),.055)
    elif mark == 't':
        box('timber',0,0,0,.16,.16,2.85)
        box('oak',0,0,2.65,1.32,.15,.13)
        box('red',-.35,0,1.1,.46,.045,1.56)
        box('linen',-.35,0,1.27,.47,.05,.11)
        box('iron',.45,0,2.15,.028,.028,.56)
        box('light',.45,0,1.8,.24,.24,.36)
        for k in (1.75,2.16):
            box('iron',.45,0,k,.32,.32,.065)
        for dx in (.33,.57):
            box('iron',dx,0,1.8,.02,.26,.36)
    elif mark == '#':
        for layer in range(2 if y<0 else 4):
            for i in (-1,1):
                box(rng.choice(['slate','stone','ash']),i*.49,0,layer*.46-.55,.97,1.92,.45)
        for _ in range(8):
            a,b = x+rng.uniform(-.7,.7),y+rng.uniform(-.7,.7)
            h = z+(.36 if y<0 else 1.28)
            m.face(rng.choice(['moss','reed']),[(a-.07,b,h),(a+.07,b,h),
                                               (a+.2,b+.15,h+rng.uniform(.22,.69))])


def paving(m, material, x, y, height, rng):
    # Every seam follows the ramp plane. Dark substrate is recessed 14 mm.
    def slab(a,b,c,d,mat,offset):
        m.face(mat,[(x+i,y+j,height(y+j)+offset) for i,j in ((a,c),(b,c),(b,d),(a,d))])
    slab(-1,1,-1,1,'ink',-.014)
    wood = material == 'plank'
    for i in range(7 if wood else 3):
        n = 7 if wood else 3
        cuts = [-1,1] if wood else [-1, rng.uniform(-.54,.54),1]
        for a,b in zip(cuts,cuts[1:]):
            mat = rng.choice(['pine','oak','oak']) if wood else rng.choice([material]*5+['ash'])
            slab(a+.009,b-.009,i*2/n-.99,(i+1)*2/n-1.01,mat,0)
    if wood:
        for dx in (-.83,.83):
            for dy in (-.85,.85):
                m.tube('iron',(x+dx,y+dy,height(y+dy)-.02),(x+dx,y+dy,height(y+dy)+.005),.023,6)
