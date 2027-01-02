"""Public cue selection and optional silent CPU timing. Never send the GM brief."""
from pathlib import Path
from time import perf_counter
from threading import Event
import argparse
from hashlib import sha256
import json
import re
import sys

import perform
import staging

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import speech


def public_line(scene, number, *, shared=False, present=False):
    """The GM must confirm this exact beat was observed by both players.

    Zero requests the role's neutral prompt. Unknown or private events stay silent.
    """
    if (shared is not True or type(number) is not int
            or not isinstance(scene, str) or scene not in staging.CUTS):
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


def voice_key(role, line):
    """Identity of approved 24 kHz mono PCM, shared by fixed and generated delivery."""
    return sha256(json.dumps(["kokoro-en-v1", role, line['speaker'], line['speed'], line['text']],
                             separators=(',', ':')).encode()).hexdigest()


def _stream_cue(session, role, text, current, sink, stop):
    """One synchronous trusted adapter. Never release a reservation on failure."""
    if session is None or not callable(sink) or not isinstance(stop, Event) or stop.is_set():
        return 'subtitle'
    attempted = accepted = False

    def forward(chunk):
        nonlocal attempted, accepted
        if stop.is_set():
            return
        attempted = True
        accepted = False
        sink(chunk)
        accepted = True

    try:
        result = session.deliver(role, text, current=current, emit=forward, stop=stop)
    except Exception:
        # An external adapter can fail after a sink write. Never expose its payload.
        return 'interrupted' if attempted else 'adapter-error'
    finally:
        stop.set()
    if attempted:
        return 'stream' if accepted and type(result) is str and result == 'stream' else 'interrupted'
    if type(result) is str and result in ('busy', 'subtitle', 'interrupted'):
        return result
    return 'adapter-error'


def deliver(db, synth, scene, number, *, generation, sequence, visible, subtitle, emit,
            approved=None, baked=None, session=None, stream_sink=None, stop=None):
    """Trusted serial GM caller supplies current shared observation and owned sinks.

    Generation is a durable per-visit nonce. Sequence comes from the observed event.
    Never queue the returned sound for a different visit or audience.
    """
    if (not isinstance(generation, str) or not re.fullmatch('[0-9a-f]{32}', generation)
            or type(sequence) is not int or not 1 <= sequence < 2**63
            or not isinstance(scene, str) or type(number) is not int):
        return 'invalid'

    def current():
        return visible(generation, sequence, scene, number) is True

    if not current():
        return 'suppressed'
    line = public_line(scene, number, shared=True, present=True)
    if not line:
        return 'suppressed'
    key = voice_key(perform.voice_role(scene), line)
    status = speech.reserve(db, f'cut:{generation}:{sequence}', key, f'{scene}:{number}')
    if status != 'new':
        return status
    if not current():
        return 'stale'
    subtitle(line['text'])
    if not current():
        return 'stale'
    if session is not None or stream_sink is not None or stop is not None:
        return _stream_cue(session, perform.voice_role(scene), line['text'], current, stream_sink, stop)
    if approved is not None and key in approved:
        if (not isinstance(baked, bytes) or not 0 < len(baked) <= 24000*2*30
                or len(baked)%2 or sha256(baked).hexdigest() != approved[key]):
            return 'subtitle'
        result = (24000, baked)
        source = 'baked'
    else:
        result = synth.render(line['speaker'], line['text'], line['speed'])
        source = 'live'
    if not result or result[0] != 24000:
        return 'subtitle'
    if not current():
        return 'stale'
    emit(result[1])
    return source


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
