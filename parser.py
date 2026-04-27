# ─────────────────────────────────────────
#  MINILANG  |  Phase 2: Parser
#  Tokens → Abstract Syntax Tree (AST)
#  AST nodes are plain tuples: ('tag', ...)
#
#  Grammar:
#    program    := stmt*
#    stmt       := decl | assign | if | while | print
#    decl       := TYPE IDENT '=' expr ';'     (int x = 5;)
#    assign     := IDENT '=' expr ';'
#    if         := 'if' '(' expr ')' '{' stmt* '}'
#    while      := 'while' '(' expr ')' '{' stmt* '}'
#    print      := 'print' '(' expr ')' ';'
#    expr       := compare (('&&'|'||') compare)*
#    compare    := add (('=='|'!='|'<'|'>'|'<='|'>=') add)*
#    add        := mul (('+'|'-') mul)*
#    mul        := unary (('*'|'/'|'%') unary)*
#    unary      := ('!'|'-') unary | atom
#    atom       := INT | FLOAT | BOOL | IDENT | '(' expr ')'
# ─────────────────────────────────────────

class ParseError(SyntaxError): pass

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0

    def cur(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ('EOF', '')

    def eat(self, kind=None):
        tok = self.cur()
        if kind and tok[0] != kind:
            raise ParseError(f"Expected {kind} but got {tok[0]} ({tok[1]!r})")
        self.pos += 1
        return tok

    def peek_val(self, offset=1):
        i = self.pos + offset
        return self.tokens[i][1] if i < len(self.tokens) else ''

    # ── program ──────────────────────────────────────────────────
    def parse(self):
        stmts = []
        while self.cur()[0] != 'EOF':
            stmts.append(self.stmt())
        return ('program', stmts)

    # ── statements ───────────────────────────────────────────────
    def stmt(self):
        k, v = self.cur()
        if k in ('INT_T', 'FLOAT_T', 'BOOL_T'):  return self.decl()
        if k == 'IF':                              return self.if_stmt()
        if k == 'WHILE':                           return self.while_stmt()
        if k == 'PRINT':                           return self.print_stmt()
        if k == 'IDENT' and self.peek_val() == '=': return self.assign()
        raise ParseError(f"Unexpected token {k} ({v!r})")

    def decl(self):
        type_kw = self.eat()[0]                    # INT_T / FLOAT_T / BOOL_T
        type_map = {'INT_T':'int','FLOAT_T':'float','BOOL_T':'bool'}
        name = self.eat('IDENT')[1]
        self.eat('OP')                             # =
        val = self.expr()
        self.eat('SEMI')
        return ('decl', type_map[type_kw], name, val)

    def assign(self):
        name = self.eat('IDENT')[1]
        self.eat('OP')                             # =
        val = self.expr()
        self.eat('SEMI')
        return ('assign', name, val)

    def if_stmt(self):
        self.eat('IF')
        self.eat('LPAREN'); cond = self.expr(); self.eat('RPAREN')
        self.eat('LBRACE'); body = self.block(); self.eat('RBRACE')
        return ('if', cond, body)

    def while_stmt(self):
        self.eat('WHILE')
        self.eat('LPAREN'); cond = self.expr(); self.eat('RPAREN')
        self.eat('LBRACE'); body = self.block(); self.eat('RBRACE')
        return ('while', cond, body)

    def print_stmt(self):
        self.eat('PRINT')
        self.eat('LPAREN'); val = self.expr(); self.eat('RPAREN')
        self.eat('SEMI')
        return ('print', val)

    def block(self):
        stmts = []
        while self.cur()[0] not in ('RBRACE', 'EOF'):
            stmts.append(self.stmt())
        return stmts

    # ── expressions (precedence low → high) ──────────────────────
    def expr(self):
        left = self.compare()
        while self.cur()[1] in ('&&', '||'):
            op = self.eat('OP')[1]; left = ('binop', op, left, self.compare())
        return left

    def compare(self):
        left = self.add()
        while self.cur()[1] in ('==','!=','<','>','<=','>='):
            op = self.eat('OP')[1]; left = ('binop', op, left, self.add())
        return left

    def add(self):
        left = self.mul()
        while self.cur()[1] in ('+', '-'):
            op = self.eat('OP')[1]; left = ('binop', op, left, self.mul())
        return left

    def mul(self):
        left = self.unary()
        while self.cur()[1] in ('*', '/', '%'):
            op = self.eat('OP')[1]; left = ('binop', op, left, self.unary())
        return left

    def unary(self):
        if self.cur()[1] == '!':  self.eat(); return ('unary', '!', self.unary())
        if self.cur()[1] == '-':  self.eat(); return ('unary', '-', self.unary())
        return self.atom()

    def atom(self):
        k, v = self.cur()
        if k == 'INT':    self.eat(); return ('int',   int(v))
        if k == 'FLOAT':  self.eat(); return ('float', float(v))
        if k == 'BOOL':   self.eat(); return ('bool',  v == 'true')
        if k == 'IDENT':  self.eat(); return ('var',   v)
        if k == 'LPAREN':
            self.eat(); e = self.expr(); self.eat('RPAREN'); return e
        raise ParseError(f"Unexpected token in expression: {k} ({v!r})")
