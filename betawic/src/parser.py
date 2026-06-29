"""
PARSER - BetawiC Compiler
Mengubah token list menjadi AST menggunakan Recursive Descent Parsing
"""

from lexer import Lexer, Token, TokenType
from ast_nodes import *


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0

    def current(self): return self.tokens[self.pos]
    def check(self, *types): return self.current().type in types

    def advance(self):
        tok = self.current()
        if tok.type != TokenType.EOF:
            self.pos += 1
        return tok

    def expect(self, ttype, msg=""):
        if self.current().type == ttype:
            return self.advance()
        tok = self.current()
        raise ParseError(
            f"[Parser] Baris {tok.line}: Ngarep {ttype.name}, eh malah ketemu '{tok.value}'. {msg}"
        )

    def parse(self):
        stmts = []
        while not self.check(TokenType.EOF):
            stmts.append(self.statement())
        return Program(statements=stmts)

    def statement(self):
        t = self.current().type
        if   t == TokenType.BIKIN:     return self.var_decl()
        elif t == TokenType.KALO:      return self.if_stmt()
        elif t == TokenType.SELAME:    return self.while_stmt()
        elif t == TokenType.NGOMONGIN: return self.print_stmt()
        elif t == TokenType.IDENTIFIER:return self.assign_stmt()
        else:
            tok = self.current()
            raise ParseError(f"[Parser] Baris {tok.line}: Statement kagak dikenal '{tok.value}'")

    def var_decl(self):
        self.expect(TokenType.BIKIN)
        name = self.expect(TokenType.IDENTIFIER, "Nama variabel diperlukan").value
        self.expect(TokenType.ASSIGN, "Ngarep '=' abis nama variabel")
        value = self.expression()
        self.expect(TokenType.SEMICOLON, "Ngarep ';' di akhir")
        return VarDecl(name=name, value=value)

    def assign_stmt(self):
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN, "Ngarep '='")
        value = self.expression()
        self.expect(TokenType.SEMICOLON, "Ngarep ';' di akhir")
        return AssignStmt(name=name, value=value)

    def if_stmt(self):
        self.expect(TokenType.KALO)
        self.expect(TokenType.LPAREN, "Ngarep '(' abis 'kalo'")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Ngarep ')'")
        self.expect(TokenType.LBRACE, "Ngarep '{'")
        then_branch = self.block()
        self.expect(TokenType.RBRACE, "Ngarep '}'")

        else_branch = None
        if self.check(TokenType.KAGAK):
            self.advance()
            self.expect(TokenType.LBRACE, "Ngarep '{' abis 'kagak'")
            else_branch = self.block()
            self.expect(TokenType.RBRACE, "Ngarep '}'")

        return IfStmt(condition=cond, then_branch=then_branch, else_branch=else_branch)

    def while_stmt(self):
        self.expect(TokenType.SELAME)
        self.expect(TokenType.LPAREN, "Ngarep '(' abis 'selame'")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Ngarep ')'")
        self.expect(TokenType.LBRACE, "Ngarep '{'")
        body = self.block()
        self.expect(TokenType.RBRACE, "Ngarep '}'")
        return WhileStmt(condition=cond, body=body)

    def print_stmt(self):
        self.expect(TokenType.NGOMONGIN)
        self.expect(TokenType.LPAREN, "Ngarep '(' abis 'ngomongin'")
        expr = self.expression()
        self.expect(TokenType.RPAREN, "Ngarep ')'")
        self.expect(TokenType.SEMICOLON, "Ngarep ';'")
        return PrintStmt(expression=expr)

    def block(self):
        stmts = []
        while not self.check(TokenType.RBRACE, TokenType.EOF):
            stmts.append(self.statement())
        return stmts

    def expression(self): return self.comparison()

    def comparison(self):
        left = self.addition()
        while self.check(TokenType.EQ, TokenType.NEQ,
                         TokenType.LT, TokenType.GT,
                         TokenType.LTE, TokenType.GTE):
            op    = self.advance().value
            right = self.addition()
            left  = BinaryOp(left=left, op=op, right=right)
        return left

    def addition(self):
        left = self.multiplication()
        while self.check(TokenType.PLUS, TokenType.MINUS):
            op    = self.advance().value
            right = self.multiplication()
            left  = BinaryOp(left=left, op=op, right=right)
        return left

    def multiplication(self):
        left = self.unary()
        while self.check(TokenType.STAR, TokenType.SLASH):
            op    = self.advance().value
            right = self.unary()
            left  = BinaryOp(left=left, op=op, right=right)
        return left

    def unary(self):
        if self.check(TokenType.MINUS):
            op = self.advance().value
            return UnaryOp(op=op, operand=self.unary())
        return self.primary()

    def primary(self):
        tok = self.current()
        if tok.type == TokenType.NUMBER:
            self.advance(); return NumberLiteral(value=tok.value)
        elif tok.type == TokenType.STRING:
            self.advance(); return StringLiteral(value=tok.value)
        elif tok.type == TokenType.BENER:
            self.advance(); return BoolLiteral(value=True)
        elif tok.type == TokenType.SALAH:
            self.advance(); return BoolLiteral(value=False)
        elif tok.type == TokenType.IDENTIFIER:
            self.advance(); return Identifier(name=tok.value)
        elif tok.type == TokenType.LPAREN:
            self.advance()
            expr = self.expression()
            self.expect(TokenType.RPAREN, "Ngarep ')' abis ekspresi")
            return expr
        else:
            raise ParseError(f"[Parser] Baris {tok.line}: Ekspresi kagak valid '{tok.value}'")


if __name__ == '__main__':
    from ast_nodes import ASTPrinter
    code = '''
bikin x = 10;
bikin y = 20;
bikin total = x + y;
ngomongin(total);
kalo (total > 25) {
    ngomongin("gede banget");
} kagak {
    ngomongin("kecil nih");
}
bikin i = 0;
selame (i < 3) {
    ngomongin(i);
    i = i + 1;
}
'''
    tokens = Lexer(code).tokenize()
    ast    = Parser(tokens).parse()
    ASTPrinter().print(ast)
