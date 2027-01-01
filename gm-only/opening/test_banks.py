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
    digest = '2b589aec42970be821c8fac787236dff648f56d90bee6a9f994fe4a1e3c642df'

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
            self.assertEqual(r['resources']['barrier']['cornerEdges'],1)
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
            if code not in ('A01','A02','A03','A04'):
                self.assertIsNone(cue)
                continue
            self.assertEqual(cue['profile'],h.perform.cue(code)['profile'])
            count+=sight.check(*banks.build(*layout))
            for beat in cue['beats']:
                self.assertTrue(beat['intent'] and beat['subtitle'] and beat['when'])
                self.assertGreater(beat['seconds'],0)
        self.assertEqual(count,14)
        import delivery
        lines=list(delivery.lines())
        self.assertEqual(len(lines),count)
        self.assertEqual(len({voice for _,_,_,voice,_ in lines}),4)
        for _,_,_,_,text in lines:
            self.assertRegex(text,r'^[A-Za-z]+(?:[,.!?]? [A-Za-z]+)*[.!?]?$')
            self.assertLessEqual(len(text),160)
