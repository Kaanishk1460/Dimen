# Dimen

Dimen is a small, compiled programming language for physics and engineering
calculations. It checks SI dimensional types while compiling, then generates
C code with the dimensional metadata removed.

Dimen can catch errors such as adding a distance to a time, while normal
numbers, strings, and booleans can still be used in the same program.

## Features

- Lexing and parsing of `.dimx` source files
- Integer, decimal, string, and boolean literals
- Variable assignment and reassignment
- Arithmetic: `+`, `-`, `*`, `/`, `**`
- Unary `+` and `-`
- Comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`
- Semicolon and newline statement separators
- `##` line comments
- Parenthesized expressions
- SI unit annotations using `<...>` syntax
- Compile-time dimensional analysis
- The seven SI base dimensions
- Compound units and integer unit powers
- Constant-integer exponent checking
- Dimensionless scalar values
- C code generation for quantities, booleans, and strings
- Native compilation and execution through `gcc`
- Power generation through `pow()` or optimized multiplication for powers 2 and 3
- A `printl()` function for strings, quantities, and booleans
- CLI symbol inspection and generated-C output
- Source line numbers in lexer, parser, semantic, and code-generation errors

## Requirements

To run Dimen from the Python source:

- Python 3.10 or newer
- `gcc`
- A POSIX-style environment for the default compile-and-run flow

The compiler uses only the Python standard library. `gcc` is required because the
generated C source is compiled into an executable.

The repository also contains `dimen_linux_x64`, a prebuilt Linux executable.
Distribution/build directories such as `main.dist/` and
`main.onefile-build/` are generated artifacts.

## Quick Start

Run a source file and compile its generated C code:

```bash
python3 main.py path/to/program.dimx
```

Run the included engineering example:

```bash
python3 main.py Sample_Programs/sample1.dimx
```

Run the built-in sample when no file is provided:

```bash
python3 main.py
```

Inspect inferred symbol types and dimensions:

```bash
python3 main.py Sample_Programs/sample1.dimx --symbols --no-run
```

Print the generated C source:

```bash
python3 main.py Sample_Programs/sample1.dimx --emit-c --no-run
```

Compile to a native binary without running it:

```bash
python3 main.py Sample_Programs/sample1.dimx -o program --no-run
```

Write generated C to a file:

```bash
python3 main.py Sample_Programs/sample1.dimx -o program.c --no-run
```

## CLI

```text
usage: main.py [-h] [--emit-c] [--symbols] [-o OUTPUT] [--no-run] [file]
```

| Option | Purpose |
| --- | --- |
| `file` | `.dimx` source file; omitted to run the built-in sample |
| `--emit-c` | Print the generated C source |
| `--symbols` | Print variable kinds and inferred SI dimensions |
| `-o`, `--output` | Write C to a `.c` file or compile to a native executable |
| `--no-run` | Skip executing the generated program |

## Language Overview

### Variables and Literals

```dimx
title = "Dimen Example"
enabled = true
count = 3
ratio = 1.25
```

Variable names start with a letter or `_` and may contain letters, digits, and
underscores. Assignment and reassignment are supported.

### Comments

```dimx
## This is a comment
distance = 100 <m> ## Inline comments are supported
```

### Numbers

Numbers may be integers or decimal values. A decimal point must have digits on
both sides, so `.5` and `1.` are invalid. Scientific notation is not currently
implemented.

### Strings and Booleans

Strings can use single or double quotes. The supported escape sequences are
`\"`, `\'`, `\\`, `\n`, `\t`, and `\r`.

```dimx
message = "Hello"
yes = true
no = false
```

### Arithmetic and Comparisons

```dimx
area = 5.0 <m> * 4.0 <m>
speed = 100.0 <m> / 20.0 <s>
energy = 12.5 <kg> * 9.80665 <m / s ** 2> * 3.0 <m>
position = 10.0 <m> + 2.0 <m>
check = energy >= 250.0 <kg * m ** 2 / s ** 2>
```

Unary operators are supported, and exponentiation is right-associative.
Multiplication and division are left-associative.

### Statements

Statements are separated by newlines or semicolons.

```dimx
x = 10 <m>; y = 2 <s>
speed = x / y
printl("Speed:", speed)
```

### `printl`

`printl()` prints all arguments on one line. It supports quantities, booleans,
and strings.

```dimx
printl("Distance:", distance)
printl("Calculation valid?", distance > 50.0 <m>)
```

## Units and Dimensions

Units are attached with `<...>`:

```dimx
length = 10 <m>
duration = 2.5 <s>
mass = 12 <kg>
area = 4 <m ** 2>
frequency = 50 <s ** -1>
speed = length / duration
```

The supported SI base units are:

| Unit | Dimension |
| --- | --- |
| `m` | length |
| `s` | time |
| `kg` | mass |
| `A` | electric current |
| `K` | temperature |
| `mol` | amount of substance |
| `cd` | luminous intensity |

Compound units support multiplication, division, parentheses, and integer
powers:

