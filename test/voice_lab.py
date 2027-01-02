"""Silent Windows trials with local, pinned inputs. See docs/speech.md."""
from time import perf_counter as clock

START = clock()
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import threading

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / ".local"
sys.path.insert(0, str(BASE))
import speech

LINES = ("The copper bell rings twice before the gates close.",
         "Did you hear that? Stay close to the lantern.",
         "We made it! Even the last little boat is safe.")
REF = "The wind is turning. Bring me my coat and a cup of hot tea before we go."
STYLES = ("A mature woman with a warm low smoky voice, clear English consonants and a slow reassuring rhythm.",
          "A young adult man with a bright light tenor voice, brisk and playful, speaking clear English.",
          "An elderly man with a deep weathered bass, dry clipped English and a slow steady cadence.")


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def kokoro(out):
    import wave

    model = speech.load_model("kokoro")
    for repeat in (-1, 0, 1):
        for index, line in enumerate(LINES):
            if repeat == -1 and index:
                continue
            start = START if repeat == -1 else clock()
            name = "cold" if repeat == -1 else f"k{repeat}-{index}"
            begin = clock()
            rate, pcm, first, _ = speech.render(model, speech.VOICES["a"], line)
            with wave.open(str(out / (name+".wav")), "wb") as wav:
                wav.setparams((1, 2, rate, 0, "NONE", ""))
                wav.writeframes(pcm)
            dt = clock()-start
            print(json.dumps(dict(id=name, first=begin-start+first, dt=dt, rtf=dt*rate*2/len(pcm))))


def pocket(out):
    from copy import deepcopy
    import numpy as np
    import psutil
    import torch
    import soundfile as sf
    import yaml
    from pocket_tts import TTSModel
    from pocket_tts.utils.config import CONFIGS_DIR

    root = ROOT / "pmodel"
    for name, sha in (
        ("model.safetensors", "4c56cbd171c63e8a26ea61f5d48b8a0cd8f3c51f4652c0ab9a19bfcced8c931d"),
        ("alba.safetensors", "5850f417028fb2bf6de31e5e395e56ee7a21ac0e52ef31aebd4a6a2847d72e9c"),
        ("tokenizer.json", "f498428e1eafee50492f7be13dc9bfafcfc12e508cd0eb1b01c92ecd5d8c6687"),
    ):
        if digest(root / name) != sha:
            raise ValueError(name)
    cfg = yaml.safe_load((CONFIGS_DIR / "english_2026-10.yaml").read_text(encoding="utf8"))
    cfg["weights_path_without_voice_cloning"] = (root / "model.safetensors").as_posix()
    cfg["flow_lm"]["lookup_table"]["tokenizer_path"] = (root / "tokenizer.json").as_posix()
    config = out / "local.yaml"
    config.write_text(yaml.safe_dump(cfg), encoding="utf8")
    torch.set_num_threads(2)
    torch.manual_seed(735)
    model = TTSModel.load_model(config=config)
    if model.has_voice_cloning:
        raise ValueError("Only the public preset edition is permitted")
    state = model.get_state_for_audio_prompt(root / "alba.safetensors")

    original = deepcopy(state)

    def run(name, index, start=None):
        stop = threading.Event()
        chunks, report = [], {"id": name}
        if start is None:
            start = clock()

        def receive(pcm):
            dt = clock() - start
            report.setdefault("first", dt)
            samples = np.frombuffer(pcm, dtype="<i2")
            if np.abs(samples).max() > 327:
                report.setdefault("signal", dt)
            if name == "cancel":
                report["stop"] = clock()
                stop.set()
            else:
                chunks.append(samples)

        status = speech.stream_shared(model, state, LINES[index], stop, lambda: True, receive)
        if name == "cancel":
            assert status == "stale" and not chunks
            print(json.dumps({"cancel": clock()-report["stop"]}))
            return
        assert status == "complete" and "signal" in report
        samples = np.concatenate(chunks)
        sf.write(out / (name+".wav"), samples, 24000)
        dt = clock()-start
        print(json.dumps(dict(report, dt=dt, chunks=len(chunks), rtf=dt*24000/len(samples),
                              rss=psutil.Process().memory_info().peak_wset)))

    def check(*args):
        run(*args)
        torch.testing.assert_close(state, original, rtol=0, atol=0, equal_nan=True)

    check("cold", 0, START)
    for repeat in range(2):
        for index in range(3):
            check(f"p{repeat}-{index}", index)
    arrival = clock()
    check("queue0", 0, arrival)
    check("queue1", 1, arrival)
    check("cancel", 0)
    check("fresh", 2)


