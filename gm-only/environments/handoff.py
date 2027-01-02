"""Offline split-level assembly. All UUIDs except source handles are proposed assignments."""
import argparse
import cue_sounds as foley
from hashlib import sha256
import shutil
from pathlib import Path
from uuid import uuid5, UUID
from tempfile import mkdtemp, TemporaryDirectory
from xml.etree import ElementTree as ET
import re, json
import banks, visits, bindings, day_one, cook, perform, mesh, contact, reaches, staging

ROOT = banks.HERE.parents[1]/'.local'
ENVIRONMENT_REVISION='315a0c0780afd45f4c96c396e27c5c31351bb579'
PIN='9d4f1d3018496b7b27d406d42a043089a0ba039d943159514f664386a3d8f33c'

def verify(ok,what):
    if not ok: raise ValueError(what)

def digest(p):
    mesh.physical(p)
    return sha256(p.read_bytes()).hexdigest()

def write(p,obj):
    with p.open('xb') as f:
        f.write((json.dumps(obj,indent=2,sort_keys=True)+'\n').encode())

def sub(p):
    p.mkdir()
    return p

MODULE='VWReach23'
NS=UUID('98a704f7-ebc0-495e-ab41-b60501268427')
FOLDER=MODULE+'_'+str(NS)
PUBLIC='Public/'+FOLDER
MOD='Mods/'+FOLDER
POS=[13,2,4]

def uid(key):
    return str(uuid5(NS,key))

def load(p):
    mesh.physical(p)
    return json.loads(p.read_bytes())

def textures(src,dest):
    # Preserve normalized UVs, repack with the historical PBR channel order and mip chain.
    from PIL import Image
    with TemporaryDirectory(dir=ROOT) as tmp:
        area=Path(tmp)
        for name in ('Color','Normal','RMH'):
            with Image.open(src/(name+'.png')) as im:
                verify(im.size==(640,1024) and im.mode=='RGB','atlas')
                im.resize((2560,2048),Image.Resampling.NEAREST).save(area/('VW_Workshop_'+name+'.png'))
        bindings.textures(dest,area)
    slots={}
    for slot,tag in [('basecolor','BM'),('normalmap','NM'),('physicalmap','PM')]:
        p=dest/('VW_Workshop_'+tag+'.dds')
        slots[slot]=dict(id=uid(slot),source=p.name,sha=digest(p),target=PUBLIC+'/Assets/Textures/VWReach_'+tag+'.dds')
    return dict(material=uid('PBR'),slots=slots,shader='Public/Shared/Assets/Materials/Base_PBR/Base_PBR.lsb')

