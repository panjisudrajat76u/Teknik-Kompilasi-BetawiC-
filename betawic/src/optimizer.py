"""
CODE OPTIMIZATION - BetawiC Compiler
Teknik optimasi:
1. Constant Folding  - itung ekspresi konstan pas compile time
2. Dead Code Removal - buang kode yang kagak bakal jalan
"""

from ast_nodes import *


class Optimizer:
    def __init__(self):
        self.optimizations = []

    def log(self, msg): self.optimizations.append(msg)

    def fold(self, node):
        if isinstance(node, BinaryOp):
            left  = self.fold(node.left)
            right = self.fold(node.right)
            if isinstance(left, NumberLiteral) and isinstance(right, NumberLiteral):
                lv, rv = left.value, right.value
                result = None
                if   node.op == '+':  result = lv + rv
                elif node.op == '-':  result = lv - rv
                elif node.op == '*':  result = lv * rv
                elif node.op == '/' and rv != 0: result = lv / rv
                elif node.op == '==': return BoolLiteral(lv == rv)
                elif node.op == '!=': return BoolLiteral(lv != rv)
                elif node.op == '<':  return BoolLiteral(lv <  rv)
                elif node.op == '>':  return BoolLiteral(lv >  rv)
                elif node.op == '<=': return BoolLiteral(lv <= rv)
                elif node.op == '>=': return BoolLiteral(lv >= rv)
                if result is not None:
                    self.log(f"Constant Folding: {lv} {node.op} {rv} → {result}")
                    return NumberLiteral(value=result)
            return BinaryOp(left=left, op=node.op, right=right)
        elif isinstance(node, UnaryOp):
            operand = self.fold(node.operand)
            if node.op == '-' and isinstance(operand, NumberLiteral):
                self.log(f"Constant Folding: -{operand.value} → {-operand.value}")
                return NumberLiteral(value=-operand.value)
            return UnaryOp(op=node.op, operand=operand)
        return node

    def remove_dead_code(self, stmts):
        result = []
        for stmt in stmts:
            if isinstance(stmt, IfStmt):
                cond = self.fold(stmt.condition)
                if isinstance(cond, BoolLiteral):
                    if cond.value:
                        self.log("Dead Code: blok 'kagak' dibuang (kondisi selalu bener)")
                        result.extend(self.remove_dead_code(stmt.then_branch))
                    else:
                        if stmt.else_branch:
                            self.log("Dead Code: blok 'kalo' dibuang (kondisi selalu salah)")
                            result.extend(self.remove_dead_code(stmt.else_branch))
                else:
                    result.append(IfStmt(
                        condition   = cond,
                        then_branch = self.remove_dead_code(stmt.then_branch),
                        else_branch = self.remove_dead_code(stmt.else_branch) if stmt.else_branch else None
                    ))
            elif isinstance(stmt, WhileStmt):
                cond = self.fold(stmt.condition)
                if isinstance(cond, BoolLiteral) and not cond.value:
                    self.log("Dead Code: loop 'selame' dibuang (kondisi selalu salah)")
                else:
                    result.append(WhileStmt(condition=cond, body=self.remove_dead_code(stmt.body)))
            elif isinstance(stmt, VarDecl):
                result.append(VarDecl(name=stmt.name, value=self.fold(stmt.value)))
            elif isinstance(stmt, AssignStmt):
                result.append(AssignStmt(name=stmt.name, value=self.fold(stmt.value)))
            elif isinstance(stmt, PrintStmt):
                result.append(PrintStmt(expression=self.fold(stmt.expression)))
            else:
                result.append(stmt)
        return result

    def optimize(self, program):
        return Program(statements=self.remove_dead_code(program.statements))

    def report(self):
        if self.optimizations:
            print("=== Optimasi yang Dilakuin ===")
            for o in self.optimizations: print(f"  ✓ {o}")
        else:
            print("=== Kagak Ada Optimasi yang Diterapin ===")
