# ─────────────────────────────────────────
#  MINILANG  |  Interpreter (for terminal UI)
#  Executes AST directly in Python.
#  Used by terminal.py — NOT part of the
#  compiler pipeline (main.py).
# ─────────────────────────────────────────
from semantic import SemanticError

class Interpreter:
    def __init__(self):
        self.vars   = {}
        self.output = []

    def run(self, node):
        t = node[0]
        if t == 'program':
            for s in node[1]: self.run(s)
        elif t in ('assign', 'decl'):
            name = node[2] if t == 'decl' else node[1]
            val  = node[3] if t == 'decl' else node[2]
            self.vars[name] = self.eval(val)
        elif t == 'if':
            if self.eval(node[1]):
                for s in node[2]: self.run(s)
        elif t == 'while':
            limit = 10000
            while self.eval(node[1]):
                for s in node[2]: self.run(s)
                limit -= 1
                if limit == 0: raise RuntimeError("Loop exceeded 10 000 iterations")
        elif t == 'print':
            v = self.eval(node[1])
            self.output.append('true' if v is True else 'false' if v is False else str(v))

    def eval(self, node):
        t = node[0]
        if t == 'int':   return node[1]
        if t == 'float': return node[1]
        if t == 'bool':  return node[1]
        if t == 'var':
            if node[1] not in self.vars:
                raise SemanticError(f"Variable '{node[1]}' used before assignment")
            return self.vars[node[1]]
        if t == 'unary':
            v = self.eval(node[2])
            return -v if node[1] == '-' else not v
        if t == 'binop':
            _, op, l, r = node
            lv, rv = self.eval(l), self.eval(r)
            if op=='+':  return lv+rv
            if op=='-':  return lv-rv
            if op=='*':  return lv*rv
            if op=='/':
                if rv==0: raise SemanticError("Division by zero")
                return lv//rv if isinstance(lv,int) and isinstance(rv,int) else lv/rv
            if op=='%':  return lv%rv
            if op=='==': return lv==rv
            if op=='!=': return lv!=rv
            if op=='<':  return lv<rv
            if op=='>':  return lv>rv
            if op=='<=': return lv<=rv
            if op=='>=': return lv>=rv
            if op=='&&': return bool(lv) and bool(rv)
            if op=='||': return bool(lv) or bool(rv)
