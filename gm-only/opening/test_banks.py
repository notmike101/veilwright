"""Offline environment readback. No Blender or game installation required."""
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

import day_one
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'environments'))
import banks
import reaches
import visits


def polygons(data):
    vertices = []
    for line in data.decode().splitlines():
        kind, *values = line.split()
        if kind == 'v':
            vertices.append(tuple(map(float,values)))
        if kind == 'f':
            yield [vertices[int(i)-1] for i in values]


def corridor(a, b):
    """Conservative swept box for a cardinal walk. Allow 6 cm for flush inlays."""
    x,y,z = zip(a,b)
    return min(x)-.32,max(x)+.32,min(y)-.32,max(y)+.32,min(z)+.06,max(z)+2


def obstruction(face, paths):
    x,y,z = zip(*face)
    l,r,b,t,low,high = min(x),max(x),min(y),max(y),min(z),max(z)
    for left,right,bottom,top,ground,head in paths:
        if r>left and l<right and t>bottom and b<top and high>ground and low<head:
            return left,right,bottom,top,ground,head


class Corridor(unittest.TestCase):
    def test_between_centres(self):
        a,b = (0,0,0),(2,0,0)
        wall = [(1,-1,0),(1,1,0),(1,0,2)]
        self.assertIsNone(obstruction(wall,[corridor(a,a),corridor(b,b)]))
        paths = [corridor(a,b)]
        self.assertIsNotNone(obstruction(wall,paths))
        self.assertIsNone(obstruction([(x,y,z+2.5) for x,y,z in wall],paths))
        self.assertIsNone(obstruction([(0,.4,0),(2,.4,0),(1,.4,2)],paths))


class FaceCharts(unittest.TestCase):
    def test_twisted_fan_keeps_shared_uv_and_separate_normals(self):
        from tempfile import TemporaryDirectory
        import mesh
        root = Path(__file__).resolve().parents[2]/".local"
        root.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=root) as tmp:
            for code,material in (("A01","stone"), ("B06","oak")):
                folder = Path(tmp)/code
                folder.mkdir()
                obj,dae = folder/"test.obj", folder/"test.dae"
                obj.write_text("v 0 0 0\nv 1 0 0\nv 1 -0.4 0.5\nv 0 -1 0\n"
                               f"usemtl {material}\nf 1 2 3 4\n", encoding="ascii")
                mesh.visual(obj,dae,list(banks.PALETTE))
                streams = mesh.streams(ET.parse(dae),"test")
                for i,j in ((0,3),(2,4)):
                    self.assertEqual(streams["VERTEX"][i], streams["VERTEX"][j])
                    self.assertNotEqual(streams["NORMAL"][i], streams["NORMAL"][j])
                    self.assertEqual(streams["TEXCOORD"][i], streams["TEXCOORD"][j])


class TileNormals(unittest.TestCase):
    def test_gradient_clamps_each_axis(self):
        import patina
        heights = [1000*y+x for y in range(128) for x in range(128)]
        for x in (0, 1, 63, 126, 127):
            for y in (0, 1, 63, 126, 127):
                with self.subTest(x=x, y=y):
                    dx = -1 if x in (0, 127) else -2
                    dy = 1000 if y in (0, 127) else 2000
                    self.assertEqual(patina.gradient(heights, 128*y+x), (dx, dy))


