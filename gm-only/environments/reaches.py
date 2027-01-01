"""Complete environment edition. All routing keys come from the guarded visit course."""
import banks
import second, third, side
import visits


class Setting:
    def __init__(self, row):
        self.site = row['site']
        self.build = (side if 'anchor' in row else second if row['scene'][0]=='B' else third).build
        self.phase = (int(row.get('anchor',row['scene'])[1:])-1)//4
        if self.site in ('gardens','hillside','ridge'):
            self.base = 'moss'
        elif self.site in ('inn','lodging','theatre'):
            self.base = 'ash'
        else:
            self.base = 'water'

    def surface(self, material, p):
        i,j = p
        if self.base=='moss' and i in (3,9):
            return 'gravel' if material=='moss' else 'stone'
        if self.site in ('wing','inn','lodging','first') and j in (2,7):
            return 'oak' if material!='plank' else 'slate'
        return material

    def prop(self, m, mark, x, y, z, rng):
        if mark=='w' and self.base=='moss':
            # Low wattle beds with twining fruit, kept inside the obstacle cell.
            m.box('ash',x,y,z+.16,1.65,1.22,.32)
            for sign in (-1,1):
                m.box('timber',x+sign*.76,y,z+.81,.09,.11,1.62)
                for j in range(4):
                    m.box('oak',x,y+sign*.62,z+.05+j*.1,1.76,.07,.08)
            for i in range(3):
                m.box('rope',x,y,z+.6+i*.42,1.53,.045,.04)
            for i in range(-3,4):
                a = x+i*.2
                m.beam('leaf',(a,y,z+.29),(a-.14,y,z+1.52),.033)
                for j in range(4):
                    h = z+.54+j*.28
                    b = y+rng.uniform(-.15,.15)
                    m.box(rng.choice(['leaf','moss','reed']),a-.04*j,b,h,.29,.33,.065,rng.uniform(-1,1))
                    if j==2:
                        m.tube('clay',(a,y-.17,h-.19),(a,y-.17,h),.093,6)
        elif mark=='c' and self.site=='quarry':
            for j in range(4):
                m.box('stone' if j%2 else 'slate',x,y,z+.14+j*.28,1.54,1.24,.28,rng.uniform(-.08,.08))
            for i in range(3):
                m.box('iron',x-.41+i*.41,y-.39,z+1.2,.07,.13,.19,.16)
        elif mark=='c' and self.site in ('inn','lodging','wing','first','theatre'):
            for dx in (-.62,.62):
                for dy in (-.36,.36):
                    m.box('timber',x+dx,y+dy,z+.39,.11,.11,.78)
            m.box('oak',x,y,z+.84,1.6,1.02,.12)
            for j in range(4):
                m.box('linen',x-.18,y,z+.91+.018*j,.79,.58,.018,rng.uniform(-.29,.29))
            m.tube('ink',(x+.53,y,z+.9),(x+.53,y,z+1.09),.105)
            m.beam('reed',(x+.53,y,z+1.07),(x+.67,y+.18,z+1.51),.019)
            m.tube('red',(x-.31,y-.16,z+.98),(x-.31,y-.16,z+1),.074)
        else:
            return False
        return True

    def horizon(self, m, rng):
        if self.site=='quarry':
            for layer in range(3):
                for i in range(-6,7):
                    h = rng.uniform(1.8,3)+layer*1.83
                    m.box(rng.choice(['slate','stone','ash']),i*3,6+layer*3,h/2-1.5,
                          3.1,3.32,h,rng.uniform(-.08,.08))
        elif self.base=='ash' or self.site in ('first','wing'):
            # A receding roof street behind the hero silhouette.
            for i in range(-4,5):
                x,y = i*4.1,rng.uniform(8,11)
                h = rng.uniform(2.6,4.8)
                m.box('lime',x,y,h/2-1.5,3.94,4,h)
                for sign in (-1,1):
                    m.beam('timber',(x+sign*2,y-2,h-1.5),(x,y-2,h),.1)
                    m.face(rng.choice(['clay','slate']),[(x,y-2.3,h),(x,y+2.3,h),
                           (x+sign*2.2,y+2.3,h-1.65),(x+sign*2.2,y-2.3,h-1.65)])
                    m.box('ink',x+sign*.95,y-2,h-2.5,.62,.09,.92)
                m.face('oak',[(x-2,y-2,h-1.5),(x+2,y-2,h-1.5),(x,y-2,h)])
        else:
            banks.shoreline(m,rng,2 if self.base=='moss' else 6)
        if self.base=='water':
            for _ in range(240):
                m.box('teal',rng.uniform(-18,18),rng.uniform(-19,7),-1.44,rng.uniform(.2,1.8),.04,.02)


def layouts():
    plan = visits.build()[0]
    lines = (banks.HERE/'extends.txt').read_text(encoding='ascii').splitlines()
    first = list(banks.layouts())
    if len(lines)!=11*(len(plan['scenes'])-len(first)):
        raise ValueError('Map count')
    for i,row in enumerate(plan['scenes']):
        code = row['scene']
        items = [p for p in plan['placements'] if p['scene']==code]
        exits = [k for k,(beat,*_) in visits.STOPS.items() if visits.WINDOWS[beat][0]==code]
        if exits:
            row = dict(row, invitations=exits)
        if i<len(first):
            old, _, material, drop, grid = first[i]
            if (code,row['controls'])!=(old['scene'],old['controls']):
                raise ValueError('First day control mismatch')
            yield row, items, material, drop, grid
        else:
            start = (i-len(first))*11
            scene, material, drop, *keys = lines[start].split()
            if scene!=code or keys!=row['controls']:
                raise ValueError('Campaign order '+code)
            yield row, items, material, float(drop), lines[start+1:start+11], Setting(row)


if __name__=='__main__':
    banks.write(layouts,'reaches-')
