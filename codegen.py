# ─────────────────────────────────────────
#  MINILANG  |  Phase 6: Code Generator
#  TAC → x86-64 NASM assembly (Linux)
#
#  Strategy:
#  - All variables live on the stack (rbp - offset)
#  - rax = accumulator / result
#  - rbx = left operand temp
#  - rcx = divisor temp
#  - printf used for print (links against libc)
# ─────────────────────────────────────────

CMP_MAP = {'==':'e','!=':'ne','<':'l','>':'g','<=':'le','>=':'ge'}

class CodeGen:
    def __init__(self):
        self.lines  = []
        self.vars   = {}    # name → stack offset (negative)
        self.offset = 0

    def alloc(self, name):
        if name not in self.vars:
            self.offset += 8
            self.vars[name] = -self.offset
        return self.vars[name]

    def addr(self, name):
        return f"[rbp{self.alloc(name):+d}]"

    def emit(self, line):
        self.lines.append(line)

    def load_rax(self, operand):
        """Load operand (variable name or integer literal) into rax."""
        try:
            self.emit(f"    mov rax, {int(operand)}")
        except ValueError:
            self.emit(f"    mov rax, {self.addr(operand)}")

    def generate(self, tac):
        # ── data section ─────────────────────────────────────────
        self.emit("section .data")
        self.emit('    fmt_int   db "%ld", 10, 0')
        self.emit('    fmt_float db "%f",  10, 0')
        self.emit("")
        # ── text section ─────────────────────────────────────────
        self.emit("section .text")
        self.emit("    global main")
        self.emit("    extern printf")
        self.emit("")
        self.emit("main:")
        self.emit("    push rbp")
        self.emit("    mov  rbp, rsp")
        self.emit("    sub  rsp, 512")   # plenty of stack space

        for line in tac:
            self.emit(f"    ; {line}")   # keep TAC as comment → easy to read

            # ── label ────────────────────────────────────────────
            if line.endswith(':') and ' ' not in line:
                self.emit(f"{line}")
                continue

            # ── goto ─────────────────────────────────────────────
            if line.startswith('goto '):
                self.emit(f"    jmp {line[5:]}")
                continue

            # ── iffalse t goto L ─────────────────────────────────
            if line.startswith('iffalse '):
                _, cond, _, lbl = line.split()
                self.load_rax(cond)
                self.emit( "    cmp rax, 0")
                self.emit(f"    je  {lbl}")
                continue

            # ── print src ────────────────────────────────────────
            if line.startswith('print '):
                src = line[6:]
                self.load_rax(src)
                self.emit( "    mov  rsi, rax")
                self.emit( "    lea  rdi, [rel fmt_int]")
                self.emit( "    xor  eax, eax")
                self.emit( "    call printf")
                continue

            # ── assignments ──────────────────────────────────────
            if '=' in line:
                dst, rhs = [s.strip() for s in line.split('=', 1)]
                parts = rhs.split()

                # dst = a OP b
                if len(parts) == 3:
                    a, op, b = parts
                    self.load_rax(a)
                    self.emit("    mov rbx, rax")
                    self.load_rax(b)

                    if op in CMP_MAP:
                        self.emit( "    cmp  rbx, rax")
                        self.emit(f"    set{CMP_MAP[op]} al")
                        self.emit( "    movzx rax, al")
                    elif op == '+':
                        self.emit("    add rax, rbx")
                    elif op == '-':
                        # rbx - rax  (left - right)
                        self.emit("    sub rbx, rax")
                        self.emit("    mov rax, rbx")
                    elif op == '*':
                        self.emit("    imul rax, rbx")
                    elif op in ('/', '%'):
                        self.emit("    mov rcx, rax")   # divisor
                        self.emit("    mov rax, rbx")   # dividend
                        self.emit("    cqo")             # sign-extend
                        self.emit("    idiv rcx")
                        if op == '%':
                            self.emit("    mov rax, rdx")  # remainder in rdx
                    elif op == '&&':
                        self.emit("    and rax, rbx")
                    elif op == '||':
                        self.emit("    or  rax, rbx")

                    self.emit(f"    mov {self.addr(dst)}, rax")
                    continue

                # dst = OP src  (unary)
                if len(parts) == 2:
                    op, src = parts
                    self.load_rax(src)
                    if op == '-':
                        self.emit("    neg rax")
                    elif op == '!':
                        self.emit("    cmp  rax, 0")
                        self.emit("    sete al")
                        self.emit("    movzx rax, al")
                    self.emit(f"    mov {self.addr(dst)}, rax")
                    continue

                # dst = literal or variable  (simple copy)
                self.load_rax(rhs)
                self.emit(f"    mov {self.addr(dst)}, rax")

        # ── epilogue ─────────────────────────────────────────────
        self.emit("    xor eax, eax")
        self.emit("    leave")
        self.emit("    ret")

        return '\n'.join(self.lines)
