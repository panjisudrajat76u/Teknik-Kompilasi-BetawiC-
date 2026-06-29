"""
SEMANTIC ANALYSIS - BetawiC Compiler
Memeriksa:
- Variabel dipakai sebelum dideklarasi
- Variabel dideklarasi dua kali
- Type checking dasar
"""

from ast_nodes import *


class SemanticError(Exception):
    pass


class SymbolTable:
    def __init__(self):
        self.scopes: list = [{}]

    def enter_scope(self): self.scopes.append({})
    def exit_scope(self):  self.scopes.pop()

    def declare(self, name, var_type):
        if name in self.scopes[-1]:
            raise SemanticError(f"Variabel '{name}' udah pernah dibikin di scope ini, kagak bisa bikin lagi!")
        self.scopes[-1][name] = var_type

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope: return scope[name]
        raise SemanticError(f"Variabel '{name}' belom pernah dibikin, bikin dulu pake 'bikin'!")

    def assign(self, name, var_type):
        for scope in reversed(self.scopes):
            if name in scope:
                scope[name] = var_type
                return
        raise SemanticError(f"Variabel '{name}' belom ada, pake 'bikin' dulu bro!")


class SemanticAnalyzer:
    def __init__(self):
        self.symbols = SymbolTable()
        self.errors  = []

    def error(self, msg): self.errors.append(f"[Semantic] {msg}")

    def infer_type(self, node):
        if isinstance(node, NumberLiteral): return 'angka'
        elif isinstance(node, StringLiteral): return 'teks'
        elif isinstance(node, BoolLiteral): return 'bool'
        elif isinstance(node, Identifier):
            try: return self.symbols.lookup(node.name)
            except SemanticError as e: self.error(str(e)); return 'unknown'
        elif isinstance(node, BinaryOp):
            lt = self.infer_type(node.left)
            rt = self.infer_type(node.right)
            if node.op in ('+', '-', '*', '/'):
                if node.op == '+' and (lt == 'teks' or rt == 'teks'):
                    return 'teks'
                if lt != 'angka' or rt != 'angka':
                    self.error(f"Operator '{node.op}' butuh 'angka', bukan '{lt}' ama '{rt}'")
                return 'angka'
            elif node.op in ('==', '!=', '<', '>', '<=', '>='): return 'bool'
        elif isinstance(node, UnaryOp):
            t = self.infer_type(node.operand)
            if node.op == '-' and t != 'angka':
                self.error(f"Operator '-' butuh 'angka', bukan '{t}'")
            return 'angka'
        return 'unknown'

    def analyze(self, node):
        if isinstance(node, Program):
            for stmt in node.statements: self.analyze(stmt)
        elif isinstance(node, VarDecl):
            var_type = self.infer_type(node.value)
            try: self.symbols.declare(node.name, var_type)
            except SemanticError as e: self.error(str(e))
        elif isinstance(node, AssignStmt):
            var_type = self.infer_type(node.value)
            try: self.symbols.assign(node.name, var_type)
            except SemanticError as e: self.error(str(e))
        elif isinstance(node, IfStmt):
            self.infer_type(node.condition)
            self.symbols.enter_scope()
            for s in node.then_branch: self.analyze(s)
            self.symbols.exit_scope()
            if node.else_branch:
                self.symbols.enter_scope()
                for s in node.else_branch: self.analyze(s)
                self.symbols.exit_scope()
        elif isinstance(node, WhileStmt):
            self.infer_type(node.condition)
            self.symbols.enter_scope()
            for s in node.body: self.analyze(s)
            self.symbols.exit_scope()
        elif isinstance(node, PrintStmt):
            self.infer_type(node.expression)

    def report(self):
        if self.errors:
            print("=== Aduh, Ada Kesalahan Nih! ===")
            for e in self.errors: print(f"  {e}")
            return False
        print("=== Analisis Semantik: Beres! ===")
        return True
