"""Public cue selection and optional silent CPU timing. Never send the GM brief."""
from pathlib import Path
from time import perf_counter
import argparse
import sys

import perform
import staging

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import speech


def public_line(scene, number, *, shared=False, present=False):
    """The GM must confirm this exact beat was observed by both players.

    Zero requests the role's neutral prompt. Unknown or private events stay silent.
    """
    if shared is not True or type(number) is not int or scene not in staging.CUTS:
        return None
    role,_,_,beats=staging.CUTS[scene]
    if not 0<=number<=len(beats) or perform.ROWS[scene]['role']!=role:
        return None
    if present is not True:
        return None
    # The subject of these investigations is elsewhere. A witness may
    # describe a visible change but must never speak on the subject's behalf.
    if role!=perform.voice_role(scene) and not number:
        return None
    role=perform.voice_role(scene)
    profile=perform.PROFILES[role]
    text=beats[number-1][-1] if number else profile['fallback']
    return dict(text=text,speaker=perform.SPEAKERS[role],speed=profile['speed'])


def lines():
    for scene,(_,_,_,beats) in staging.CUTS.items():
        for i,(_,seconds,_,_,_,_,_) in enumerate(beats,1):
            line=public_line(scene,i,shared=True,present=True)
            yield scene,i,seconds,line['speaker'],line['text']


class Finished(Exception):
    pass


class Timing:
    def __init__(self,repeat):
        self.queue=[]
        seen=set()
        for scene,i,seconds,voice,_ in lines():
            if voice not in seen and public_line(scene,0,shared=True,present=True):
                seen.add(voice)
                self.queue.extend([(scene,0,5)]*repeat)
            self.queue.append((scene,i,seconds))
        self.remaining=iter(self.queue)
        self.count=self.late=self.skipped=0

    def recv(self):
        row=next(self.remaining,None)
        if row is None:
            raise Finished
        self.scene,self.index,self.limit=row
        line=public_line(self.scene,self.index,shared=True,present=True)
        self.start=perf_counter()
        return line['speaker'],line['text'],line['speed']

    def send(self,result):
        elapsed=perf_counter()-self.start
        if result is None:
            self.skipped+=1
            print(self.scene,self.index,'subtitle only',flush=True)
            return
        rate,pcm=result
        duration=len(pcm)/(2*rate)
        late=elapsed+duration>self.limit
        self.count+=1
        self.late+=late
        print(self.scene,self.index,'generate %.3fs, speech %.3fs, shot %ds' %
              (elapsed,duration,self.limit),'subtitle first' if late else 'fits',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models',type=Path,default=speech.ROOT)
    parser.add_argument('--repeat-prompts',type=int,choices=(1,2),default=1)
    args=parser.parse_args()
    speech.ROOT=args.models.resolve(strict=True)
    timing=Timing(args.repeat_prompts)
    try:
        speech.worker(timing)
    except Finished:
        print('synthesized',timing.count,'subtitle first',timing.late,'skipped',timing.skipped)
        if timing.skipped or timing.count!=len(timing.queue):
            raise SystemExit(1)
