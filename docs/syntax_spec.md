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

The initial syntax supports decimal integers and floating-point literals.

Valid examples:

```text
12
12.5
0.25
```

Scientific notation may be added in a later language revision.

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

Units are metadata attached to numerical values. Unit names and compound units
are resolved by the lexer and semantic analyzer.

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

- A basic `Token` and lexer scaffold
- A `Dimensions` exponent-vector class
- A `NumericDimensions` quantity class
- Addition, subtraction, multiplication, and division
- Scalar and reverse scalar operations
- Basic dimensional-mismatch exceptions

The lexer and parser do not yet implement this full syntax.