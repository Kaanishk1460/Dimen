# Dimen Syntax Specification

This document defines the planned syntax for Dimen. It is a design specification,
not a complete description of currently implemented lexer or parser behavior.

## File Extension

Dimen source files use the `.dimx` extension.

Example:

```text
example.dimx
```

## Comments

A comment starts with `##`. Everything from `##` to the end of the line is ignored.

```dimx
## This is a comment
x = 12 m
```

Comments do not need to begin at the start of the source line. Inline comments
are also allowed.

```dimx
x = 12 m ## distance in meters
```

## Numbers

The initial syntax supports integers and floating-point literals.

Valid examples:

```text
12
12.5
0.25
```

A decimal point must have digits on both sides. Leading-decimal and
trailing-decimal forms are not allowed.

Invalid examples:

```text
.5
1.
1.2.3
```

Scientific notation may be added in a later language revision.

The lexer emits numeric values as `NUMBER` tokens. It emits a `LexerError`
for malformed or multiple-decimal numbers.

## Unit Literals

A number and a unit may be written with or without whitespace between them.

```dimx
12m
12 m
12 m / 5 s
12m/5s
12m /5 s
```

The following seven SI base units are planned:

| Unit | Meaning |
| --- | --- |
| `m` | Meter |
| `s` | Second |
| `kg` | Kilogram |
| `A` | Ampere |
| `K` | Kelvin |
| `mol` | Mole |
| `cd` | Candela |

Units are metadata attached to numerical values. At the lexer stage, unit
names are emitted as ordinary `IDENT` tokens. The parser and semantic analyzer
will resolve these identifiers as unit names and convert them to the
appropriate `Dimensions` exponents.

A single `#` character is not a comment marker and is rejected by the lexer.
Only `##` begins a comment.

Compound units may use `/`, `*`, and integer powers.

```dimx
10 m / 2 s
3 kg * 4 m
5 m / s
6 m**2
4 s**-1
```

Whitespace does not change the meaning of an expression.

## Variables and Assignment

Variables are assigned using `=`.

```dimx
distance = 89 m
time = 25 s
speed = 89 m / 25 s
```

Variable names start with a letter or underscore and may contain letters,
digits, and underscores.

```text
valid: distance, speed1, _temperature
invalid: 1distance, distance-name
```

Assignment is only supported at statement level.

## Statements

A source file is a sequence of statements. Each statement occupies one line.

```dimx
## Calculate an average speed
distance = 100 m
time = 20 s
speed = distance / time
```

Semicolons are not part of the syntax.

## Arithmetic Operators

Dimen supports the following operators:

| Operator | Meaning |
| --- | --- |
| `+` | Addition |
| `-` | Subtraction or unary negation |
| `*` | Multiplication |
| `/` | Division |
| `**` | Exponentiation |

The lexer emits `**` as a single `DOUBLESTAR` token. Reserved words that are
not yet implemented in the parser may already be recognized as keyword tokens;
they do not affect the current arithmetic syntax.

The planned precedence is:

1. Parentheses
2. Unary `+` and `-`
3. `**`
4. `*` and `/`
5. `+` and `-`

Multiplication and division are left-associative.

```dimx
result = 10 m * 2 s
result = 10 m / 2 s
result = 10 m / (2 s)
result = 10 m + 4 m
result = -(10 m)
```

## Dimensional Rules

Dimen represents dimensions with exponent vectors over the seven SI base
dimensions:

```text
time
length
mass
electric current
temperature
amount of substance
luminous intensity
```

### Multiplication

Multiplication combines dimension exponents.

```text
length * time  -> length * time
length * length -> length^2
length / time  -> length * time^-1
```

For numeric values, quantity multiplication also multiplies the numerical values.

```dimx
area = 5 m * 4 m
## area is 20 m^2
```

Multiplying a quantity by a dimensionless scalar changes the numerical value but
preserves its dimensions.

```dimx
scaled = 3 * 12 m
## scaled is 36 m
```

### Division

Division subtracts the right quantity's dimension exponents from the left
quantity's dimension exponents.

```dimx
speed = 100 m / 5 s
## speed has dimensions length / time

time = 100 m / 10 m/s
## time has dimensions time
```

Dividing a quantity by a dimensionless scalar preserves its dimensions.

### Addition and Subtraction

Addition and subtraction require exactly matching dimensions.

Valid:

```dimx
total = 10 m + 5 m
difference = 10 s - 3 s
```

Invalid:

```dimx
invalid = 10 m + 5 s
invalid = 10 kg - 3 m
```

The compiler raises a dimensional-mismatch error for these expressions.

### Dimensionless Values

A value without a unit has all dimension exponents set to zero. It is
dimensionless and may participate in scalar arithmetic.

```dimx
ratio = 10 m / 5 m
## ratio is dimensionless
```

## Unit Powers

Integer exponents are allowed on units and compound unit expressions.

```dimx
area = 10 m**2
frequency = 5 s**-1
speed_squared = 10 m**2 / s**2
```

The exponent operator is not yet implemented and is reserved for parser and
semantic-analyzer work.

## Examples

### Valid

```dimx
distance = 120 m
time = 2 s
speed = distance / time
```

```dimx
mass = 5 kg
acceleration = 3 m / s**2
force = mass * acceleration
```

```dimx
length = 10 m
width = 4 m
area = length * width
```

### Invalid

```dimx
bad = 10 m + 5 s
bad = 10 kg - 2 m
bad = 3 m + 2 kg
```

These expressions contain dimensions that cannot be meaningfully added or
subtracted. A conforming implementation must report a compile-time
`DimensionMismatchError` or equivalent diagnostic.

## Current Implementation Status

The syntax specification is ahead of the implementation. The repository
currently has:

- A `Token` type and lexer
- Line tracking for lexer diagnostics
- `##` comments and `LexerError` handling
- Integer and decimal `NUMBER` tokens
- A single `DOUBLESTAR` token for `**`
- Identifier and reserved-keyword tokenization
- A `Dimensions` exponent-vector class
- A `NumericDimensions` quantity class
- Addition, subtraction, multiplication, and division
- Scalar and reverse scalar operations
- Basic dimensional-mismatch exceptions

Column tracking is planned for a later lexer revision. The lexer currently
passes the seven SI unit names to the parser as `IDENT` tokens.

The parser and semantic analyzer do not yet implement this full syntax.

