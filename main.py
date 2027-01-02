import argparse
from pathlib import Path
import sys
import subprocess
import tempfile

from errors import DimenError
from lexer import tokenize
from parser import Parser
from analyzer import SemanticAnalyzer
from codegen import CCodeGenerator, compile_and_run

def compile_source(source: str) -> tuple[str, dict]:
    """Runs lexing, parsing, semantic analysis, and C code generation."""
    tokens = tokenize(source)
    ast = Parser(tokens).parse()
    analyzer = SemanticAnalyzer(ast)
    symbols = analyzer.analyze()
    c_code = CCodeGenerator(ast, symbols, analyzer.expr_types).generate()
    return c_code, symbols

def compile_to_binary(c_source: str, output_bin: Path) -> Path:
    with tempfile.TemporaryDirectory() as tmpdir:
        c_file = Path(tmpdir) / "out.c"
        c_file.write_text(c_source, encoding="utf-8")
        subprocess.run(
            ["gcc", "-O2", "-Wall", str(c_file), "-lm", "-o", str(output_bin)],
            check=True,
        )
    return output_bin


def build_parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(
        description="Compile and run Dimen language."
    )
    cli.add_argument(
        "file",
        nargs="?",
        type=Path,
        help="Path to a source file (runs a built-in sample if omitted)."
    )
    cli.add_argument(
        "--emit-c",
        action="store_true",
        help="Print the generated C source code."
    )
    cli.add_argument(
        "--symbols",
        action="store_true",
        help="Print inferred symbol types and SI dimensions."
    )
    cli.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write generated code to this file instead of only running in a temp dir."
    )
    cli.add_argument(
        "--no-run",
        action="store_true",
        help="Skip compiling and running with gcc."
    )
    return cli

def main(argv: list[str] | None = None):
    args = build_parser().parse_args(argv)

    if args.file is not None:
        if not args.file.is_file():
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
        source = args.file.read_text(encoding="utf-8")
    else:
        source = """
        g = 9.80665 <m / s ** 2>
        t = 3.2 <s>
        y = 0.5 * g * t ** 2
        printl("Fall distance (m):", y)
        printl("Over 50m?", y > 50.0 <m>)
        """

    try:
        c_code, symbols = compile_source(source)
    except DimenError as err:
        print(err, file=sys.stderr)
        return 1

    if args.symbols:
        print("--- Symbols ---")
        for name, sym in symbols.items():
            print(f"{name:12} -> {sym.kind} | {sym.dimensions}")

    if args.emit_c:
        print("--- Generated C Code ---")
        print(c_code)


    try:
        if args.output is not None and args.output.suffix.lower() != ".c":
            bin_path = compile_to_binary(c_code, args.output)
            if not args.no_run:
                result = subprocess.run(
                    [str(bin_path.resolve())],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                if result.stdout:
                    print(result.stdout, end="")
        else:
            if args.output is not None:
                args.output.write_text(c_code, encoding="utf-8")
            if not args.no_run:
                stdout = compile_and_run(c_code)
                if stdout:
                    print(stdout, end="")

    except FileNotFoundError:
        print("Error: 'gcc' was not found on PATH.", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as err:
        print(
            f"Error: gcc compilation or execution failed (exit {err.returncode}).",
            file=sys.stderr,
        )
        return 1


    return 0

if __name__ == "__main__":
    raise SystemExit(main())
