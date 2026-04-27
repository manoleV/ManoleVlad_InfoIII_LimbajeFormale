#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════
#  MINILANG COMPILER
#  Usage:
#    python main.py program.ml              # compile → .asm
#    python main.py program.ml --link       # compile + assemble + link → executable
#    python main.py program.ml --debug      # show tokens, AST, TAC, ASM
# ═══════════════════════════════════════════════════════
import sys
from lexer     import tokenize
from parser    import Parser
from semantic  import Semantic, SemanticError
from ir_gen    import IRGen
from optimizer import optimize
from codegen   import CodeGen
from linker    import assemble_and_link

def compile_file(source, debug=False):

    # ── Phase 1: Lexical Analysis ───────────────────────────────
    tokens = tokenize(source)
    if debug:
        print("\n── TOKENS ──────────────────────────")
        for t in tokens: print(" ", t)

    # ── Phase 2: Parsing ────────────────────────────────────────
    ast = Parser(tokens).parse()
    if debug:
        print("\n── AST ─────────────────────────────")
        print(ast)

    # ── Phase 3: Semantic Analysis ──────────────────────────────
    sem = Semantic()
    sem.check(ast)
    if debug:
        print("\n── SYMBOL TABLE ────────────────────")
        print(sem.vars)

    # ── Phase 4: IR Generation (TAC) ────────────────────────────
    ir = IRGen()
    ir.gen(ast)
    tac = ir.code
    if debug:
        print("\n── THREE-ADDRESS CODE (before opt) ─")
        for line in tac: print(" ", line)

    # ── Phase 5: Optimization ────────────────────────────────────
    tac = optimize(tac)
    if debug:
        print("\n── TAC (after optimization) ────────")
        for line in tac: print(" ", line)

    # ── Phase 6: Code Generation ─────────────────────────────────
    asm = CodeGen().generate(tac)
    if debug:
        print("\n── x86-64 ASSEMBLY ─────────────────")
        print(asm)

    return asm


def main():
    args  = sys.argv[1:]
    debug = '--debug' in args
    link  = '--link'  in args
    files = [a for a in args if not a.startswith('--')]

    if not files:
        print("Usage: python main.py <file.ml> [--debug] [--link]")
        print("\nExample built-in program:\n")
        source = (
            "int x = 10;\n"
            "int y = x * 2 + 5;\n"
            "if (y > 20) {\n"
            "    print(y);\n"
            "}\n"
        )
        print(source)
        files = None
    else:
        with open(files[0]) as f:
            source = f.read()

    try:
        print("═" * 45)
        print("  MiniLang Compiler")
        print("═" * 45)
        print("[1] Lexical analysis ...")
        print("[2] Parsing ...")
        print("[3] Semantic analysis ...")
        print("[4] IR generation (TAC) ...")
        print("[5] Optimization ...")
        print("[6] Code generation (x86-64) ...")

        asm = compile_file(source, debug=debug)

        # Write .asm file
        asm_path = (files[0].replace('.ml', '.asm') if files else 'out.asm')
        with open(asm_path, 'w') as f:
            f.write(asm)
        print(f"\n    Assembly written → {asm_path}")

        # ── Phase 7: Link ───────────────────────────────────────
        if link:
            print("[7] Linking ...")
            exe = asm_path.replace('.asm', '')
            ok  = assemble_and_link(asm_path, exe)
            if ok:
                print(f"\n✓  Compilation complete → ./{exe}")
            else:
                print("\n✗  Linking failed (is NASM + GCC installed?)")
                sys.exit(1)
        else:
            print("\n✓  Compilation complete.")
            print(f"   To produce an executable run:")
            print(f"   python main.py {files[0] if files else 'file.ml'} --link")

    except (SyntaxError, SemanticError) as e:
        print(f"\n✗  Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
