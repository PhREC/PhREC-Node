Import("env")
import subprocess
from pathlib import Path


if env.IsCleanTarget() or env.GetOption("clean"):
    Return()

bootloader_elf = Path(env.subst("$PROJECT_BUILD_DIR")) / "Bootloader" / "firmware.elf"

if not bootloader_elf.exists():
    raise FileNotFoundError(f"Warning: {bootloader_elf} not found. Build the Bootloader env first!")
    env.Exit(1)

    
command = [
    "arm-none-eabi-nm",
    "-n",
    bootloader_elf,
]

symbols = subprocess.run(
    command,
    check=True,
    capture_output=True,
    text=True,
    encoding="utf-8"
)
flash_app_symbol = symbols.stdout[:symbols.stdout.find("__application_start__")]
flash_app_symbol = flash_app_symbol[flash_app_symbol.rfind("\n"):].split()[0].strip()
flash_app = int(flash_app_symbol, 16)
flash_start_symbol = symbols.stdout[:symbols.stdout.find("__flash_start__")]
flash_start_symbol = flash_start_symbol[flash_start_symbol.rfind("\n"):].split()[0].strip()
flash_start = int(flash_start_symbol, 16)

env.BoardConfig().update("build.flash_offset", hex(flash_app - flash_start))
    