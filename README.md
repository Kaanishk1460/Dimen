# Dimen

Dimen is an experimental programming language and compiler project focused on
compile-time physical-unit checking. Its goal is to catch unit mismatches before
execution and then remove dimensional metadata when producing code.

An example of the problem Dimen intends to prevent is accidentally adding
distance to time or representing a speed with the wrong dimensions.

## Why Dimen

Physical-unit bugs can be difficult to detect because many quantities are stored
as ordinary numbers. Dimen uses dimensions as part of the type system so that
operations are checked before the program runs.

The planned compiler pipeline is:

1. Lexer: convert source text into tokens.
2. Parser: build an abstract syntax tree.
3. Semantic analyzer: perform dimensional analysis.
4. Optimizer: simplify verified expressions.
5. Code generator: emit unit-free C or LLVM IR.
6. Native compilation: compile the generated code with a C or LLVM toolchain.

Dimensional metadata is intended to exist only during compilation. The generated
program should contain ordinary numeric values without runtime unit checks.

## Current Progress

The repository currently contains the beginnings of two compiler components:

- `lexer.py` contains a basic `Token` model and lexer implementation that is
  still under development.
- `dimensions.py` contains dimensional exponent vectors and quantity arithmetic.
- `errors.py` contains `DimensionMismatchError` for incompatible quantities.

### Dimensional model

`Dimensions` represents the seven SI base dimensions:

- Time
- Length
- Mass
- Electric current
- Temperature
- Amount of substance
- Luminous intensity

Each exponent describes a dimension's power. For example, a velocity can be
represented as length to the first power divided by time to the first power.

### Quantity arithmetic

`NumericDimensions` combines a numeric value with a `Dimensions` value.

```python
from dimensions import Dimensions, NumericDimensions

length = NumericDimensions(10, Dimensions(length=1))
time = NumericDimensions(2, Dimensions(time=1))

length * 2       # 20 m
2 * length       # 20 m
length / 2       # 5 m
2 / length       # 0.2 m^-1
length / time    # 5 m/s
```

Quantity multiplication adds dimension exponents. Quantity division subtracts
them. Scalar multiplication and division preserve the quantity's dimensions.

Adding or subtracting quantities requires matching dimensions:

```python
length + length  # 20 m
length - length  # 0 m
length + time    # raises DimensionMismatchError
```

`DimensionMismatchError` represents dimensional incompatibility. Python's
`NotImplemented` sentinel is used when an operator receives an unsupported
operand type.

## Project Structure

```text
lexer.py       Basic token and lexer implementation
dimensions.py  Dimensional and numeric quantity arithmetic
errors.py      Compiler exception classes
README.md      Project overview and development log
```

## Running the Prototype

Dimen currently requires Python 3 and no external packages.

```bash
python3 dimensions.py
python3 lexer.py
```

The modules will provide automated tests and command-line entry points as later
compiler stages are implemented.

## Planned Features

- A complete lexer and source-position tracking
- Unit identifiers such as `m`, `s`, `kg`, `km`, and `min`
- A recursive-descent parser
- An abstract syntax tree
- Compile-time dimensional type checking
- Unit conversion and scaling
- Constant folding
- C code generation
- Generated-code compilation and execution
- LLVM IR generation
- Clear source diagnostics for illegal operations
- Automated tests covering valid and invalid dimensional expressions

## Limitations

This is an early prototype. It does not yet:

- Parse Dimen source code
- Recognize unit names in source
- Convert between unit scales
- Add source locations to compiler errors
- Generate C or LLVM IR
- Fully implement equality, hashing, or string rendering for every public type
- Provide a command-line interface
- Have an automated test suite

## Development Direction

The project is being developed in stages. The next work should remain focused on
the compiler foundation:

1. Complete the lexer.
2. Define the source syntax.
3. Implement the parser and AST.
4. Use the dimensional classes during semantic analysis.
5. Add unit scaling and source diagnostics.
6. Generate C code only after dimensional validation succeeds.

The implementation will be kept in standard-library Python until external tools
become necessary. A test framework and package manager can be introduced when
they provide a clear benefit.
