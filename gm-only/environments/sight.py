"""Static shot centerlines only. Moving actors and lens framing need live review."""
from carve import cross
from staging import cue


def sub(a,b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def dot(a,b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


def blocks(eye, ray, a, b, c):
    # Two-sided Moller-Trumbore intersection on the open eye-to-focus segment.
    ab,ac = sub(b,a),sub(c,a)
    p = cross(ray,ac)
    det = dot(ab,p)
    if abs(det) < 1e-8:
        return False
    t = sub(eye,a)
    u = dot(t,p)/det
    if not 0 <= u <= 1:
        return False
    q = cross(t,ab)
    v = dot(ray,q)/det
    return 0 <= v <= 1-u and 0 < dot(ac,q)/det < 1


def check(row, meshes):
    cuts = cue(row)
    if not cuts:
        return 0
    for beat in cuts['beats']:
        shot = beat['camera']
        eye = shot['eye']
        if not (0 <= eye[0] <= 26 and 0 <= eye[2] <= 20):
            raise ValueError('Camera outside staging area')
        ray = sub(shot['look'],eye)
        for part in ('setpiece','floor','dressing'):
            mesh = meshes[part]
            points = [(13+x,2+z,4-y) for x,y,z in mesh.points]
            for _,loop in mesh.faces:
                a = points[loop[0]]
                for b,c in zip(loop[1:],loop[2:]):
                    if blocks(eye,ray,a,points[b],points[c]):
                        raise ValueError(f"{row['scene']} {shot['from']} to {shot['to']} blocked by {part}")
    return len(cuts['beats'])
