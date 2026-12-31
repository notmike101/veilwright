"""GM only. Make one original mechanism cue and verify two loose assets in a DE PAK."""
from hashlib import sha256
from math import exp, sin, tau
import os
from pathlib import Path
from random import Random
import struct
import subprocess
import tempfile
import wave

here = Path(__file__).resolve().parent
private = here.parent / ".local"
media = private / "media"
tools = private / "phase2/lslib/Packed/Tools"
assets = "Public/VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b/Assets"
rate = 48000


def mechanism():
    noise = Random(471)
    samples = [0.0] * (rate * 4 // 5)
    # Sliding metal under load, then three unequal impacts as the catch seats.
    low = 0.0
    for i in range(16800):
        low += 0.28 * (noise.uniform(-1, 1) - low)
        samples[i] = 0.34 * low * sin(tau * i / 33600) ** 2
    for start, strength in ((912, 0.46), (15744, 1.0), (18576, 0.29)):
        for i in range(len(samples) - start):
            t = i / rate
            strike = noise.uniform(-1, 1) * exp(-380 * t)
            body = sin(tau * 143 * t) * exp(-35 * t)
            ring = sin(tau * 1739 * t) * exp(-55 * t)
            samples[start + i] += strength * (strike + 0.43 * body + 0.22 * ring)
    gain = 16000 / max(map(abs, samples))
    return struct.pack(f"<{len(samples)}h", *(round(v * gain) for v in samples))


def verify():
    if media.resolve() != media or (here / "room-01.png").is_symlink():
        raise ValueError("Use physical project directories and the original image")
    media.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=media, prefix="run-"))
    payload = work / "payload"
    wav, png = f"{assets}/Sounds/VW-FX01.wav", f"{assets}/Images/room-01.png"
    for name in (wav, png):
        (payload / name).parent.mkdir(parents=True)
    image = (here / "room-01.png").read_bytes()
    if image[:8] != b"\x89PNG\r\n\x1a\n" or image[16:24] != struct.pack(">II", 1440, 1080):
        raise ValueError("Unexpected opening image")
    (payload / png).write_bytes(image)
    with wave.open(str(payload / wav), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        out.writeframes(mechanism())

    # Divine excludes .local from directory builds. Give its V13 writer exact inputs.
    build = r"""
    $ErrorActionPreference = 'Stop'
    [void][Reflection.Assembly]::LoadFrom($env:VW_LSLIB)
    $data = [LSLib.LS.PackageBuildData]::new()
    $data.Version = 'V13'
    $data.Hash = $true
    foreach ($name in $env:VW_FILES.Split('|')) {
        $data.Files.Add([LSLib.LS.PackageBuildInputFile]::CreateFromFilesystem("$PWD/payload/$name", $name))
    }
    $writer = [LSLib.LS.PackageWriterFactory]::Create($data, "$PWD/media.pak")
    try { $writer.Write() } finally { $writer.Dispose() }
    """
    env = os.environ | {"VW_LSLIB": str(tools / "LSLib.dll"), "VW_FILES": f"{wav}|{png}"}
    subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", build],
                   cwd=work, env=env, timeout=30, check=True)
    divine = [tools / "Divine.exe", "-g", "dos2de", "-s", work / "media.pak", "-a"]
    listing = subprocess.check_output([*divine, "list-package"], text=True, timeout=15)
    if sorted(line.split("\t")[0] for line in listing.splitlines()) != [png, wav]:
        raise ValueError("Unexpected PAK file list")
    back = work / "readback"
    subprocess.run([*divine, "extract-package", "-d", back], check=True,
                   timeout=30, stdout=subprocess.DEVNULL)
    for name in (wav, png):
        raw = (back / name).read_bytes()
        if raw != (payload / name).read_bytes():
            raise ValueError("Readback differs from source")
        print(name, len(raw), sha256(raw).hexdigest())
    with wave.open(str(back / wav), "rb") as sound:
        if sound.getparams()[:5] != (1, 2, rate, 38400, "NONE") or sound.readframes(38400) != mechanism():
            raise ValueError("Invalid PCM readback")
    print(f"Verified two loose assets in .local/media/{work.name}/media.pak. No deployment.")


if __name__ == "__main__":
    verify()
