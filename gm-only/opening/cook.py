"""Offline, build-specific Bullet export and DE triangle-mesh readback."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tarfile
from tempfile import mkdtemp

HERE = Path(__file__).resolve().parent
ARCHIVE = "43c1edae2024ba18bb5d7bfd3bb2394b066a79151a29789504a2d8efcdc333d7"
CONVERTER = "a2fa74f2e1de4dc6ee0f7f955e1aa950359a22990f85b117e9c3ac71eaf1702a"
HEADER = bytes.fromhex("5345424400020403000000002e5e6c01575f3634")
NAMES = ["VW_Walk", "VW_Barriers"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def build(archive, work):
    """Compile only the three zlib-licensed core modules. Never run archive scripts."""
    require(digest(archive) == ARCHIVE, "Unexpected Bullet archive")
    src = work / "src"
    sources = []
    with tarfile.open(archive, "r:xz") as package:
        for member in package:
            if not member.isfile() or not member.name.startswith("bullet3-3.24/src/"):
                continue
            path = Path(member.name).relative_to("bullet3-3.24/src")
            if path.suffix not in {".cpp", ".h", ".inl", ".inc"}:
                continue
            if len(path.parts) > 1 and path.parts[0] not in {"BulletCollision", "BulletDynamics", "LinearMath"}:
                continue
            dest = src / path
            require(dest.resolve().is_relative_to(src) and ":" not in member.name, "Unsafe archive entry")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as out:
                out.write(package.extractfile(member).read())
            # Skip aggregate sources, optional solvers and parallel backends.
            if (path.suffix == ".cpp" and len(path.parts) > 1
                    and not set(path.parts) & {"TaskScheduler", "Featherstone", "MLCPSolvers", "Vehicle", "Character"}
                    and not path.name.endswith("Mt.cpp") and "MultiBody" not in path.name
                    and path.stem not in {"btMLCPSolver", "btThreadPool"}):
                sources.append(dest.relative_to(work))
    require(len(sources) == len({p.stem for p in sources}) == 127, "Unexpected source set")
    compiler = shutil.which("cl.exe")
    require(compiler, "Run in an x64 MSVC developer prompt")
    (work / "sources.rsp").write_text("\n".join(map(str, sorted(sources))), encoding="ascii")
    build_run = subprocess.run([compiler, "/nologo", "/MP4", "/MT", "/EHsc", "/Gy", "/Od", "/Isrc",
                    str(HERE / "export.cpp"), "@sources.rsp", "/link", "/OPT:REF", "/OUT:vw-export.exe"],
                   cwd=work, stdout=subprocess.PIPE)
    if build_run.returncode:
        raise RuntimeError(build_run.stdout.decode(errors="replace")[-3000:])
    return work / "vw-export.exe"


def oriented(face):
    a, b, c = face
    return min((a, b, c), (b, c, a), (c, a, b))


def compare(obj, cooked, count):
    """Check the observed single static triangle shape in this 64-bit DE cook."""
    lines = obj.decode("ascii").splitlines()
    points = [struct.pack("<3f", *map(float, line.split()[1:])) for line in lines if line.startswith("v ")]
    faces = [tuple(int(i)-1 for i in line.split()[1:]) for line in lines if line.startswith("f ")]
    require(len(points) == len(set(points)) and len(faces) == count > 0, "Source topology")
    require(all(0 <= i < len(points) for f in faces for i in f), "Source index")
    require(cooked.startswith(HEADER) and len(cooked) >= 1024, "Unexpected DE cook version")
    require(struct.unpack_from("<II", cooked, 256) == (len(points), count), "Wrong mesh counts")
    identity = (0, 0, 0, 1, 0, 0, 0)
    for offset in (672, 976):
        require(struct.unpack_from("<7f", cooked, offset) == identity, "Non-identity local or actor pose")
    require(struct.unpack_from("<7f", cooked, 716) == (1, 1, 1, 0, 0, 0, 1), "Unexpected mesh scale")
    # The acceleration tree has variable length. Locate the contiguous float3 block
    # by its complete vertex set, then read the aligned 16-bit triangle stream.
    offsets = {cooked.find(p, 1024): i for i, p in enumerate(points)}
    first = min(offsets)
    end = first + 12 * len(points)
    require(first >= 1024 and first % 16 == 0 and set(offsets) == set(range(first, end, 12)),
            "Vertex coordinates or layout changed")
    start = (end + 15) & ~15
    require(len(cooked) >= start + 6*count, "Truncated mesh")
    indices = struct.iter_unpack("<3H", cooked[start:start + 6*count])
    actual = Counter(oriented(tuple(offsets.get(first + 12*i, -1) for i in f)) for f in indices)
    require(actual == Counter(map(oriented, faces)), "Triangle topology or winding changed")
    return len(points), start


def inputs(folder):
    info = json.loads((folder / "physics.json").read_text())
    require([p["name"] for p in info["parts"]] == NAMES, "Wrong shells")
    for part in info["parts"]:
        path = folder / (part["name"] + ".obj")
        require(not path.is_symlink() and digest(path) == part["hashes"]["obj"], "Changed OBJ")
    return info["parts"]


def verify(folder, result):
    for part in inputs(folder):
        name = part["name"]
        obj = (folder / (name + ".obj")).read_bytes()
        data = (result / (name + ".bin")).read_bytes()
        vertices, _ = compare(obj, data, part["triangles"])
        print(name, vertices, "vertices,", part["triangles"], "oriented triangles verified")


def cook(folder, archive, utility):
    require(digest(utility) == CONVERTER, "Unexpected DE converter")
    parts = inputs(folder)
    work = Path(mkdtemp(prefix="cook-", dir=HERE.parents[1] / ".local/opening"))
    exporter = build(archive, work)
    result = work / "Physics"
    result.mkdir()
    for part in parts:
        name = part["name"]
        target = result / (name + ".bullet")
        subprocess.run([exporter, folder / (name + ".obj"), target], cwd=work, check=True)
        require(target.read_bytes().startswith(b"BULLETf-v324"), "Wrong Bullet format")
    subprocess.run([utility, "-i", result], cwd=work, check=True, timeout=60)
    verify(folder, result)
    print(result)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="Detached Cook input directory")
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", type=Path, help="Directory containing both cooked .bin files")
    mode.add_argument("--build", nargs=2, type=Path, metavar=("ARCHIVE", "CONVERTER"))
    args = cli.parse_args()
    if args.verify:
        verify(args.folder, args.verify)
    else:
        cook(args.folder.resolve(strict=True), *(p.resolve(strict=True) for p in args.build))
