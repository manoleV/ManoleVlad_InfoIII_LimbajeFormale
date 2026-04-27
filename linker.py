# ─────────────────────────────────────────
#  MINILANG  |  Phase 7: Linker & Assembler
#  Calls NASM + GCC to produce an executable
#
#  Requirements (Linux):
#    sudo apt install nasm gcc
#
#  On macOS: install via brew
#    brew install nasm gcc
# ─────────────────────────────────────────
import subprocess, sys, os

def assemble_and_link(asm_path, exe_path=None):
    if exe_path is None:
        exe_path = asm_path.replace('.asm', '')

    obj_path = asm_path.replace('.asm', '.o')

    # Step 1: NASM — assemble .asm → .o
    print(f"[Linker] Assembling {asm_path} ...")
    result = subprocess.run(
        ['nasm', '-f', 'elf64', asm_path, '-o', obj_path],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"[Linker] NASM error:\n{result.stderr}", file=sys.stderr)
        return False

    # Step 2: GCC — link .o → executable
    print(f"[Linker] Linking {obj_path} ...")
    result = subprocess.run(
        ['gcc', obj_path, '-o', exe_path, '-no-pie'],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"[Linker] GCC error:\n{result.stderr}", file=sys.stderr)
        return False

    os.remove(obj_path)   # clean up .o file
    print(f"[Linker] Executable created: {exe_path}")
    return True
