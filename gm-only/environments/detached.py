"""Validate licensed local inputs and read back a detached DE resource tree."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import struct
from tempfile import mkdtemp
from xml.etree import ElementTree as ET

import contacts_batch
import indexed
from indexed import require

ROOT = Path(__file__).resolve().parents[2] / '.local'
ID = r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}'
ROLES = ('floor', 'dressing', 'setpiece')
FIXTURES = {'module.lsx', 'project.lsx'} | {s+'.lsf' for s in
    ('material','visual','root','lever','male','female','BM','NM','PM',
     'start0','start1','start2','start3')}


def physical(p):
    require(p.resolve(strict=True) == p and not p.is_junction() and not p.is_symlink()
            and (p.is_dir() or p.stat().st_nlink == 1), 'redirected or shared input')
    return p


def digest(p):
    return sha256(physical(p).read_bytes()).hexdigest()


def unique(pairs):
    result = {}
    for k,v in pairs:
        require(k not in result, 'duplicate field')
        result[k] = v
    return result


def load(p):
    return json.loads(physical(p).read_bytes(), object_pairs_hook=unique)


def one(tree, name):
    node, = tree.findall(".//node[@id='"+name+"']")
    return node


def attrs(node):
    return unique((a.attrib['id'], a.get('value')) for a in node.findall('attribute'))


def expect(values, **wanted):
    for k,v in wanted.items():
        require(values[k] == str(v), 'mismatch: '+k)


def fixtures(folder, pin, names):
    receipt = folder/'files.json'
    require(digest(receipt) == pin, 'fixture pin')
    files = load(receipt)
    require({p.name for p in folder.iterdir()} == names | {'files.json'}, 'unexpected fixture')
    require(set(files) == names and len(set(k.casefold() for k in files)) == len(files), 'fixture roles')
    for k,h in files.items():
        require(re.fullmatch(r'[A-Za-z0-9_-]+\.(lsx|lsf|GR2)',k) and digest(folder/k)==h, 'fixture file')


def identity(folder):
    module,project = [ET.parse(folder/(k+'.lsx')) for k in ('module','project')]
    for doc in module,project:
        expect(doc.find('version').attrib, major=3,minor=6,revision=6,build=0)
    info = attrs(one(module,'ModuleInfo'))
    name,uid = info['Name'],info['UUID']
    require(re.fullmatch('[A-Za-z][A-Za-z0-9]{0,31}',name) and re.fullmatch(ID,uid),'module identity')
    expect(info, Folder=name+'_'+uid, Type='Add-on',Version=268435456)
    expect(attrs(one(module,'Target')), Object='GM')
    expect(attrs(one(module,'ModuleShortDesc')), Folder='GameMaster',
           UUID='00550ab2-ac92-410c-8d94-742f7629de0e',Version=271587865)
    project_info = attrs(one(project,'root'))
    expect(project_info, Module=uid, Name=name, Type='Add-on')
    require(re.fullmatch(ID,project_info['UUID']) and project_info['UUID']!=uid,'project identity')
    return info['Folder']


def inputs(args):
    import handoff
    import convert
    physical(ROOT)
    require(__debug__, 'do not disable input validation')
    for name in args.handoff,args.fixtures:
        require(re.fullmatch('[a-zA-Z0-9_-]+',name),'private directory basename')
    kit,source = [physical(ROOT/name) for name in (args.handoff,args.fixtures)]
    tools = physical(Path(args.tools).absolute())
    handoff.inspect(kit.name,args.inventory)
    project = load(kit/'bind/project.json')
    plans,_ = handoff.visits.build()
    scenes = [x['scene'] for x in plans['scenes']]
    rows = [load(kit/'bind'/(c+'.json')) for c in scenes]
    names = set(FIXTURES)
    for c,row in zip(scenes,rows,strict=True):
        require(row['scene']==c and row['level']=='VW_Bank_'+c,'scene')
        require(set(row['resources'])==set(ROLES)|{'barrier'},'roles')
        require(all(x['kind']=='item' and x['template']==handoff.day_one.TEMPLATE
                    for x in row['items']),'control type')
        for role in ROLES:
            name = 'VW_'+c+'_'+role.title()
            require(row['resources'][role]['source']==c+'/visual/'+name+'.dae','source')
            names.add(name+'.GR2')
        ids = [o['id'] for o in row['items']+row['starts']+[row['presenter']]]
        for r in row['resources'].values():
            ids.extend(r[k] for k in ('id','placement','root','physics') if r.get(k))
        require(all(re.fullmatch(ID,i) for i in ids),'identifier')
    require(project['material']['material']==handoff.uid('PBR'),'material')
    for slot,tag in [('basecolor','BM'),('normalmap','NM'),('physicalmap','PM')]:
        expect(project['material']['slots'][slot],id=handoff.uid(slot),source='VW_Workshop_'+tag+'.dds')
    fixtures(source,args.pin,names)
    folder = identity(source)
    tool = convert.verified_tool(tools)
    require(shutil.disk_usage(ROOT).free > 2**30,'disk')
    work = Path(mkdtemp(prefix='detached-',dir=ROOT))
    plan = dict(folder=folder,scenes=scenes,tools=str(tool.parent),kit=str(kit),source=str(source),inventory=args.inventory,fixtures=args.pin)
    (work/'plan.json').write_text(json.dumps(plan),encoding='utf8')
    contacts_batch.stage(kit,args.inventory,work/'contacts')
    print(work)


def geometry(path, source, spec):
    import convert
    original = convert.streams(ET.parse(source),source.stem)
    raw = path.read_bytes()
    require(len(raw)==96*spec['triangles'] and digest(source)==spec['sha256'],'triangle count or DAE')
    lo,hi = [float('inf')]*3,[float('-inf')]*3
    for r,p,n,t in zip(struct.iter_unpack('<8f',raw),original['VERTEX'],original['NORMAL'],
                       original['TEXCOORD'],strict=True):
        for actual,expected,limit in ((r[:3],p,2e-6),(r[3:6],n,.005),((r[6],1-r[7]),t,.0007)):
            require(all(abs(a-b)<=limit for a,b in zip(actual,expected,strict=True)), 'ordered corners')
        require((int(5*r[6]),int(8*(1-r[7])))==(int(5*t[0]),int(8*t[1])),'atlas tile')
        for i in range(3):
            lo[i],hi[i] = min(lo[i],r[i]),max(hi[i],r[i])
    for i,(a,b) in enumerate(spec['bounds']):
        require(abs(lo[i]-a)<1e-5 and abs(hi[i]-b)<1e-5,'bounds')


def story(rows, goal, actual):
    keys = {(row['level'],item['id']):item['key'] for row in rows for item in row['items']}
    pairs = re.findall(r'^DB_VW_Open_Key\("([^"]+)", "([^"]+)"\);$',goal,re.M)
    require(actual==keys and sorted(pairs)==sorted((i,k) for (_,i),k in keys.items()),'missing or relocated control')
    require(goal.count('CharacterUsedItemTemplate(')==1445 and len(keys)==369,'story counts')


def transform(node, row, level, kind):
    a = attrs(node)
    expect(a,MapKey=row['id'],LevelName=level,TemplateName=row['template'],Type=kind)
    t = attrs(one(node,'Transform'))
    for k,expected in [('Position',row['at']),('RotationQuat',row.get('rotation',[0,0,0,1])),
                       ('Scale',[row.get('scale',1)])]:
        require(all(abs(float(x)-y)<1e-5 for x,y in zip(t[k].split(),expected,strict=True)),k)
    if kind != 'character' or node.find(".//node[@id='LayerList']") is not None:
        expect(attrs(one(one(node,'Layers'),'Object')),MapKey=level)
    return a


def verify_contacts(contact,pending,kit,work):
    require(len(contact)==len(pending) and
            unique((v['physics'],k) for k,v in contact.items())==pending,'physics references')
    for key,rel in pending.items():
        code,filename = rel.split('/')
        shape = filename.removesuffix('.vwx')
        area = kit/'assets'/code/'contact'
        spec, = [s for s in load(area/'physics.json')['parts'] if s['name']==shape]
        entry = contact[rel]
        path = physical(work/'contacts'/rel)
        require(entry['physics']==key and entry['source']==spec['hashes']['obj']
                and entry['sha256']==digest(path),'contact identity')
        indexed.verify(path.read_bytes(),physical(area/(shape+'.obj')).read_bytes(),spec)


def audit(work):
    import handoff
    require(work.parent==ROOT and work.name.startswith('detached-'),'workspace')
    job = load(work/'plan.json')
    kit = physical(Path(job['kit']))
    require(kit.parent==ROOT and re.fullmatch('handoff-[a-z0-9_]+',kit.name),'handoff')
    require(digest(kit/'inventory.json')==job['inventory'],'changed handoff')
    inventory_pin = load(kit/'inventory.json')
    for key,h in inventory_pin.items():
        if key.startswith(('bind/','assets/')):
            require(not any(p in ('','.','..') for p in key.split('/')) and not re.search(r'[:\\]',key)
                    and digest(kit/key)==h,'changed input')
    folder = job['folder']
    require(re.fullmatch('[A-Za-z][A-Za-z0-9]{0,31}_'+ID,folder),'module')
    raw = physical(work/'fragments')
    decoded = physical(work/'decode')
    public = 'Public/'+folder
    bank = public+'/Content/Assets/[PAK]_'+folder.split('_')[0]
    expected = set()
    evidence = set()
    controls = {}
    pending = {}
    def resource(prefix,key,region):
        require(re.fullmatch(ID,key),'resource id')
        rel = prefix+'/'+key+'.lsf'
        name = key+'.lsx'
        require(rel not in expected and name not in evidence,'duplicate')
        expected.add(rel)
        evidence.add(name)
        doc = ET.parse(physical(decoded/name))
        require(doc.find('region').get('id')==region,'wrong bank')
        if region=='Templates':
            return one(doc,'GameObjects')
        node = one(doc,'Resource')
        expect(attrs(node),ID=key)
        return node

    material = load(kit/'bind/project.json')['material']
    mat = resource(bank,material['material'],'MaterialBank')
    expect(attrs(mat),SourceFile=material['shader'])
    slots = unique((a['ParameterName'],a['ID']) for a in map(attrs,mat.findall(
        ".//node[@id='Texture2DParameters']")) if a['Enabled']=='True')
    require(slots=={k:v['id'] for k,v in material['slots'].items()},'texture slots')
    for slot,key in slots.items():
        tex = attrs(resource(bank,key,'TextureBank'))
        name = 'VWReach_'+material['slots'][slot]['source'][-6:-4]
        path = public+'/Assets/Textures/'+name+'.dds'
        expect(tex,Name=name,Template=name,SourceFile=path,Streaming=False,SRGB=slot=='basecolor')
        expected.add(path)
        require(digest(raw/path)==material['slots'][slot]['sha'] and
                struct.unpack_from('<II',(raw/path).read_bytes(),12)==(1024,1024),'DDS')
    rows = []
    for code in job['scenes']:
        require(re.fullmatch('[A-Z][0-9]{2}',code),'scene')
        row = load(kit/'bind'/(code+'.json'))
        rows.append(row)
        level = 'VW_Bank_'+code
        require(row['level']==level,'level')
        prefix = f'Mods/{folder}/Levels/{level}/'
        def placed(item,kind):
            node = resource(prefix+kind.title()+'s',item['id'],'Templates')
            return transform(node,item,level,kind)
        for p in row['starts']:
            expect(placed(p,'trigger'),Player=p['player'],Team=0)
        expect(placed(row['presenter'],'character'),IsPlayer=False,IsGlobal=False)
        for p in row['items']:
            expect(placed(p,'item'),CanBeMoved=False,CanBePickedUp=False,DisplayName=p['label'])
            controls[level,p['id']]=p['key']
        area = kit/'assets'/code
        spec = load(area/'visual.json')['meshes']
        for role,p in row['resources'].items():
            placed(dict(id=p['placement'],template=p['root'],at=p['at']),'item')
            root = attrs(resource(public+'/RootTemplates',p['root'],'Templates'))
            expect(root,MapKey=p['root'],Type='item',VisualTemplate=p.get('id',''),
                   PhysicsTemplate=p['physics'] or '')
            if p['physics']:
                expect(root,WalkOn=role=='floor')
                name = 'VW_Walk' if role=='floor' else 'VW_Barriers'
                pending[p['physics']]=code+'/'+name+'.vwx'
            if role in ROLES:
                name = 'VW_'+code+'_'+role.title()
                path = public+'/Assets/Models/'+name
                v = resource(bank,p['id'],'VisualBank')
                expect(attrs(v),Name=name,SourceFile=path+'.GR2',Template=path+'.'+name+'.0')
                expect(attrs(one(v,'Objects')),MaterialID=material['material'],ObjectID=p['objectID'])
                expected.add(path+'.GR2')
                evidence.add(name+'.corners')
                geometry(physical(decoded/(name+'.corners')),area/'visual'/(name+'.dae'),spec[role])
    goal = physical(kit/'bind/VWReach23.txt')
    story(rows,goal.read_text(encoding='utf8'),controls)
    require(len(rows)==52 and len(pending)==104,'coverage')
    def inventory(base,names):
        result = {f.relative_to(base).as_posix():digest(f) for f in base.rglob('*') if f.is_file()}
        require(set(result)==names and len(set(k.casefold() for k in names))==len(names),'inventory')
        return result
    files = inventory(raw,expected)
    semantic = inventory(decoded,evidence)
    require(semantic==load(work/"evidence.json"),"stale decode evidence")
    semantic.update({k:v for k,v in files.items() if not k.endswith('.lsf')})
    contact = load(work/'contacts/manifest.json')
    verify_contacts(contact,pending,kit,work)
    semantic.update(inventory(work/'contacts',set(contact)|{'manifest.json'}))
    seals = load(work/'emitted.json')
    require(seals==files,'stale native fragments')
    receipt = dict(release=False,inputs=job['inventory'],fixtures=job['fixtures'],missingPhysics=pending,files=files,decoded=semantic,
                   signature=sha256(json.dumps(semantic,sort_keys=True).encode()).hexdigest(),
                   sourceGoal=digest(goal),controls=len(controls))
    handoff.write(work/'inspection.json',receipt)
    print('Verified fragments',len(files),'controls',len(controls),'semantic',receipt['signature'])



def main():
    parser = argparse.ArgumentParser()
    for flag in ('handoff','inventory','fixtures','pin','tools','audit'):
        parser.add_argument('--'+flag)
    args=parser.parse_args()
    if not args.audit and not all([args.handoff,args.inventory,args.fixtures,args.pin,args.tools]):
        parser.error('all inputs required')
    if args.audit:
        audit(physical(Path(args.audit)))
    else:
        inputs(args)

if __name__ == '__main__':
    main()
