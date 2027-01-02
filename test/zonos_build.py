"""Recreate the CPU-only ZONOS3 lab from two pinned local source archives."""
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

from voice_lab import ROOT as LOCAL, digest

ROOT = LOCAL / 'zonos-build'


def extract(name, sha, expected):
    src = LOCAL / (name+".zip")
    if digest(src) != sha:
        raise ValueError(f"Unexpected source archive {name}")
    path = ROOT / expected
    if path.exists() or (ROOT/name).exists():
        raise FileExistsError(name)
    with zipfile.ZipFile(src) as archive:
        archive.extractall(ROOT)
    path.rename(ROOT/name)


def build(cmake, helper):
    ROOT.mkdir()
    extract("src", "b40cfd07aa5b17432af6470fc376a466476c240fc90480b540e5a2f2f697013c",
            "ZONOS3-Mini-9d9dfaae33f8b8303f22966e7b047fb976f261b2")
    extract("gg", "9d3c1811a823e0913b2c6141b60d79ead3fc0e1cb911d07c43e281f731172c73",
            "ggml-a05c9922613c6a2230dbb1d0de679519ecafb4f0")
    gg = ROOT / "src/servers/ggml"
    # Despite its name, this upstream patch defines the required CPU convolution.
    subprocess.run(["node", helper, "--repo", "notmike101/veilwright",
                    "git", "apply", "--directory=.local/zonos-build/gg",
                    gg/"patches/metal-conv1d-implicit.patch"], cwd=LOCAL.parent, check=True)
    config = gg / "CMakeLists.txt"
    original = config.read_text()
    # Retain only the pinned core libraries and their registry generation.
    cm = original[:original.index("# --- zonos3-app")]
    cm += original[original.index("set(GGML_BUILD_TESTS"):original.index("add_executable(zonos3-cli")]
    cm = cm.replace("add_subdirectory(ggml)", "add_subdirectory(../../../gg ggml)")
    cm = cm.replace("src ggml/include", "src ../../../gg/include")
    config.write_text(cm + """
add_executable(vw_stream ../../../pilot.cpp)
target_link_libraries(vw_stream PRIVATE zonos3 zonos3-audio)
""")
    shutil.copyfile(Path(__file__).with_name("zonos.cpp"), ROOT/"pilot.cpp")
    subprocess.run([cmake, "-S", gg, "-B", ROOT/"build", "-G", "Visual Studio 18 2026",
                    "-A", "x64", "-DGIT_EXE=OFF", "-DBUILD_SHARED_LIBS=OFF",
                    "-DGGML_OPENMP=OFF", "-DGGML_NATIVE=OFF", "-DGGML_AVX2=ON",
                    "-DGGML_FMA=ON", "-DGGML_F16C=ON", "-DGGML_CCACHE=OFF",
                    "-DFETCHCONTENT_FULLY_DISCONNECTED=ON"], check=True)
    subprocess.run([cmake, "--build", ROOT/"build", "--config", "Release",
                    "--parallel", "2", "--target", "vw_stream"], check=True)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
