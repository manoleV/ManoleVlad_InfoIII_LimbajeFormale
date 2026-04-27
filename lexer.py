# ─────────────────────────────────────────
#  MINILANG  |  Phase 1: Lexer
#  Splits source code into a list of tokens
#  Uses a single compiled regex (DFA equivalent)
# ─────────────────────────────────────────
import re

# Order matters: longer / more specific patterns must come first
TOKEN_SPEC = [
    ('SKIP',    r'//[^\n]*|[ \t\n\r]+'),   # comentarii si whitespace afara
    ('FLOAT',   r'\d+\.\d+'),              # 3.14  
    ('INT',     r'\d+'),                   # 42
    ('BOOL',    r'\b(true|false)\b'),      # true / false
    ('IF',      r'\bif\b'),
    ('WHILE',   r'\bwhile\b'),
    ('PRINT',   r'\bprint\b'),
    ('INT_T',   r'\bint\b'),               # type keyword
    ('FLOAT_T', r'\bfloat\b'),             # type keyword
    ('BOOL_T',  r'\bbool\b'),              # type keyword
    ('IDENT',   r'[a-zA-Z_]\w*'),
    ('OP',      r'==|!=|<=|>=|&&|\|\||[+\-*/%<>=!]'),
    ('LPAREN',  r'\('),
    ('RPAREN',  r'\)'),
    ('LBRACE',  r'\{'),
    ('RBRACE',  r'\}'),
    ('SEMI',    r';'),
]

PATTERN = re.compile('|'.join(f'(?P<{n}>{r})' for n, r in TOKEN_SPEC))

def tokenize(source):
    tokens = []
    pos = 0
    for m in PATTERN.finditer(source):
        if m.start() != pos:
            bad = source[pos:m.start()]
            raise SyntaxError(f"Caracter necunoscut: {bad!r}")
        pos = m.end()
        kind = m.lastgroup
        val  = m.group()
        if kind != 'SKIP':
            tokens.append((kind, val))
    return tokens
