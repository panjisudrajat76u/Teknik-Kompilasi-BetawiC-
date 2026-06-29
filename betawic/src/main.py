"""
BETAWIC COMPILER - Entry Point
Compiler mini berbasis Bahasa Betawi/Jakarta

Penggunaan:
    python main.py <file.betawi>
    python main.py <file.betawi> --ast
    python main.py <file.betawi> --tokens
    python main.py <file.betawi> --output hasil.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from lexer     import Lexer,    LexerError
from parser    import Parser,   ParseError
from semantic  import SemanticAnalyzer, SemanticError
from optimizer import Optimizer
from codegen   import CodeGenerator
from ast_nodes import ASTPrinter


BANNER = """
╔══════════════════════════════════════╗
║       BetawiC Compiler v1.0          ║
║   Compiler Mini Bahasa Betawi/Jakarta ║
╚══════════════════════════════════════╝
"""


def compile_file(source_path, show_ast=False, output_path=None, run=True):
    print(BANNER)

    # 1. Baca source
    try:
        with open(source_path, 'r', encoding='utf-8') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"[Error] File kagak ketemu: {source_path}")
        sys.exit(1)

    print(f"[1/5] Baca file: {source_path}")
    print(f"      {source.count(chr(10))+1} baris, {len(source)} karakter\n")

    # 2. Lexer
    print("[2/5] Lexer - Nge-token...")
    try:
        tokens  = Lexer(source).tokenize()
        visible = [t for t in tokens if t.type.name != 'EOF']
        print(f"      {len(visible)} token dihasilin")
        if '--tokens' in sys.argv:
            for t in visible: print(f"      {t}")
    except LexerError as e:
        print(f"\n{e}"); sys.exit(1)

    # 3. Parser
    print("\n[3/5] Parser - Bikin AST...")
    try:
        ast = Parser(tokens).parse()
        print("      AST udah jadi")
    except ParseError as e:
        print(f"\n{e}"); sys.exit(1)

    if show_ast:
        print("\n--- Abstract Syntax Tree ---")
        ASTPrinter().print(ast)
        print()

    # 4. Semantic Analysis
    print("\n[4/5] Analisis Semantik...")
    sa = SemanticAnalyzer()
    sa.analyze(ast)
    ok = sa.report()
    if not ok:
        print("      Kompilasi berhenti gara-gara ada error semantik.")
        sys.exit(1)

    # 4b. Optimization
    print("\n[4b]  Optimasi Kode...")
    optimizer = Optimizer()
    ast       = optimizer.optimize(ast)
    optimizer.report()

    # 5. Code Generation
    print("\n[5/5] Generate Kode Python...")
    cg = CodeGenerator()
    cg.generate(ast)
    python_code = cg.get_code()
    print("      Kode Python udah jadi!")

    # Simpan output
    out_name = output_path or source_path.replace('.betawi', '.py')
    with open(out_name, 'w', encoding='utf-8') as f:
        f.write(python_code)
    print(f"\n[Output] Kode disimpen di: {out_name}")

    # Eksekusi
    if run:
        print("\n=== Hasil Eksekusi Program ===")
        exec(python_code, {})
        print("==============================")

    print("\n✓ Kompilasi beres, bro!")


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print("Cara pake: python main.py <file.betawi> [--ast] [--tokens]")
        sys.exit(0)
    show_ast = '--ast' in sys.argv
    out_arg  = next((sys.argv[i+1] for i, a in enumerate(sys.argv) if a == '--output'), None)
    compile_file(args[0], show_ast=show_ast, output_path=out_arg)
