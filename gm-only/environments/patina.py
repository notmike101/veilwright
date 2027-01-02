"""The last 17 atlas tiles are reserved for the two shore sets. 128 px per tile."""
from math import sin, exp, sqrt
from random import Random

SWATCH = dict(oak='96643d', pine='a57950', timber='594237', bark='64503e',
               stone='968574', slate='6b7072', ash='796d63', lime='cfb58a',
               gravel='977354', moss='76723d', water='205465', teal='2f706e',
               iron='45434a', brass='cb8b41', linen='debf8a', red='a03922', leaf='415a38')
FIRST = 23


def gradient(heights, i):
    """Clamp taps to this texel at tile edges, preserving the other coordinate."""
    y, x = divmod(i, 128)
    left = i - 1 if x else i
    right = i + 1 if x < 127 else i
    up = i - 128 if y else i
    down = i + 128 if y < 127 else i
    return heights[left] - heights[right], heights[down] - heights[up]


def fill(images):
    from PIL import Image
    rng = Random(8381)

    def noise(size):
        im = Image.frombytes('L', (size, size), rng.randbytes(size*size))
        return list(im.resize((128,128), Image.Resampling.BICUBIC).tobytes())

    def byte(v):
        return max(0, min(255, round(v)))

    for tile,(key,hexcode) in enumerate(SWATCH.items(), FIRST):
        wood = key in ('oak','pine','timber','bark')
        metal = key in ('iron','brass')
        cloth = key in ('linen','red')
        water = key == 'water'
        rgb = bytes.fromhex(hexcode)
        color, physical, normal = [], [], []
        heights = []
        layers = [noise(n) for n in (6,16,48,128)]
        for i,values in enumerate(zip(*layers)):
            x,y = i%128, i//128
            a,b,c,d = [(v-128)/128 for v in values]
            if wood:
                r = sqrt(((x-42)*.46)**2 + (y-79)**2)
                grain = y + 1.7*sin(x*.063+y*.04) + 4*a + .8*b + 7*exp(-r*r/82)
                split = max(0,sin(grain*.76 + .28*d))**10
                height = .35*a + .18*c + .16*d - .57*split - .7*exp(-r*r/20)
            elif water:
                height = .32*a + .16*b + .24*sin(y*.6 + 3*a + b) + .06*c
            elif cloth:
                height = .14*a + .19*sin(x*2)*sin(y*2) + .06*d
            else:
                vein = max(0,1-abs(a+.35*b+.18*c)*14)
                height = .38*a + .26*b + .19*c + .24*d - .3*vein - .35*(d<-.91)
            heights.append(height)
            stain = max(0,-a-b*.45-.28)
            scale = 1+(.37 if wood else .28)*height
            color.append(tuple(byte(v*scale*(1-stain*t)) for v,t in zip(rgb,(.22,.12,.29))))
            rough = 66 if water else 105 if metal else 171 if wood else 195
            physical.append((byte(rough-51*height+26*stain), 207 if metal else 0, byte(128+62*height)))
        for i in range(128**2):
            strength = .31 if not water else .48
            dx, dy = gradient(heights, i)
            dx *= strength
            dy *= strength
            scale = 127/sqrt(1+dx*dx+dy*dy)
            normal.append((byte(128+dx*scale),byte(128+dy*scale),byte(128+scale)))
        for plane,values in [('Color',color),('Normal',normal),('RMH',physical)]:
            patch = Image.new('RGB',(128,128))
            patch.putdata(values)
            images[plane].paste(patch, (tile%5*128,(7-tile//5)*128))