```dimx
acceleration = 9.80665 <m / s ** 2>
force = 100 <kg * m / s ** 2>
pressure = 101325 <kg / (m * s ** 2)>
volume = 0.05 <m ** 3>
voltage = 24 <kg * m ** 2 / (s ** 3 * A)>
```

Units can also attach to an existing expression or variable:

```dimx
raw = 10
length = raw <m>
speed = (length / 2 <s>) <m / s>
```

Dimensional operations follow these rules:

- Multiplication adds dimensions.
- Division subtracts dimensions.
- Addition and subtraction require identical dimensions.
- Equality and ordering require compatible dimensions.
- Scalar multiplication and division preserve or produce dimensions as
  appropriate.
- A dimensionless value has exponents of zero in all seven base dimensions.
- Exponents on dimensional quantities must be constant integers.

Example of a dimensional mismatch:

```dimx
bad = 10 <m> + 5 <s>
```

This produces a `DimensionMismatchError` before C code is generated.

## Compiler Pipeline

The implementation is divided into clear stages:

1. [`lexer.py`](/home/kaanishk/Codes/Python/unit-base-languagae/lexer.py)
   converts source text into typed tokens and handles comments, strings,
   numbers, and lexer diagnostics.
2. [`parser.py`](/home/kaanishk/Codes/Python/unit-base-languagae/parser.py)
   creates a recursive-descent AST for assignments, expressions, calls,
   comparisons, quantities, and unit expressions.
3. [`ast_nodes.py`](/home/kaanishk/Codes/Python/unit-base-languagae/ast_nodes.py)
   defines the program and AST node types.
4. [`dimensions.py`](/home/kaanishk/Codes/Python/unit-base-languagae/dimensions.py)
   provides the seven-exponent dimension model and quantity arithmetic.
5. [`analyzer.py`](/home/kaanishk/Codes/Python/unit-base-languagae/analyzer.py)
   validates dimensions and builds the symbol table.
6. [`codegen.py`](/home/kaanishk/Codes/Python/unit-base-languagae/codegen.py)
   removes unit metadata and emits C source.
7. [`main.py`](/home/kaanishk/Codes/Python/unit-base-languagae/main.py)
   provides the CLI, binary compilation, and run flow.

The generated C program contains ordinary `double`, `bool`, and
`const char*` values. Dimensional metadata does not exist at runtime.

## Program Structure

```text
main.py                 Command-line compiler and runner
lexer.py                Tokenizer
parser.py               Recursive-descent parser
ast_nodes.py            AST data classes
analyzer.py             Semantic and dimensional analysis
dimensions.py           Dimensions and quantity arithmetic
codegen.py              C code generation and native execution
errors.py               Lexer, parser, semantic, mismatch, and codegen errors
docs/syntax_spec.md     Detailed syntax specification
Sample_Programs/        Example Dimen programs
dimen_linux_x64         Prebuilt Linux executable
```

## Example

```dimx
g = 9.80665 <m / s ** 2>
t = 3.2 <s>
y = 0.5 * g * t ** 2

printl("Fall distance (m):", y)
printl("Over 50m?", y > 50.0 <m>)
```

Run it with:

```bash
python3 main.py program.dimx
```

A complete multi-domain example is available at
[Sample_Programs/sample1.dimx](/home/kaanishk/Codes/Python/unit-base-languagae/Sample_Programs/sample1.dimx).

## Python API

The pipeline can also be used directly from Python:

```python
from main import compile_source

c_source, symbols = compile_source("""
distance = 10 <m>
time = 2 <s>
speed = distance / time
""")

print(c_source)
print(symbols)
```

`compile_source()` performs lexing, parsing, semantic analysis, and C generation.
The quantity classes are also available directly:

```python
from dimensions import Dimensions, NumericDimensions
from errors import DimensionMismatchError

length = NumericDimensions(10, Dimensions(length=1))
time = NumericDimensions(2, Dimensions(time=1))

print(length / time)
print(length + length)
```

## Diagnostics

Compiler errors include the source line and error category:

```text
[Line 3] DimensionMismatchError: Cannot add incompatible dimensions: ...
```

The current error classes are:

- `LexerError`
- `ParserError`
- `SemanticError`
- `DimensionMismatchError`
- `CodeGenError`
- `DimenError`

## Current Limitations

- No import, control-flow, loop, function-definition, class, or module syntax
  is implemented by the parser/analyzer.
- `printl()` is the only implemented call.
- Column locations are not tracked in lexer diagnostics.
- Scientific notation is not supported.
- Equality and hashing for quantity internals are limited to the implemented
  `Dimensions` behavior.
- The compiler does not emit LLVM IR or directly target a backend other than C.
- Unit conversion is not implemented: units are represented directly as SI
  dimensions.
- No automated test suite is included in the repository.

## Syntax Reference

See [docs/syntax_spec.md](/home/kaanishk/Codes/Python/unit-base-languagae/docs/syntax_spec.md)
for the complete documented syntax and implementation status.