def reg(row,assets):
    source=assets.parent/'source'
    code=row['scene']
    level=row['level']
    prefix=MOD+'/Levels/'+level
    vis=load(assets/code/'visual.json')
    physical=assets/code/'contact'
    info=load(physical/'physics.json')
    verify(info['level']==level and info['position']==vis['placement']==POS,'transform')
    models={}
    for part,entry in vis['meshes'].items():
        name=Path(entry['file']).stem
        verify(name=='VW_'+code+'_'+part.title(),'model')
        models[part]=dict(source=code+'/visual/'+entry['file'],id=uid(name),root=uid(name+'/root'),
            placement=uid(name+'/item'),target=PUBLIC+'/Assets/Models/'+name+'.GR2',
            objectID=name+'.'+name+'.0',material=uid('PBR'),physics=None,walkOn=False,at=POS)
    for p in cook.inputs(physical):
        walk=p['walkOn']
        part='floor' if walk else 'barrier'
        name='VW_'+code+'_'+part
        if not walk:
            models[part]=dict(root=uid(name+'/root'),placement=uid(name+'/item'),at=POS)
        models[part].update(physics=uid(name+'/physics'),walkOn=walk,contact=code+'/contact/'+p['name']+'.obj',
                            triangles=p['triangles'],cornerEdges=p['sharedEdges'],cornerJoins=len(p['joins']))
    verify(models['floor']['walkOn'] and not models['barrier']['walkOn'],'collision')
    actors=row['actors']
    # Reserve backup start slots on distinct flat accessible cells near the party.
    cells,_,_=banks.routes(row['deck'],len(row['controls']))
    possible=[]
    for (i,j),k in cells.items():
        if k!='.' or '=' in row['deck'][j]: continue
        z=round(2-row['drop']*sum('=' in r for r in row['deck'][:j]),4)
        possible.append([2*i+1,z,2*j+1])
    seats=[actors['L'],actors['R']]
    for seat in seats[:2]:
        extra=min(possible,key=lambda q: (q[1]!=seat[1],sum((a-b)**2 for a,b in zip(q,seat))))
        seats.append(extra)
        possible.remove(extra)
    starts=[dict(player=i,id=uid(code+'/start/'+str(i)),template='e1dd1fce-eb20-4824-b232-5a78344351b1',at=p)
            for i,p in enumerate(seats)]
    cue=perform.cue(code)
    cuts=staging.cue(row)
    verify(cuts and cuts['profile']==cue['profile'],'missing or wrong speaker')
    verify(perform.ROWS[code]['site']==row['site'],'cast location')
    proxy=bindings.FEMALE if cue['voiceRole'] in ('iri','pella','tenni','osh','bess') else bindings.MALE
    host=dict(id=uid(code+'/presenter'),template=proxy,brief=cue,
              sounds=[f"foley/{cue['direction']['sound']}-{i}.wav" for i in range(3)],
              at=actors['G'],role='local stand-in only; never transfer player membership')
    items=[]
    for item in row['placements']:
        path=Path(code)/'Items'/(item['id']+'.lsx')
        attrs={a.get('id'):a.get('value') for a in ET.parse(source/path).iter('attribute')}
        verify((attrs['LevelName'],attrs['MapKey'],attrs['TemplateName'])==(level,item['id'],day_one.TEMPLATE)
               and list(map(float,attrs['Position'].split()))==item['at']
               and list(map(float,attrs['RotationQuat'].split()))==item['rotation']
               and float(attrs['Scale'])==item['scale'],'item '+item['key'])
        items.append(dict(item,source=path.as_posix(),target=prefix+'/Items/'+item['id']+'.lsf'))
    out=[]
    for target in row.get('invitations',[]):
        anchor,condition=visits.WINDOWS[visits.STOPS[target][0]]
        verify(anchor==code,'invitation')
        out.append(dict(kind='offer',target=target,window=condition,check=target.lower()+'_enter'))
    if code=='A03':
        out.append(dict(kind='revisit',target='A02',window='A02 -Spliced -Stage -Post',check='fork'))
    if row['next']:
        out.append(dict(kind='return' if 'anchor' in row else 'continue',target=row['next']))
    for edge in out:
        edge.update(fromMark=actors['X'],toLevel='VW_Bank_'+edge['target'],carry=['world','L','R'],auto=False)
    return dict(level=level,scene=code,physical=prefix,gm=True,starts=starts,presenter=host,items=items,
                presentation=cuts,
                resources=models,transitions=out,actors=actors,
                lamps=[[round(13+x,4),round(2+z,4),round(4-y,4)] for x,y,z in row['lamps']],
                sun=row['sun'],minimapRequiredXZ=[0,0,26,20],probeCentre=[13,5,10],
                regenerate=['meta.lsb','Ai/aigrid.data','Ai/materialgrid.data','Vision/visiongrid.data',
                            'LightProbes','WorldMap/MiniMap.dds','thumbnail.png','templateThumbnail.png','banner.png'])

def story(original,levels):
    init='IF\nGameStarted("VW_All52", 1)\nTHEN\nPROC_VW_Open_Register();'
    verify(original.count(init)==1,'single level registration')
    return original.replace(init,'\n\n'.join(init.replace('VW_All52',r['level']) for r in levels))