def verify_ming():
    if not sys.dont_write_bytecode:
        raise SystemExit("Run with python -B to keep bytecode out of the reviewed Ming tree")
    for name, pin in (
        ("model", "cd90fc8df13d7f9f3903f43dd68ca7aaf503245a9ec4a3b9fddcab1ae53a12f7"),
        ("ming", "a27dc9779418cad8c19f99b459236820f304ce4dd3fe30b10742ae2b25a9b1d4"),
    ):
        root = ROOT / name
        tree = hashlib.sha256()
        for path in sorted(root.rglob("*"), key=lambda p: p.as_posix()):
            if path.is_file():
                tree.update(path.relative_to(root).as_posix().encode() + bytes(1) +
                            bytes.fromhex(digest(path)))
        if tree.hexdigest() != pin:
            raise ValueError(f"Unreviewed inputs in {name}")


def ming(out):
    verify_ming()
    import torch
    import torchaudio
    import soundfile as sf
    import psutil
    from loguru import logger
    logger.remove()
    sys.path.insert(0, str(ROOT / "ming"))
    from ming_tts import MingTTS
    torch.set_num_threads(3)
    if torch.cuda.mem_get_info()[0] < 4900*2**20 or psutil.virtual_memory().available < 7*2**30:
        raise RuntimeError("Insufficient headroom")
    torch.cuda.set_per_process_memory_fraction(.38)
    model = MingTTS(str(ROOT / "model"), text_normalization=False)
    rate = model.sample_rate
    torch.manual_seed(735)

    def take(name, task, text, **options):
        if torch.cuda.mem_get_info()[0] < 1200*2**20:
            raise RuntimeError("Stop on memory pressure")
        start = clock()
        y = model.synthesize(task, text, language_id="en", raw_text=True,
                             max_decode_steps=160, **options).cpu().float()
        if not y.isfinite().all() or y.abs().max() < .02:
            raise ValueError("Invalid signal")
        path = out / (name + ".wav")
        sf.write(path, y.flatten().numpy(), rate)
        dt = clock()-start
        print(json.dumps(dict(id=name, dt=dt, rtf=dt*rate/y.numel(), cold=clock()-START,
                              peak=torch.cuda.max_memory_reserved(),
                              rss=psutil.Process().memory_info().peak_wset)))
        return model.spkemb_extractor(torchaudio.functional.resample(y, rate, 16000))

    with torch.inference_mode():
        refs = []
        for i, style in enumerate(STYLES):
            key = f"ref{i}"
            refs.append(take(key, "VOICE_DESIGN", REF, controls={"style":style},
                             instruction_schema="en"))
            manifest = dict(voice=key, sha256=digest(out / (key+".wav")), transcript=REF,
                            language="en", generator="ffd36ab5764c39c7e5565dfed66a3aeeced58ab9",
                            seed=735, origin="synthetic design", approved=False)
            (out / (key+".json")).write_text(json.dumps(manifest))
        for repeat in range(2):
            for k, text in enumerate(LINES):
                for i in range(len(refs)):
                    options = {}
                    task = "TTS"
                    if repeat and k:
                        task = "EMOTION"
                        options["controls"] = {"emotion": ("", "\u6050\u60e7", "\u9ad8\u5174")[k]}
                    elif repeat:
                        # Negative control only. Reference plus freeform is discouraged upstream.
                        task = "FREEFORM"
                        options["instruction"] = "Speak quietly and deliberately."
                    v = take(f"v{i}-{repeat}-{k}", task, text, prompt_text=REF,
                             prompt_wav_path=str(out / f"ref{i}.wav"), use_spk_emb=True, **options)
                    print(json.dumps({"cosines": [torch.cosine_similarity(v, ref).item()
                                                 for ref in refs]}))


if __name__ == "__main__":
    os.environ.update(HF_HOME=str(ROOT/"empty-hub"), HF_HUB_OFFLINE="1",
                      TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
                      HF_HUB_DISABLE_TELEMETRY="1", TORCH_HOME=str(ROOT/"torch"))
    output = Path(tempfile.mkdtemp(dir=ROOT, prefix="lab-"))
    print(output)
    {"ming": ming, "pocket": pocket, "kokoro": kokoro}[sys.argv[1]](output)
