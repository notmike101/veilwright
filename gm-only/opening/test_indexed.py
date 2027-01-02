"""Small synthetic fixtures. No native software or data."""
from hashlib import sha256
from struct import pack
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'environments'))
import indexed

WALK = b'o VW_Walk\nv 0 0 1\nv 1 0 1\nv 0 0 2\nf 3 2 1\n'
SOLID = b'o VW_Barriers\nv 0 0 0\nv 1 0 0\nv 0 1 0\nv 0 0 1\nf 1 3 2\nf 1 2 4\nf 1 4 3\nf 2 3 4\n'


def spec(data,solid=False):
    return dict(hashes=dict(obj=sha256(data).hexdigest()),name='VW_Barriers' if solid else 'VW_Walk',
                walkOn=not solid,sharedEdges=0,vertices=4 if solid else 3,triangles=4 if solid else 1,
                min=[0,0,0] if solid else [0,0,1],max=[1,1,1] if solid else [1,0,2])


class IndexedTests(unittest.TestCase):
    def test_cooker_basis_and_winding(self):
        packet = indexed.build(WALK,spec(WALK))
        self.assertEqual(packet,pack('<4sII9f3I',b'VWX1',3,1,0,0,-2,1,0,-1,0,0,-1,0,1,2))
        for data in [packet[:-1],packet+b' ',b'F'+packet[1:],packet[:-12]+pack('<3I',0,2,1),
                     packet[:20]+pack('<f',2)+packet[24:],packet[:-4]+pack('<I',3)]:
            with self.subTest(bad=data),self.assertRaises(ValueError):
                indexed.verify(data,WALK,spec(WALK))

    def test_solid_and_open_shell(self):
        indexed.verify(indexed.build(SOLID,spec(SOLID,True)),SOLID,spec(SOLID,True))
        opened=SOLID.rsplit(b'f ',1)[0]
        with self.assertRaises(ValueError):
            indexed.build(opened,spec(opened,True)|dict(triangles=3))

    def test_source_validation(self):
        for data in [WALK.replace(b'3 2 1',bad) for bad in (b'1 2 3',b'3 2 0',b'3 2 2')]+[
            WALK.replace(b'v 1',b'v nan'),WALK.replace(b'v 1',b'v inf')]:
            with self.subTest(bad=data),self.assertRaises(ValueError):
                indexed.build(data,spec(data))
        for change in [dict(sharedEdges=1),dict(max=[2,2,2]),dict(walkOn=False),
                        dict(hashes=dict(obj='0'*64))]:
            with self.subTest(bad=change),self.assertRaises(ValueError):
                indexed.build(WALK,spec(WALK)|change)


if __name__=='__main__':
    unittest.main()
