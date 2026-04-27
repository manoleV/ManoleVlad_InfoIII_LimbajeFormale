# ─────────────────────────────────────────
#  MINILANG  |  Phase 4: IR Generator
#  AST → Three-Address Code (TAC)
#
#  Each instruction has at most 1 operator
#  and at most 3 operands (hence the name).
#
#  Examples:
#    t1 = x * 2
#    t2 = t1 + 5
#    iffalse t2 goto L1
#    print y
#    L1:
# ─────────────────────────────────────────

class IRGen:
    def __init__(self):
        self.code = []   # list of TAC instruction strings
        self._tmp = 0
        self._lbl = 0

    def new_tmp(self):
        self._tmp += 1; return f"t{self._tmp}"

    def new_lbl(self):
        self._lbl += 1; return f"L{self._lbl}"

    def emit(self, line):
        self.code.append(line)

    def gen(self, node):
        t = node[0]

        if t == 'program':
            for s in node[1]: self.gen(s)

        elif t in ('assign', 'decl'):
            name = node[2] if t == 'decl' else node[1]
            val  = node[3] if t == 'decl' else node[2]
            src  = self.gen(val)
            self.emit(f"{name} = {src}")

        elif t == 'print':
            src = self.gen(node[1])
            self.emit(f"print {src}")

        elif t == 'if':
            _, cond, body = node
            c   = self.gen(cond)
            end = self.new_lbl()
            self.emit(f"iffalse {c} goto {end}")
            for s in body: self.gen(s)
            self.emit(f"{end}:")

        elif t == 'while':
            _, cond, body = node
            start = self.new_lbl()
            end   = self.new_lbl()
            self.emit(f"{start}:")
            c = self.gen(cond)
            self.emit(f"iffalse {c} goto {end}")
            for s in body: self.gen(s)
            self.emit(f"goto {start}")
            self.emit(f"{end}:")

        elif t == 'int':   return str(node[1])
        elif t == 'float': return str(node[1])
        elif t == 'bool':  return '1' if node[1] else '0'
        elif t == 'var':   return node[1]

        elif t == 'unary':
            _, op, operand = node
            src = self.gen(operand)
            tmp = self.new_tmp()
            self.emit(f"{tmp} = {op}{src}")
            return tmp

        elif t == 'binop':
            _, op, left, right = node
            l = self.gen(left)
            r = self.gen(right)
            tmp = self.new_tmp()
            self.emit(f"{tmp} = {l} {op} {r}")
            return tmp

        return None
