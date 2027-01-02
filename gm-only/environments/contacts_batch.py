"""Build a verified set in a fresh, private output directory."""
import json
import re
import time
from hashlib import sha256
from indexed import build, verify, require


def stage(root, pin, output):
    start=time.monotonic()
    def read(rel, expected):
        path=root / rel
        require(path.resolve(strict=True)==path and path.stat().st_nlink==1,'link')
        data=path.read_bytes()
        require(sha256(data).hexdigest()==expected,'digest '+rel)
        return data
    inventory=json.loads(read('inventory.json',pin))
    def source(key): return read(key,inventory[key])
    levels=json.loads(source('bind/project.json'))['levels']
    require(len(levels)==52,'campaign coverage')
    pending={}
    results={}
    for code,level in sorted(levels.items()):
        require(re.fullmatch('[A-Z][0-9]{2}',code) and level=='VW_Bank_'+code,'scene')
        cfg=json.loads(source('bind/'+code+'.json'))
        folder='assets/'+code+'/contact/'
        physics=json.loads(source(folder+'physics.json'))
        require(physics['level']==cfg['level']==level and physics['axes']=='Y up, [x,z,-y]' and physics['unit']=='m','basis')
        for role,name,spec in zip(('floor','barrier'),('VW_Walk','VW_Barriers'),physics['parts'],strict=True):
            resource=cfg['resources'][role]
            require(resource['contact']==code+'/contact/'+name+'.obj' and name==spec['name'],'collision identity')
            require(resource['at']==physics['position']==[13,2,4] and resource['walkOn']==spec['walkOn'] and
                    resource['cornerEdges']==0 and resource['cornerJoins']==len(spec['joins']) and
                    resource['triangles']==spec['triangles'],'binding mismatch')
            obj=source(folder+name+'.obj')
            data=build(obj,spec)
            verify(data,obj,spec)
            key=code+'/'+name+'.vwx'
            pending[key]=(obj,spec,data)
            results[key]=dict(sha256=sha256(data).hexdigest(),source=spec['hashes']['obj'],physics=resource['physics'],
                              triangles=spec['triangles'],points=spec['vertices'],joins=len(spec['joins']),
                              minimum=spec['min'],maximum=spec['max'],size=len(data))
    require(len(pending)==len({x['physics'] for x in results.values()})==104,'coverage or duplicate')
    output.mkdir()
    for key,(obj,spec,data) in pending.items():
        path=output/key
        path.parent.mkdir(exist_ok=True)
        with path.open('xb') as dest: dest.write(data)
        loaded=path.read_bytes()
        require(loaded==data,'file readback')
        verify(loaded,obj,spec)
    receipt=json.dumps(results,sort_keys=True,indent=2).encode()
    (output/'manifest.json').write_bytes(receipt)
    print('seconds',time.monotonic()-start,'manifest',sha256(receipt).hexdigest())
    for name in ('VW_Walk','VW_Barriers'):
        rows=[v for k,v in results.items() if name in k]
        print(name,len(rows),{k:sum(row[k] for row in rows) for k in ('size','points','triangles','joins')},sum(bool(row['joins']) for row in rows))
