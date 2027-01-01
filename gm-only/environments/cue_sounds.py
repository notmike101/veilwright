"""Original physical cue textures. Mono PCM, no samples or playback."""
from array import array
from math import exp, sin, tau
from random import Random
import sys
import wave

RATE=24000
KINDS=('wood','cloth','water','clay','paper','gravel')


def samples(kind,take):
    # Fixed seeds allow the editor to audition alternate takes of the same action.
    rng=Random(f'{kind}/{take}')
    mix=[0.0]*RATE

    def burst(at,duration,gain,cutoff,modes=(),swell=False):
        start=int(at*RATE)
        slow=fast=0.0
        for i in range(min(int(duration*RATE),len(mix)-start)):
            t=i/RATE
            noise=rng.uniform(-1,1)
            fast+=cutoff*(noise-fast)
            slow+=cutoff*.19*(fast-slow)
            v=fast-slow
            for hz,glide,decay,level in modes:
                v+=level*sin(tau*t*(hz+glide*t))*exp(-t/decay)
            a=t/duration
            envelope=sin(a*3.14159265)**2 if swell else min(1,i/12)*exp(-6*a)
            mix[start+i]+=gain*v*envelope

    if kind=='wood':
        # Latch hits the jamb, rebounds, then settles.
        size=rng.uniform(.88,1.12)
        for time,gain in ((.02,1),(.073,.45),(.17,.13)):
            burst(time,.26,gain,.41,[(173*size,-36,.082,.69),(571*size,57,.035,.3)])
    elif kind=='cloth':
        for time,duration in ((.01,.38),(.28,.52)):
            burst(time,duration,.47,.14,swell=True)
            for _ in range(18):
                burst(time+rng.uniform(.05,duration-.04),.049,.034,.56,swell=True)
    elif kind=='water':
        burst(.05,.56,.42,.28,swell=True)
        for _ in range(24):
            size=rng.uniform(.5,1.6)
            burst(.02+rng.random()**2*.56,.09,.35/size,.55,
                  [(730*size,3620*size,.024,.95)])
    elif kind=='clay':
        rim=rng.uniform(820,1130)
        for at,gain in ((.015,1),(.141,.37)):
            burst(at,.58,gain,.86,[(rim,0,.18,.31),(rim*2.43,-45,.12,.23),(rim*4.16,0,.04,.16)])
    elif kind=='paper':
        burst(.016,.46,.24,.89,swell=True)
        for _ in range(27):
            burst(rng.triangular(.02,.42,.11),rng.uniform(.012,.041),rng.uniform(.05,.7),.98)
    elif kind=='gravel':
        for at,gain in ((.02,1),(.37,.66)):
            burst(at,.18,gain,.065,[(81,-26,.079,.13)])
            for _ in range(44):
                burst(at+rng.random()**2*.19,.038,gain*rng.uniform(.04,.31),rng.uniform(.25,.87))
    else:
        raise ValueError('Unknown surface')
    gain=14800/max(map(abs,mix))
    pcm=array('h',(round(v*gain) for v in mix))
    if sys.byteorder!='little':
        pcm.byteswap()
    return pcm.tobytes()


def export(dest):
    for kind in KINDS:
        for take in range(3):
            pcm=samples(kind,take)
            file=dest/f'{kind}-{take}.wav'
            with file.open('xb') as f, wave.open(f,'wb') as sound:
                sound.setparams((1,2,RATE,0,'NONE',''))
                sound.writeframes(pcm)
            with wave.open(str(file),'rb') as sound:
                if (sound.getparams()[:4]!=(1,2,RATE,RATE) or sound.readframes(RATE)!=pcm):
                    raise ValueError('PCM readback failed')
