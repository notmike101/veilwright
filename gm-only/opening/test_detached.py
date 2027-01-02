"""Synthetic readback checks. No game, licensed files or private tools."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'environments'))
import detached


class TestDetached(unittest.TestCase):
    def test_hash_and_roles(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            f = folder/'root.lsf'
            f.write_bytes(b'synthetic')
            files = folder/'files.json'
            files.write_text(json.dumps({f.name: detached.digest(f)}))
            pin = detached.digest(files)
            detached.fixtures(folder,pin,{f.name})
            self.assertRaises(ValueError,detached.fixtures,folder,'0'*64,{f.name})
            self.assertRaises(ValueError,detached.fixtures,folder,pin,{'other.lsf'})
            f.write_bytes(b'changed')
            self.assertRaises(ValueError,detached.fixtures,folder,pin,{f.name})
            for bad in ('../root.lsf','sub/file.lsf','x:stream.lsf'):
                files.write_text(json.dumps({bad: detached.digest(f)}))
                self.assertRaises(ValueError,detached.fixtures,folder,detached.digest(files),{bad})
            files.write_text('{"x": 1, "x": 2}')
            self.assertRaises(ValueError,detached.load,files)

    def test_membership_and_pose(self):
        node = ET.Element('node')
        def add(n,**values):
            for k,v in values.items():
                ET.SubElement(n,'attribute',id=k,value=v)
        add(node,MapKey='fixture',LevelName='A',TemplateName='test',Type='item')
        t = ET.SubElement(node,'node',id='Transform')
        add(t,Position='0 1 2',RotationQuat='0 0 0 1',Scale='0.78')
        layer = ET.SubElement(ET.SubElement(node,'node',id='Layers'),'node',id='Object')
        add(layer,MapKey='A')
        row = dict(id='fixture',template='test',at=[0,1,2],scale=.78)
        detached.transform(node,row,'A','item')
        for change in (dict(template='other'),dict(id='other'),dict(scale=1),
                       dict(at=[1,1,2]),dict(rotation=[0,0,1,0])):
            self.assertRaises(ValueError,detached.transform,node,row|change,'A','item')
        layer[0].set('value','B')
        self.assertRaises(ValueError,detached.transform,node,row,'A','item')
        add(layer,MapKey='A')
        self.assertRaises(ValueError,detached.attrs,layer)

    def test_control_scope(self):
        items=[dict(id=str(i),key='key'+str(i)) for i in range(369)]
        rows=[dict(level='A',items=items)]
        keys={('A',p['id']):p['key'] for p in items}
        goal=''.join(f'DB_VW_Open_Key("{i}", "key{i}");\n' for i in range(369))
        goal+='CharacterUsedItemTemplate()\n'*1445
        detached.story(rows,goal,keys)
        self.assertRaises(ValueError,detached.story,rows,goal.split('\n',1)[1],keys)
        self.assertRaises(ValueError,detached.story,rows,goal.rsplit('\n',2)[0],keys)
        self.assertRaises(ValueError,detached.story,rows,goal+goal,keys)
        keys['B','1']=keys.pop(('A','1'))
        self.assertRaises(ValueError,detached.story,rows,goal,keys)

    def test_module_pair(self):
        uid='00000000-0000-0000-0000-000000000001'
        def section(doc,kind,**values):
            node=ET.SubElement(doc,'node',id=kind)
            for k,v in values.items():
                ET.SubElement(node,'attribute',id=k,value=v)
            return node
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            module,project=ET.Element('save'),ET.Element('save')
            for doc in module,project:
                ET.SubElement(doc,'version',major='3',minor='6',revision='6',build='0')
            section(module,'ModuleInfo',Name='Example',Folder='Example_'+uid,UUID=uid,
                    Type='Add-on',Version='268435456')
            section(module,'Target',Object='GM')
            dep=section(module,'ModuleShortDesc',Folder='GameMaster',
                        UUID='00550ab2-ac92-410c-8d94-742f7629de0e',Version='271587865')
            link=section(project,'root',Module=uid,Name='Example',Type='Add-on',UUID=uid[:-1]+'2')
            def check():
                for doc,filename in [(module,'module.lsx'),(project,'project.lsx')]:
                    ET.ElementTree(doc).write(folder/filename)
                return detached.identity(folder)
            self.assertEqual(check(),'Example_'+uid)
            for node,field in [(dep,'Version'),(dep,'UUID'),(link,'Module')]:
                a=node.find("attribute[@id='"+field+"']")
                old=a.get('value')
                a.set('value','0')
                self.assertRaises(ValueError,check)
                a.set('value',old)
            section(module,'Target',Object='Story')
            self.assertRaises(ValueError,check)

    def test_rehashed_contact_cannot_replace_source(self):
        import indexed
        from test_indexed import WALK, spec
        with TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            area=root/'assets/A01/contact'
            area.mkdir(parents=True)
            shape=spec(WALK)
            (area/'VW_Walk.obj').write_bytes(WALK)
            (area/'physics.json').write_text(json.dumps(dict(parts=[shape])))
            name='A01/VW_Walk.vwx'
            packet=root/'contacts'/name
            packet.parent.mkdir(parents=True)
            packet.write_bytes(indexed.build(WALK,shape))
            pending={'fixture':name}
            entry=dict(physics='fixture',source=shape['hashes']['obj'],sha256=detached.digest(packet))
            contacts={name:entry}
            detached.verify_contacts(contacts,pending,root,root)
            with self.assertRaises(ValueError):
                detached.verify_contacts(contacts|{'alias':entry},pending,root,root)
            packet.write_bytes(packet.read_bytes()[:-4])
            entry['sha256']=detached.digest(packet)
            with self.assertRaises(ValueError):
                detached.verify_contacts(contacts,pending,root,root)
