Import("env")

import sys
import shutil
from pathlib import Path
import subprocess

src_dir = Path(env.subst("$PROJECT_SRC_DIR"))
dir_dir = Path(env.subst("$PROJECT_DIR"))
inc_dir = Path(env.subst("$PROJECT_INCLUDE_DIR"))
tools_dir = dir_dir / "tools"

print(f"Detected platform {sys.platform}")

extension = "so"
cflags = ["-fPIC"]

if sys.platform == "win32":
    extension = "dll"
    cflags.pop(-1)


ctypesgen_command = [
    "ctypesgen",
    "--allow-gnu-c",
    "-llibPhREC",
    "--compile-libdir", str(tools_dir),   # used while generating
    "--runtime-libdir", ".",              # relative to PhREC.py when imported
    f"-I{inc_dir}",                       # so headers can find each other
    str(inc_dir / "messages_definitions.h"),
    str(inc_dir / "utils" / "crc.h"),
    #str(inc_dir / "utils" / "reed_solomon.h"),
    "-o",
    str(tools_dir / "PhREC.py"),
]

output = Path(tools_dir / f"libPhREC.{extension}")
env.Append(LINKFLAGS=["--shared"])
env.Append(CCFLAGS=cflags)

def copy_lib(target, source, env):
    print(f"copying {str(target[0])} to {output}")
    shutil.copy(str(target[0]), output)

    print(f"Building ctypes")
    subprocess.run( ctypesgen_command,
                    check=True)


env.AlwaysBuild("$PROGPATH")
env.AddPostAction("$PROGPATH", copy_lib)