class Banks(unittest.TestCase):
    layouts = staticmethod(banks.layouts)
    plan = staticmethod(day_one.build)
    count, controls, payloads = 12, 60, 133
    digest = 'e83c5330e4f476433501f2c7fd4cd2ec4cc8733188b8ae130015030f8a745779'

    @classmethod
    def setUpClass(cls):
        cls.files = dict(banks.sources(cls.layouts))
        cls.maps = [json.loads(data) for name,data in cls.files.items() if name.endswith('/map.json')]

    def test_identity(self):
        original = self.plan()[0]
        self.assertEqual([m['scene'] for m in self.maps],[s['scene'] for s in original['scenes']])
        self.assertEqual(len(self.maps),self.count)
        self.assertEqual(len({self.files[m['scene']+'/setpiece.obj'] for m in self.maps}),self.count)
        self.assertEqual(len({tuple(m['deck']) for m in self.maps}),self.count)
        actual = []
        for m,src in zip(self.maps,original['scenes']):
            for k,v in src.items():
                self.assertEqual(m[k],v)
            for p in m['placements']:
                xml = ET.fromstring(self.files[f"{m['scene']}/Items/{p['id']}.lsx"])
                attrs = {node.get('id'):node.get('value') for node in xml.iter('attribute')}
                self.assertEqual(attrs['MapKey'],p['id'])
                self.assertEqual(attrs['LevelName'],m['level'])
                self.assertEqual(list(map(float,attrs['Position'].split())),p['at'])
                actual.append((p['scene'],p['key'],p['id']))
        # The course appends invitation controls after the core block. Verify
        # the physical pad sequence within each map and every original ID.
        lookup = {(p['scene'],p['key']):p['id'] for p in original['placements']}
        self.assertEqual(len(lookup),len(original['placements']))
        self.assertEqual(len(lookup),len(actual))
        self.assertEqual(actual,[(s['scene'],key,lookup[s['scene'],key])
                                 for s in original['scenes'] for key in s['controls']])
        self.assertEqual(len(actual),self.controls)

    def test_walk_readback(self):
        for m in self.maps:
            folder = m['scene']+'/'
            walk = list(polygons(self.files[folder+'walk.obj']))
            walls = list(polygons(self.files[folder+'barriers.obj']))
            surface = list(polygons(self.files[folder+'floor.obj']))
            deck = m['deck']
            cells = {(x,y) for y,row in enumerate(deck) for x,k in enumerate(row)
                     if k not in banks.BLOCKED}
            self.assertEqual(len(walk),2*len(cells))
            self.assertEqual(len(walk)%2,0)
            heights = {}
            for a,b in zip(walk[::2],walk[1::2]):
                self.assertEqual([a[0],a[2]],b[:2])
                (x,y,h),(u,v,z),(_,_,top)=a
                self.assertEqual((u,v,z),(x+2,y,h))
                self.assertEqual(b[2],(x,y+2,top))
                self.assertEqual(a[2],(x+2,y+2,top))
                self.assertLessEqual(abs(top-h),.64)
                heights[(int((x+13)/2),int((2-y)/2))]=(top,h)
            self.assertEqual(set(heights),cells)
            # Every blocking cell has a cap. Every passable cell has a visual substrate.
            caps = {((min(p[0] for p in face)+13)/2,(4-max(p[1] for p in face))/2)
                    for face in walls if all(z==4.5 for x,y,z in face)}
            self.assertFalse(caps & cells)
            tiles = {tuple((x,y,round(z+.014,5)) for x,y,z in face) for face in surface}
            for (i,j),(top,bottom) in heights.items():
                x,y = 2*i-13,2-2*j
                self.assertIn(((x,y,bottom),(x+2,y,bottom),
                               (x+2,y+2,top),(x,y+2,top)),tiles)
                for other in banks.neighbours((i,j))-cells:
                    self.assertIn(other,caps)
                if (i,j+1) in cells:
                    self.assertEqual(bottom,heights[i,j+1][0])
            def check(p):
                x,z,y = p
                i,j = int(x//2),int(y//2)
                high,low = heights[i,j]
                self.assertAlmostEqual(z,2+high+(low-high)*(y-2*j)/2)
                return i,j
            actors = set(map(check,m['actors'].values()))
            self.assertEqual(len(actors),4)
            pads = {check(p['at']) for p in m['placements']}
            self.assertEqual(len(pads),len(m['placements']))
            self.assertFalse(pads & actors)
            for p in m['placements']:
                self.assertGreaterEqual(len(p['approaches']),2)
                for point in p['approaches']:
                    self.assertNotIn(check(point),pads)
                    self.assertLess(dist(point,p['at']),1.6)

    def test_art_and_proxies(self):
        palette = {line.split()[1] for line in self.files['bank.mtl'].decode().splitlines()
                   if line.startswith('newmtl ')}
        for m in self.maps:
            self.assertTrue(m['lamps'])
            for name in ('setpiece','dressing','floor','walk','barriers'):
                obj = self.files[m['scene']+'/'+name+'.obj']
                used = {s.split()[1] for s in obj.decode().splitlines() if s.startswith('usemtl ')}
                self.assertTrue(used and used <= palette)
                self.assertGreater(obj.count(b'\nf '),100)
            for kind,x,z,y in m['solids']:
                self.assertEqual(m['deck'][y//2][x//2],kind)
                self.assertIn(kind,'#wctps')
            for x,y,z in m['lamps']:
                self.assertEqual(m['deck'][int((4-y)//2)][int((13+x)//2)],'t')

    def test_reject_bad_layouts(self):
        grid = self.maps[0]['deck']
        with self.assertRaises(ValueError):
            banks.routes(grid,11)
        for bad in (grid[:-1], [s.replace('2','1') for s in grid],
                    [s.replace('B','~') for s in grid],grid[:6]+['#'*13]+grid[7:]):
            with self.assertRaises(ValueError):
                banks.routes(bad,2)

    def test_repeat(self):
        expected = {name:sha256(data).hexdigest() for name,data in self.files.items()}
        self.assertEqual(len(expected),self.payloads)
        self.assertEqual(sha256(banks.dump(expected)).hexdigest(),
                         self.digest)
        self.assertEqual(expected,{k:sha256(v).hexdigest() for k,v in banks.sources(self.layouts)})


class Reaches(Banks):
    layouts = staticmethod(reaches.layouts)
    plan = staticmethod(visits.build)
    count, controls, payloads = 52, 369, 682
    digest = 'a9a4286e7673ebf80580fbf9612c6630db0d78c4d3823a29b5944b7a159fd495'

    def test_shore_atlas(self):
        from tempfile import TemporaryDirectory
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow required for atlas readback")
        import handoff as h
        h.ROOT.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=h.ROOT) as tmp:
            path = Path(tmp)
            material = path/"bank.mtl"
            material.write_bytes(self.files["bank.mtl"])
            textures = h.sub(path/"textures")
            atlas = h.mesh.atlas(material, textures)
            self.assertEqual(len(set(atlas["swatches"])), 40)
            for plane in ("Color","Normal","RMH"):
                with Image.open(textures/(plane+".png")) as im:
                    for i in range(23,40):
                        x,y = i%5*128,(7-i//5)*128
                        tile = im.crop((x,y,x+128,y+128))
                        low,high = tile.getextrema()[0]
                        self.assertGreater(high-low, 8, (plane,i))
                        if plane == "Normal":
                            self.assertGreater(tile.getextrema()[2][0], 127)

    def test_shore_footprints(self):
        # Pin the pre-art map (including interactions), walk and barriers independently.
        for code, prior in {
            "B06": (
                "1b86f6ae0c02ad5c68563373bef257f0965c838a346087e8d07d9fff5302a60b",
                "576e4f58ab6a1b2831289b3e4adf274af8e87372a03d36b8d329b7191281eae4",
                "2d440c50f5a3dec0e4a22ec7ed22fbe0ddb71dd16cf59868dbafa3b914a39a21"),
            "C01": (
                "45133e33b43294bf62f5d47e1f475316457b7e3b60b56d7ce219422edd0cf178",
                "720e7aebfab2865b3bec2f4f06d2a94e8c4fa0503c376e9e085182004b7f12a5",
                "1473bf04731e2ada96487e5bd4f41750fe0d5b4979f45669aae3467f631663a4")
        }.items():
            for name, digest in zip(("map.json", "walk.obj", "barriers.obj"), prior, strict=True):
                self.assertEqual(sha256(self.files[code+"/"+name]).hexdigest(), digest)
            row = json.loads(self.files[code+"/map.json"])
            points = list(row["actors"].values())
            for p in row["placements"]:
                points.extend([p["at"], *p["approaches"]])
            paths = [corridor((x-13,4-z,h-2),(x-13,4-z,h-2)) for x,h,z in points]
            walk = list(polygons(self.files[code+"/walk.obj"]))
            # The first and opposite corners span each planar 2 m cell, including ramps.
            centres = {}
            for tri in walk[::2]:
                xyz = tuple((u+v)/2 for u,v in zip(tri[0],tri[2]))
                centres[xyz[:2]] = xyz
            expected = {(2*i-12,3-2*j) for j,line in enumerate(row["deck"])
                        for i,mark in enumerate(line) if mark not in banks.BLOCKED}
            self.assertEqual(set(centres), expected)
            self.assertEqual(len(walk), 2*len(expected))
            for (x,y),a in centres.items():
                for q in ((x+2,y),(x,y+2)):
                    if q in centres:
                        paths.append(corridor(a,centres[q]))
            self.assertEqual(len(paths)-len(points), {"B06":138,"C01":108}[code])
            for item in row["placements"]:
                for x,h,z in item["approaches"]:
                    cell = (2*(x//2)-12,3-2*(z//2))
                    paths.append(corridor(centres[cell],(x-13,4-z,h-2)))
            for part in ("dressing","setpiece"):
                for face in polygons(self.files[code+"/"+part+".obj"]):
                    self.assertIsNone(obstruction(face,paths), (code,part,face))

    def test_return_to_host(self):
        scenes = {m['scene']:m for m in self.maps}
        invitations = [key for m in self.maps for key in m.get('invitations',[])]
        self.assertCountEqual(invitations,visits.STOPS.keys())
        for code,(beat,*_) in visits.STOPS.items():
            anchor = visits.WINDOWS[beat][0]
            self.assertIn(code,scenes[anchor]['invitations'])
            self.assertEqual(scenes[code]['next'],anchor)
            self.assertEqual(scenes[code]['phase'],scenes[anchor]['phase'])
        for day,next_day in [('A12','B01'),('B12','C01')]:
            self.assertEqual(scenes[day]['next'],next_day)

    def test_offline_handoff(self):
        from tempfile import TemporaryDirectory
        import handoff as h
        import session_fixture
        self.assertEqual(session_fixture.exercise(),14)
        self.assertEqual(h.PIN,self.digest)
        h.ROOT.mkdir(exist_ok=True)
        h.mesh.physical(h.ROOT)
        with TemporaryDirectory(dir=h.ROOT,prefix='handoff-') as d:
            root=Path(d)
            source=h.sub(root/'source')
            assets=h.sub(root/'assets')
            for name,data in self.files.items():
                if name=='bank.mtl' or name.startswith('A01/'):
                    (source/name).parent.mkdir(parents=True,exist_ok=True)
                    (source/name).write_bytes(data)
            src=source/'A01'
            dest=h.sub(assets/'A01')
            visual=h.mesh.export(src,h.sub(dest/'visual'))
            h.write(dest/'visual.json',visual)
            physics=h.contact.export(src,h.sub(dest/'contact'))
            self.assertEqual(visual['placement'],physics['position'])
            r=h.reg(self.maps[0],assets)
            self.assertEqual(r['starts'][0]['at'],r['actors']['L'])
            self.assertEqual(r['resources']['barrier']['cornerEdges'],0)
            self.assertEqual(r['resources']['barrier']['cornerJoins'],1)
            self.assertEqual(r['resources']['floor']['triangles'],130)
            self.assertEqual(r['transitions'][0]['toLevel'],'VW_Bank_A02')
            self.assertEqual(r['presentation']['profile'],r['presenter']['brief']['profile'])
            h.write(root/'inventory.json',h.inventory(root))
            pin=h.digest(root/'inventory.json')
            path=dest/'contact/VW_Walk.obj'
            path.write_bytes(path.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'changed files'):
                h.inspect(root.name,pin)
            with self.assertRaises(ValueError):
                h.inspect('../'+root.name,pin)
            with self.assertRaises(ValueError):
                h.reg(self.maps[0],assets)

    def test_cuts_and_registrations(self):
        import handoff as h
        import sight
        import staging
        goal=h.story(visits.build()[1],self.maps)
        self.assertEqual(goal.count('GameStarted("VW_Bank_'),52)
        self.assertEqual(goal.count('CharacterUsedItemTemplate('),1445)
        self.assertNotIn('GameStarted("VW_All52"',goal)
        count=0
        for layout in reaches.layouts():
            code=layout[0]['scene']
            row=next(m for m in self.maps if m['scene']==code)
            cue=staging.cue(row)
            self.assertIsNotNone(cue)
            self.assertGreaterEqual(len(cue['beats']),2)
            self.assertTrue(cue['seats'] and cue['fallback'])
            self.assertEqual(cue['profile'],h.perform.cue(code)['profile'])
            count+=sight.check(*banks.build(*layout))
            for beat in cue['beats']:
                self.assertTrue(beat['intent'] and beat['subtitle'] and beat['when'])
                self.assertGreater(beat['seconds'],0)
        self.assertEqual(set(staging.CUTS),set(h.perform.ROWS))
        import delivery
        lines=list(delivery.lines())
        self.assertEqual(len(lines),count)
        self.assertEqual(count,138)
        self.assertEqual(len({voice for _,_,_,voice,_ in lines}),17)
        for _,_,_,_,text in lines:
            self.assertRegex(text,r'^[A-Za-z]+(?:[,.!?]? [A-Za-z]+)*[.!?]?$')
            self.assertLessEqual(len(text),160)

    def test_private_cues_and_materials(self):
        import delivery
        import perform
        import cue_sounds as foley
        self.assertEqual(perform.PROFILES.keys(),perform.CAST.keys())
        self.assertEqual({p['sound'] for p in perform.PROFILES.values()},set(foley.KINDS))
        for row in self.maps:
            code=row['scene']
            profile=perform.cue(code)['direction']
            self.assertTrue(all(profile[k] for k in ('name','motive','diction','prosody')))
            self.assertTrue(.9<=profile['speed']<=1.1)
            for index in (0,1):
                self.assertIsNone(delivery.public_line(code,index))
                self.assertIsNone(delivery.public_line(code,index,shared='yes'))
                self.assertIsNone(delivery.public_line(code,index,shared=True))
                line=delivery.public_line(code,index,shared=True,present=True)
                if code in ('Z01','Z02'):
                    if index==0:
                        self.assertIsNone(line)
                    else:
                        self.assertEqual(line['speaker'],perform.SPEAKERS['crew'])
                    continue
                self.assertEqual(set(line),{'text','speaker','speed'})
                self.assertEqual(line['speaker'],perform.cue(code)['speaker'])
                self.assertNotIn(profile['motive'],line['text'])
                self.assertEqual(line['speed'],profile['speed'])
                if index==0:
                    self.assertEqual(line['text'],profile['fallback'])
            for index in (-1,True,99):
                self.assertIsNone(delivery.public_line(code,index,shared=True,present=True))
        self.assertIsNone(delivery.public_line('unknown',1,shared=True,present=True))
        sounds=set()
        for kind in foley.KINDS:
            for take in range(3):
                pcm=foley.samples(kind,take)
                self.assertEqual(len(pcm),foley.RATE*2)
                self.assertEqual(pcm,foley.samples(kind,take))
                self.assertNotIn(pcm,sounds)
                sounds.add(pcm)

    def test_contact_input_clearance(self):
        from collections import Counter
        from tempfile import TemporaryDirectory
        import handoff as h
        joined=fixes=inside=0
        h.ROOT.mkdir(exist_ok=True)
        h.mesh.physical(h.ROOT)
        with TemporaryDirectory(dir=h.ROOT) as d:
            for row in self.maps:
                src=h.sub(Path(d)/row['scene'])
                for k in ('walk.obj','barriers.obj','map.json'):
                    (src/k).write_bytes(self.files[src.name+'/'+k])
                out=h.sub(src/'contact')
                walk,walls=h.contact.export(src,out)['parts']
                pts,faces=h.contact.read(out/'VW_Barriers.obj',True)
                edges=Counter((f[i-1],f[i]) for f in faces for i in range(3))
                self.assertTrue(all(n==edges[b,a]==1 for (a,b),n in edges.items()))
                self.assertEqual(walls['sharedEdges'],0)
                self.assertEqual(walk['triangles'],self.files[src.name+'/walk.obj'].count(b'\nf '))
                if not walls['joins']:
                    continue
                joined+=1
                fixes+=len(walls['joins'])
                inside+=sum(all(b['max'][i]-b['min'][i]==.25 for i in (0,2)) for b in walls['joins'])
                # Top triangles occur in rectangular pairs. Their projections
                # cover the full height of each extruded obstacle.
                caps=set()
                for face in faces:
                    corners=[pts[k] for k in face]
                    if all(p[1]==4.5 for p in corners):
                        x,y,z=zip(*corners)
                        caps.add((min(x)+13,max(x)+13,min(z)+4,max(z)+4))
                self.assertTrue(caps)
                def clear(a,b):
                    l,r=sorted([a[0],b[0]])
                    t,u=sorted([a[1],b[1]])
                    self.assertTrue(l==r or t==u)
                    self.assertTrue(all(max(x-r,l-X,z-u,t-Z)>=.875 for x,X,z,Z in caps))
                cells,marks,stops=banks.routes(row['deck'],len(row['placements']))
                free={p for p,k in cells.items() if k in 'LRX.='}
                def centre(p):
                    return 2*p[0]+1,2*p[1]+1
                for p in free:
                    for q in banks.neighbours(p)&free:
                        clear(centre(p),centre(q))
                for item,options in zip(row['placements'],stops):
                    for x,_,z in item['approaches']:
                        p=(int(x//2),int(z//2))
                        self.assertIn(p,free)
                        clear(centre(p),(x,z))
                    for first,second in [('L','R'),('R','L')]:
                        # One visitor takes a stand while the other holds.
                        # The partner must reach a different side, then exit.
                        a,b=marks[first],marks[second]
                        choices=options & banks.flood(a,free-{b})
                        self.assertTrue(any((options & (reach:=banks.flood(b,free-{q}))) and
                                            marks['X'] in reach for q in choices if q!=marks['X']))
        self.assertEqual((joined,fixes,inside),(27,54,10))
