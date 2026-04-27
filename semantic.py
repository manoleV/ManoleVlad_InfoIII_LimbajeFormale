# ─────────────────────────────────────────
#  MINILANG  |  Phase 3: Semantic Analyzer
#  - Type checking
#  - Variable declared/used correctly
#  - Division by zero (literal)
# ─────────────────────────────────────────

class SemanticError(Exception): pass

class Semantic:
    def __init__(self):
        self.vars = {}   # name -> type string ('int', 'float', 'bool')
        #self.scopes = [{}]   # list of dicts for variable scopes
    
    

    def check(self, node):
        t = node[0]

        if t == 'program':
            for s in node[1]: self.check(s)

        elif t == 'decl':
            _, declared_type, name, val = node
            inferred = self.check(val)
            # allow int assigned to float declaration
            if inferred != declared_type:
                if not (declared_type == 'float' and inferred == 'int'):
                    raise SemanticError(
                        f"Type mismatch: declared '{declared_type}' but got '{inferred}' for '{name}'")
            self.vars[name] = declared_type

        elif t == 'assign':
            _, name, val = node
            vtype = self.check(val)
            if name in self.vars:
                existing = self.vars[name]
                if existing != vtype and not (existing == 'float' and vtype == 'int'):
                    raise SemanticError(
                        f"Type mismatch: cannot assign '{vtype}' to '{name}' (type '{existing}')")
            self.vars[name] = vtype

        elif t in ('if', 'while'):
            self.check(node[1])          # check condition
            for s in node[2]: self.check(s)

        elif t == 'print':
            self.check(node[1])

        elif t == 'int':   return 'int'
        elif t == 'float': return 'float'
        elif t == 'bool':  return 'bool'

        elif t == 'var':
            if node[1] not in self.vars:
                raise SemanticError(f"Variable '{node[1]}' used before assignment")
            return self.vars[node[1]]

        elif t == 'unary':
            _, op, expr = node
            et = self.check(expr)
            if op == '!':
                if et != 'bool':
                    raise SemanticError("Operator '!' requires boolean")
                return 'bool'
            if op == '-':
                if et not in ('int', 'float'):
                    raise SemanticError("Unary '-' requires numeric type")
                return et

        elif t == 'binop':
            _, op, left, right = node
            lt = self.check(left)
            rt = self.check(right)
            # division by zero with literal
            if op == '/' and right[0] == 'int' and right[1] == 0:
                raise SemanticError("Division by zero detected at compile time")
            if op in ('&&', '||'):
                if lt != 'bool' or rt != 'bool':
                    raise SemanticError(f"Operator '{op}' requires boolean operands")
                return 'bool'
            if op in ('==', '!='):
                if lt != rt:
                    raise SemanticError("Equality operators require same types")
                return 'bool'   
            if op in ('<','>','<=','>='):
                if lt not in ('int', 'float') or rt not in ('int', 'float'):
                    raise SemanticError("Comparison requires numeric types")
                return 'bool'
            if op in ('+', '-', '*', '/', '%'):
                if lt not in ('int', 'float') or rt not in ('int', 'float'):
                    raise SemanticError(f"Operator '{op}' requires numeric operands")
                return 'float' if 'float' in (lt, rt) else 'int'
            # arithmetic: int op int → int, anything with float → float
            return 'float' if 'float' in (lt, rt) else 'int'
