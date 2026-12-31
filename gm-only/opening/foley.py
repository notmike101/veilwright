"""Synthesize short, nonmusical material sounds. No samples, playback or input audio."""
from array import array
from io import BytesIO
import json
from math import exp, sin, tau
from pathlib import Path
from random import Random
import sys
import wave

ROOT = Path(__file__).resolve().parent
RATE = 48000


def sound(name):
    rng = Random(name)
    length = {"wood":.74, "tin":1.52, "canvas":1.44, "ceramic":1.26, "pawl":1.18}[name]
    bus = [0.] * round(RATE*length)

    def knock(at, modes, force=1):
        start = round(at*RATE)
        for hz,life,gain in modes:
            for n in range(min(len(bus)-start, round(life*RATE*8))):
                t = n/RATE
                bus[start+n] += force*gain*exp(-t/life)*sin(t*tau*hz)

    def rustle(at, duration, force, smooth):
        low = high = 0
        for i in range(round(duration*RATE)):
            noise = rng.uniform(-1,1)
            low += smooth*(noise-low)
            high += smooth*.18*(low-high)
            bus[round(at*RATE)+i] += (low-high)*force*sin(i*tau*.5/(duration*RATE))**2

    wood = [(127,.038,1), (337,.028,.61), (461,.024,.53), (833,.015,.36)]
    if name == "wood":
        for offset,weight in ((.03,.53),(.19,1),(.225,.18),(.291,.094)):
            knock(offset,wood,weight)
            rustle(offset,.032,weight,.46)
    elif name == "canvas":
        for _ in range(46):
            rustle(rng.uniform(.022,.88),rng.uniform(.04,.36),rng.uniform(.11,.51),rng.uniform(.025,.34))
        knock(.082, [(78,.11,.35), (181,.061,.18)])
        knock(.75,wood,.22)
        rustle(.683,.064,1.72,.84)
        rustle(.728,.52,.83,.037)
    elif name == "ceramic":
        for i,at in enumerate((.012,.09,.148,.181,.238,.304,.33,.439,.562,.712,.794,.946)):
            k=rng.uniform(.73,1.35)
            knock(at,[(hz*k,life,amp) for hz,life,amp in
                      ((780,.043,.41),(2154,.052,.23),(3203,.07,.17),(5093,.039,.14))],.81**(i*.5))
            rustle(at,.033,.58,.75)
        knock(.021,wood,.41)
    elif name == "pawl":
        rustle(.012,.915,.57,.061)
        for i,at in enumerate((.04,.159,.266,.354,.438,.511,.609,.783)):
            knock(at,wood,.45)
            knock(at+.012,[(1543,.021,.23),(3511,.016,.29),(933,.031,.2)],.77 if i<7 else 1.6)
            rustle(at,.033,.53,.42)
        knock(.826,wood,.82)
    elif name == "tin":
        knock(.05,[(924,.166,.43),(939,.099,.22),(1727,.12,.23),(2823,.19,.12),(4084,.11,.18),(4681,.066,.1)])
        knock(.058,wood,.25)
        rustle(.026,.035,.39,.71)
        rustle(.24,.293,.3,.045)

    # A few early wall reflections. Leave the tail clear of the next cue.
    for delay,gain in ((.013,.128),(.028,.062),(.046,.046)):
        lag = round(delay*RATE)
        for i in range(len(bus)-1,lag-1,-1):
            bus[i] += gain*bus[i-lag]
    peak=max(map(abs,bus))
    samples=array('h',(round(20600*v*min(1,(len(bus)-i-1)/1200)/peak) for i,v in enumerate(bus)))
    if sys.byteorder != "little":
        samples.byteswap()
    stream=BytesIO()
    with wave.open(stream,"wb") as wav:
        wav.setparams((1,2,RATE,len(samples),"NONE",""))
        wav.writeframes(samples.tobytes())
    return stream.getvalue()


if __name__ == "__main__":
    dest = ROOT / "fx"
    dest.mkdir(exist_ok=True)
    for scene in json.loads((ROOT/"block.json").read_text())["scenes"]:
        for name in scene["fx"]:
            path = dest / (name + ".wav")
            payload = sound(name)
            if not path.exists():
                with path.open("xb") as output:
                    output.write(payload)
            if path.read_bytes() != payload:
                raise SystemExit("Existing sound differs. Review the change before replacing it.")
            print(name, len(payload), "bytes")
