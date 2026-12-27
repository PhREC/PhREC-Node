import sys
import os
import shutil
import subprocess
from pathlib import Path
Import("env")

# This script generates the Python bindings for the C code using ctypesgen.

# reed_solomon.c is only included in the bootloader not the main firmware
# it is included for the PhREC firmware flasher
# We want to compile it so that we can make sure that our implementation of both are the same

class MissingCompilerError(FileNotFoundError):
    pass

def make_bindings(target, source, env):
    src_dir = Path(env.subst("$PROJECT_SRC_DIR"))
    dir_dir = Path(env.subst("$PROJECT_DIR"))
    inc_dir = Path(env.subst("$PROJECT_INCLUDE_DIR"))
    tools_dir = dir_dir / "tools"
    flags = []
    if sys.platform == "win32":
        extension = "dll"
        if shutil.which("gcc") is not None:
            CC = "g++"
        else:
            raise MissingCompilerError(
            "Required compiler 'g++' was not found on your system PATH. "
            "Please install it thru MinGW or CygWin"
            )
    elif sys.platform == "darwin": # MacOS
        extension = "so"
        if shutil.which("g++") is not None:
            CC = "g++"
        else:
            raise MissingCompilerError(
            "Required compiler 'g++' was not found on your system PATH. "
            "Please install it with xcode-select --install"
            )
    else: # We will default to linux
        extension = "so"
        flags = ["-fPIC"]
        # Most linux systems will have gcc preinstalled 
        # If it isnt then they know what they are doing
        CC = "g++" 

    build_command = [
        CC,
        "--shared",
        *flags,
        f"-I{inc_dir}",
        str(src_dir / "utils" / "crc.c"),
        str(dir_dir / "bootloader" / "reed_solomon.c"),
        "-o",
        str(tools_dir / f"libPhREC.{extension}"),
    ]
    ctypesgen_command = [
        "ctypesgen",
        "--allow-gnu-c",
        "-llibPhREC",
        "--compile-libdir", str(tools_dir),   # used while generating
        "--runtime-libdir", ".",              # relative to PhREC.py when imported
        f"-I{inc_dir}",                       # so headers can find each other
        str(inc_dir / "messages_definitions.h"),
        str(inc_dir / "utils" / "crc.h"),
        str(inc_dir / "utils" / "reed_solomon.h"),
        "-o",
        str(tools_dir / "PhREC.py"),
    ]

    print("building shared library for python tools")    
    child_env = os.environ.copy()
    gcc_dir = str(Path(shutil.which("gcc")).parent)
    child_env["PATH"] = gcc_dir + os.pathsep + child_env["PATH"]

    subprocess.run(build_command, env=child_env)
    
    if not Path(str(tools_dir / f"libPhREC.{extension}")).is_file():
        raise FileNotFoundError("Library Not found")
    subprocess.run(ctypesgen_command, env=child_env, check=True)

env.AddCustomTarget(
    name="build_tools",
    dependencies=None,
    actions=[make_bindings],
    title="Build tools for PhREC",
    description="Builds a tools for PhREC using the C code to make sure that all implementations are compliant"
)
