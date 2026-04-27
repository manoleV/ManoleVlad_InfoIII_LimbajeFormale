# ─────────────────────────────────────────
#  MINILANG  |  Phase 5: Optimizer
#  Works on TAC (list of strings)
#
#  Optimizations:
#  1. Constant folding  — "t1 = 2 + 3" → "t1 = 5"
#  2. Dead code removal — "goto L" followed by "L:" → remove the goto
# ─────────────────────────────────────────
import re

OPS = {
    '+':  lambda a,b: a+b,  '-':  lambda a,b: a-b,
    '*':  lambda a,b: a*b,  '/':  lambda a,b: a/b,
    '%':  lambda a,b: a%b,  '<':  lambda a,b: int(a<b),
    '>':  lambda a,b: int(a>b),  '==': lambda a,b: int(a==b),
    '!=': lambda a,b: int(a!=b), '<=': lambda a,b: int(a<=b),
    '>=': lambda a,b: int(a>=b),
}

FOLD_RE = re.compile(r'^(\w+) = (-?[\d.]+) ([+\-*/%<>!=]+) (-?[\d.]+)$')

def _num(s):
    try: return int(s)
    except ValueError: pass
    try: return float(s)
    except ValueError: return None

def optimize(code):
    # Pass 1 – constant folding
    out = []
    for line in code:
        m = FOLD_RE.match(line)
        if m:
            var, a, op, b = m.group(1), m.group(2), m.group(3), m.group(4)
            na, nb = _num(a), _num(b)
            if na is not None and nb is not None and op in OPS:
                try:
                    result = OPS[op](na, nb)
                    # keep as int when possible
                    if isinstance(result, float) and result.is_integer():
                        result = int(result)
                    line = f"{var} = {result}"
                except Exception:
                    pass
        out.append(line)

    # Pass 2 – dead code: remove "goto L" when next line is "L:"
    cleaned = []
    i = 0
    while i < len(out):
        if (i + 1 < len(out)
                and out[i].startswith('goto ')
                and out[i+1] == out[i][5:] + ':'):
            i += 1   # skip the useless goto
        else:
            cleaned.append(out[i])
        i += 1

    return cleaned