def validate(rows,goal,original,plan):
    codes={r['scene']:r for r in rows}
    verify(len(codes)==len(rows)==52 and goal==story(original,rows),'story coverage')
    verify(goal.count('CharacterUsedItemTemplate(')==1445,'rules')
    matches=re.findall(r'^DB_VW_Open_Key\("([^"]+)", "([^"]+)"\);$',goal,re.M)
    controls=[(p['id'],p['key']) for r in rows for p in r['items']]
    verify(sorted(matches)==sorted(controls) and len(set(matches))==369,'bindings')
    ids=[k for k,_ in controls]
    reachable={'A01'}
    for _ in rows:
        reachable|={e['target'] for c in reachable for e in codes[c]['transitions']}
    verify(reachable==codes.keys(),'orphan')
    for r in rows:
        code=r['scene']
        verify(r['level']=='VW_Bank_'+code and r['items'] and len(r['starts'])==4,'level')
        ids.extend(p['id'] for p in r['starts']+[r['presenter']])
        points=[p['at'] for p in r['starts']+[r['presenter']]+r['items']]+[r['actors']['X']]
        verify(len(set(map(tuple,points)))==len(points),'overlap')
        for v in r['resources'].values():
            verify(v['at']==POS,'offset')
            ids.extend(v[k] for k in ('id','root','placement','physics') if v.get(k))
        for e in r['transitions']:
            target=codes[e['target']]
            verify(e['toLevel']==target['level'] and not e['auto'],'handoff')
            if e['kind']=='offer':
                verify(any(back['kind']=='return' and back['target']==code for back in target['transitions']),'return')
            if 'check' in e:
                verify(e['check'] in [p['key'] for p in target['items']],'remote handle')
    for row in plan['scenes']:
        code=row['scene']
        r=codes[code]
        verify([p['key'] for p in r['items']]==row['controls'],'wrong level handles')
        verify([e['target'] for e in r['transitions'] if e['kind'] in ('continue','return')]==
               ([row['next']] if row['next'] else []),'order')
        verify(r['presenter']['brief']==perform.cue(code),'cast drift')
        verify([s['player'] for s in r['starts']]==list(range(4)),'slot order')
        verify([p['at'] for p in r['starts'][:2]]==[r['actors'][k] for k in 'LR'],'slot identity')
        verify(r['resources']['floor']['walkOn'] and not r['resources']['barrier']['walkOn'],'contact')
    verify(len(set(ids))==len(ids)==1305,'id collision or missing resource')
    verify(all(not r['resources']['barrier']['cornerEdges'] for r in rows),'open seam')
    verify(all(len(r['presentation']['beats'])>=2 for r in rows),'missing performance')
    return len(ids)


def rehearsal(folder,assets):
    from collections import Counter
    from copy import deepcopy
    source_path=folder.parent/'source'
    plan,original=visits.build()
    goal=(folder/'VWReach23.txt').read_text(encoding='utf8')
    records=[load(folder/(r['scene']+'.json')) for r in plan['scenes']]
    total=validate(records,goal,original,plan)
    current={r['scene']:r for r in records}
    verify(set(current)==set(perform.ROWS),'book')
    for code,row in current.items():
        source=load(source_path/code/'map.json')
        verify(row==reg(source,assets),'readback '+code)
        for p in row['starts']:
            x,h,z=p['at']
            i,j=x//2,z//2
            grid=source['deck']
            verify(grid[j][i] in 'LR.' and '=' not in grid[j],'slot blocked')
            verify(abs(h-2+source['drop']*sum('=' in line for line in grid[:j]))<.00001,'grade')
    core=[r['scene'] for r in plan['scenes'] if 'anchor' not in r]
    profiles=set()
    for start in (0,1):
        for optional in (False,True):
            visited=[]
            for n,code in enumerate(core):
                r=current[code]
                visited.append(code)
                profiles.add(r['presenter']['brief']['profile'])
                if optional:
                    for e in r['transitions']:
                        if e['kind'] not in ('offer','revisit'):continue
                        away=current[e['target']]
                        visited.append(away['scene'])
                        profiles.add(away['presenter']['brief']['profile'])
                        verify(any(b['target']==code for b in away['transitions']),'lost return')
                        verify(e['check'] in [p['key'] for p in away['items']],'entry key')
                        for member in (start,1-start):
                            verify(r['starts'][member]['player']==away['starts'][member]['player']==member,'seat drift')
                verify([e['target'] for e in r['transitions'] if e['kind']=='continue']==core[n+1:n+2],'cut')
            verify(set(visited)==(set(current) if optional else set(core)),'unvisited')
    verify(profiles==perform.CAST.keys(),'profiles')
    def reject(label,fn=None,g=goal):
        bad=deepcopy(records)
        if fn: fn(bad)
        try: validate(bad,g,original,plan)
        except ValueError: return
        raise RuntimeError('accepted '+label)
    reject('old level',g=original)
    reject('missing registration',g=goal.replace('VW_Bank_A01','VW_Bank_A02'))
    reject('offset',lambda r:r[0]['resources']['floor'].update(at=[26,4,8]))
    reject('duplicate',lambda r:r[0]['presenter'].update(id=r[1]['presenter']['id']))
    reject('lost return',lambda r:r[-1].update(transitions=[]))
    reject('swap',lambda r:r[0]['starts'].reverse())
    reject('barrier',lambda r:r[0]['resources']['barrier'].update(walkOn=True))
    reject('cast',lambda r:r[2]['presenter'].update(brief=r[3]['presenter']['brief']))
    reject('keys',lambda r:r[1]['items'].reverse())
    print('identities',total,'briefs',len(profiles),'routes 4 negatives 9')
    print('edges',Counter(e['kind'] for r in records for e in r['transitions']))
    print('visual triangles',sum(load(assets/r['scene']/'visual.json')['triangles'] for r in records))
    print('shots',sum(len(r['presentation']['beats']) for r in records))
    print('corner joins',sum(r['resources']['barrier']['cornerJoins'] for r in records))
    print('goal',digest(folder/'VWReach23.txt'))
    print('bytes',sum(f.stat().st_size for p in (assets,folder) for f in p.rglob('*') if f.is_file()))


