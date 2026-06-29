"""
LEXER - BetawiC Compiler
Memecah source code menjadi token-token
Bahasa sumber: Betawi/Jakarta
"""

from enum import Enum, auto


class TokenType(Enum):
    # Literals
    NUMBER     = auto()
    STRING     = auto()
    IDENTIFIER = auto()

    # Keywords Betawi
    BIKIN      = auto()   # bikin (buat variabel)
    KALO       = auto()   # kalo (if)
    KAGAK      = auto()   # kagak (else)
    SELAME     = auto()   # selame (while)
    NGOMONGIN  = auto()   # ngomongin (print)
    BENER      = auto()   # bener (true)
    SALAH      = auto()   # salah (false)

    # Operators
    PLUS       = auto()
    MINUS      = auto()
    STAR       = auto()
    SLASH      = auto()
    ASSIGN     = auto()
    EQ         = auto()
    NEQ        = auto()
    LT         = auto()
    GT         = auto()
    LTE        = auto()
    GTE        = auto()

    # Delimiters
    LPAREN    = auto()
    RPAREN    = auto()
    LBRACE    = auto()
    RBRACE    = auto()
    SEMICOLON = auto()

    EOF       = auto()


KEYWORDS = {
    'bikin':     TokenType.BIKIN,
    'kalo':      TokenType.KALO,
    'kagak':     TokenType.KAGAK,
    'selame':    TokenType.SELAME,
    'ngomongin': TokenType.NGOMONGIN,
    'bener':     TokenType.BENER,
    'salah':     TokenType.SALAH,
}


class Token:
    def __init__(self, type: TokenType, value, line: int):
        self.type  = type
        self.value = value
        self.line  = line

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, line={self.line})"


class LexerError(Exception):
    pass


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos    = 0
        self.line   = 1
        self.tokens = []

    def error(self, msg):
        raise LexerError(f"[Lexer] Baris {self.line}: {msg}")

    def peek(self, offset=0):
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else '\0'

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
        return ch

    def match(self, expected):
        if self.pos < len(self.source) and self.source[self.pos] == expected:
            self.advance()
            return True
        return False

    def skip_whitespace_and_comments(self):
        while self.pos < len(self.source):
            ch = self.peek()
            if ch in ' \t\r\n':
                self.advance()
            elif ch == '/' and self.peek(1) == '/':
                while self.pos < len(self.source) and self.peek() != '\n':
                    self.advance()
            else:
                break

    def read_number(self):
        start = self.pos
        while self.peek().isdigit():
            self.advance()
        if self.peek() == '.' and self.peek(1).isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()
        raw = self.source[start:self.pos]
        return float(raw) if '.' in raw else int(raw)

    def read_string(self):
        self.advance()  # skip "
        chars = []
        while self.pos < len(self.source) and self.peek() != '"':
            if self.peek() == '\n':
                self.error("String kagak boleh multi-baris")
            chars.append(self.advance())
        if self.pos >= len(self.source):
            self.error("String kagak ditutup")
        self.advance()  # skip "
        return ''.join(chars)

    def read_identifier(self):
        start = self.pos
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()
        return self.source[start:self.pos]

    def tokenize(self):
        while True:
            self.skip_whitespace_and_comments()
            if self.pos >= len(self.source):
                self.tokens.append(Token(TokenType.EOF, None, self.line))
                break

            line = self.line
            ch   = self.peek()

            if ch.isdigit():
                val = self.read_number()
                self.tokens.append(Token(TokenType.NUMBER, val, line))
            elif ch == '"':
                val = self.read_string()
                self.tokens.append(Token(TokenType.STRING, val, line))
            elif ch.isalpha() or ch == '_':
                word  = self.read_identifier()
                ttype = KEYWORDS.get(word, TokenType.IDENTIFIER)
                self.tokens.append(Token(ttype, word, line))
            elif ch == '=' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.EQ, '==', line))
            elif ch == '!' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.NEQ, '!=', line))
            elif ch == '<' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.LTE, '<=', line))
            elif ch == '>' and self.peek(1) == '=':
                self.advance(); self.advance()
                self.tokens.append(Token(TokenType.GTE, '>=', line))
            elif ch == '=': self.advance(); self.tokens.append(Token(TokenType.ASSIGN,    '=', line))
            elif ch == '<': self.advance(); self.tokens.append(Token(TokenType.LT,        '<', line))
            elif ch == '>': self.advance(); self.tokens.append(Token(TokenType.GT,        '>', line))
            elif ch == '+': self.advance(); self.tokens.append(Token(TokenType.PLUS,      '+', line))
            elif ch == '-': self.advance(); self.tokens.append(Token(TokenType.MINUS,     '-', line))
            elif ch == '*': self.advance(); self.tokens.append(Token(TokenType.STAR,      '*', line))
            elif ch == '/': self.advance(); self.tokens.append(Token(TokenType.SLASH,     '/', line))
            elif ch == '(': self.advance(); self.tokens.append(Token(TokenType.LPAREN,    '(', line))
            elif ch == ')': self.advance(); self.tokens.append(Token(TokenType.RPAREN,    ')', line))
            elif ch == '{': self.advance(); self.tokens.append(Token(TokenType.LBRACE,    '{', line))
            elif ch == '}': self.advance(); self.tokens.append(Token(TokenType.RBRACE,    '}', line))
            elif ch == ';': self.advance(); self.tokens.append(Token(TokenType.SEMICOLON, ';', line))
            else:
                self.error(f"Karakter kagak dikenal: '{ch}'")

        return self.tokens


if __name__ == '__main__':
    code = '''
bikin x = 10;
bikin y = 20;
ngomongin(x + y);
kalo (x < y) {
    ngomongin("x lebih kecil");
}
'''
    for tok in Lexer(code).tokenize():
        print(tok)
