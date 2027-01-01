"""Time original subtitle fallbacks through the local speech worker, without playback or recording."""
import sys
from pathlib import Path
from time import perf_counter

import staging

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import speech


def lines():
    voices={'A01':'b','A02':'c','A03':'a','A04':'d'}
    for scene,(_,_,_,beats) in staging.CUTS.items():
        for i,(_,seconds,_,_,_,_,text) in enumerate(beats,1):
            yield scene,i,seconds,speech.VOICES[voices[scene]],text


class Finished(Exception):
    pass


class Timing:
    """Use the worker's in-memory interface. No gameplay receipts or audio files."""
    def __init__(self):
        self.remaining=iter(lines())

    def recv(self):
        row=next(self.remaining,None)
        if row is None:
            raise Finished
        self.scene,self.index,self.limit,voice,text=row
        self.start=perf_counter()
        return voice,text

    def send(self,result):
        elapsed=perf_counter()-self.start
        if result is None:
            print(self.scene,self.index,'subtitle only')
            return
        rate,pcm=result
        duration=len(pcm)/(2*rate)
        print(self.scene,self.index,'generate %.3fs, speech %.3fs, shot %ds' %
              (elapsed,duration,self.limit),'subtitle first' if elapsed+duration>self.limit else 'fits')


if __name__=='__main__':
    try:
        speech.worker(Timing())
    except Finished:
        pass
