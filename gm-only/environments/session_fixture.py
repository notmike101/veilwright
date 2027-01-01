"""Offline acceptance fixture ONLY. No process or filesystem control."""
from dataclasses import dataclass, replace
from handoff import verify

LOGS={'editor/DefEd/'+p for p in ('log.txt','errors.txt','crimelog.txt','gold.log','network.log')}
IMAGE='synthetic/editor'
HASH='synthetic-pin'

@dataclass(frozen=True)
class Child:
    pid:int
    parent:int
    created:int
    session:int
    sid:str
    image:str=IMAGE
    digest:str=HASH

def trace(writers,steam,armed,window,closed,logs,previous,observed,current,restored,isolated):
    verify(isolated,'discovery precondition unproven')
    verify(len(writers)==1,'single launch')
    child=writers[0]
    verify(child.parent==steam.pid and child.created>armed>steam.created and child.pid!=steam.pid,'lineage')
    verify(child.session==steam.session!=0 and child.sid==steam.sid,'desktop user')
    verify(child.image==IMAGE and child.digest==HASH,'binary')
    verify(window==(child.pid,child.created,'visible project browser'),'window owner')
    verify(closed==(child.pid,child.created,'normal exit',0),'close evidence')
    verify(logs<=LOGS and previous.keys()==observed.keys()==current.keys()==restored.keys()==LOGS,'log scope')
    verify(current==observed and restored==previous,'changed after capture or rollback mismatch')

def exercise():
    steam=Child(40,1,1,2,'fixture','steam','synthetic')
    p=Child(80,40,3,2,'fixture')
    old={k:b'initial' for k in LOGS}
    now={k:b'' for k in LOGS}
    args=dict(writers=[p],steam=steam,armed=2,window=(80,3,'visible project browser'),
              closed=(80,3,'normal exit',0),logs=LOGS,previous=old,observed=now,current=now,restored=old,isolated=True)
    trace(**args)
    bad=[dict(writers=[replace(p,**kw)]) for kw in
         [dict(parent=41),dict(created=2),dict(session=0),dict(sid='foreign'),dict(image='other'),dict(digest='other')]]
    bad.extend([dict(isolated=False),dict(writers=[]),dict(writers=[p,p]),dict(window=(80,4,'visible project browser')),
                dict(closed=(80,3,'forced',0)),dict(logs=LOGS|{'editor/DefEd/other.log'}),dict(current=old),dict(restored=now)])
    for wrong in bad:
        try: trace(**{**args,**wrong})
        except ValueError: continue
        raise AssertionError(wrong)
    return len(bad)


if __name__=='__main__':
    print('Synthetic only: normal close and five exact restores accepted;',exercise(),'rejected')