def inventory(folder):
    return {p.relative_to(folder).as_posix():digest(p)
            for p in sorted(folder.rglob('*')) if p.is_file()}


def build():
    import PIL  # Fail before allocating when the optional image dependency is missing.
    verify(__debug__ and shutil.disk_usage(ROOT).free>512*1024**2,'space or assertions')
    root=Path(mkdtemp(dir=ROOT,prefix='handoff-'))
    print(root,flush=True)
    source=sub(root/'source')
    assets=sub(root/'assets')
    folder=sub(root/'bind')
    for name,data in banks.sources(reaches.layouts):
        path=source/name
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open('xb') as out:
            out.write(data)
    write(source/'hashes.json',inventory(source))
    verify(digest(source/'hashes.json')==PIN,'source version')
    mesh.atlas(source/'bank.mtl',sub(assets/'textures'))
    plan,original=visits.build()
    rows=[]
    for scene in plan['scenes']:
        src=source/scene['scene']
        dest=sub(assets/src.name)
        visual=mesh.export(src,sub(dest/'visual'))
        physics=contact.export(src,sub(dest/'contact'))
        verify(visual['placement']==physics['position']==POS,'origin')
        write(dest/'visual.json',visual)
        rows.append(reg(load(src/'map.json'),assets))
    goal=story(original,rows)
    total=validate(rows,goal,original,plan)
    foley.export(sub(assets/'foley'))
    write(assets/'receipt.json',inventory(assets))
    mat=textures(assets/'textures',sub(folder/'dds'))
    (folder/'VWReach23.txt').write_bytes(goal.encode())
    for row in rows:
        write(folder/(row['scene']+'.json'),row)
    write(folder/'project.json',dict(environmentRevision=ENVIRONMENT_REVISION,manifest=PIN,
         assets=digest(assets/'receipt.json'),folder=FOLDER,
         scope='offline assignments only; editor must reconcile actual IDs',physicalRoots=[p+'/'+FOLDER for p in
         ['Mods','Public','Projects','Editor/Mods']],dependencies=['Shared','GameMaster'],material=mat,
         identifiers=total,levels={r['scene']:r['level'] for r in rows}))
    write(root/'inventory.json',inventory(root))
    return root.name,digest(root/'inventory.json')


def inspect(name,pin):
    verify(re.fullmatch(r'handoff-[a-z0-9_]+',name) and re.fullmatch('[a-f0-9]{64}',pin),'expected run basename and hash')
    root=mesh.physical(ROOT/name)
    receipt=root/'inventory.json'
    verify(root.is_dir() and digest(receipt)==pin,'unrecognized run')
    actual=inventory(root)
    del actual['inventory.json']
    verify(actual==load(receipt),'changed files')
    source={k[7:]:v for k,v in actual.items() if k.startswith('source/')}
    verify(source.pop('hashes.json',None)==PIN and source==load(root/'source/hashes.json'),'source mismatch')
    assets={k[7:]:v for k,v in actual.items() if k.startswith('assets/')}
    project=load(root/'bind/project.json')
    verify(assets.pop('receipt.json',None)==project['assets'] and
           assets==load(root/'assets/receipt.json'),'asset mismatch')
    rehearsal(root/'bind',root/'assets')
    print('Verified offline',name,pin)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',nargs=2,metavar=('RUN','SHA256'))
    args=parser.parse_args()
    ROOT.mkdir(exist_ok=True)
    mesh.physical(ROOT)
    inspect(*(args.verify or build()))
