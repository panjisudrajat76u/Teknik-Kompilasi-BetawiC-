"""
CODE GENERATION - BetawiC Compiler
Ngasilin kode Python dari AST yang udah dioptimasi.
"""

from ast_nodes import *


class CodeGenerator:
    def __init__(self):
        self.indent = 0
        self.lines  = []

    def _pad(self): return "    " * self.indent
    def emit(self, line): self.lines.append(self._pad() + line)

    def generate(self, node):
        if isinstance(node, Program):
            self.emit("# === Kode hasil kompilasi BetawiC ===")
            self.emit("")
            for stmt in node.statements: self.generate(stmt)
        elif isinstance(node, VarDecl):
            self.emit(f"{node.name} = {self.gen_expr(node.value)}")
        elif isinstance(node, AssignStmt):
            self.emit(f"{node.name} = {self.gen_expr(node.value)}")
        elif isinstance(node, PrintStmt):
            self.emit(f"print({self.gen_expr(node.expression)})")
        elif isinstance(node, IfStmt):
            self.emit(f"if {self.gen_expr(node.condition)}:")
            self.indent += 1
            if node.then_branch:
                for s in node.then_branch: self.generate(s)
            else:
                self.emit("pass")
            self.indent -= 1
            if node.else_branch:
                self.emit("else:")
                self.indent += 1
                for s in node.else_branch: self.generate(s)
                self.indent -= 1
        elif isinstance(node, WhileStmt):
            self.emit(f"while {self.gen_expr(node.condition)}:")
            self.indent += 1
            if node.body:
                for s in node.body: self.generate(s)
            else:
                self.emit("pass")
            self.indent -= 1
        else:
            self.emit(f"# UNKNOWN: {type(node).__name__}")

    def gen_expr(self, node):
        if isinstance(node, NumberLiteral):
            if isinstance(node.value, float) and node.value.is_integer():
                return str(int(node.value))
            return str(node.value)
        elif isinstance(node, StringLiteral): return f'"{node.value}"'
        elif isinstance(node, BoolLiteral):   return "True" if node.value else "False"
        elif isinstance(node, Identifier):    return node.name
        elif isinstance(node, BinaryOp):
            return f"({self.gen_expr(node.left)} {node.op} {self.gen_expr(node.right)})"
        elif isinstance(node, UnaryOp):
            return f"({node.op}{self.gen_expr(node.operand)})"
        return "None"

    def get_code(self): return "\n".join(self.lines)
