from errors import DimensionMismatchError
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Dimensions:
    time: int = 0
    length: int = 0
    mass: int = 0
    current: int = 0
    temperature: int = 0
    amount: int = 0
    luminous_intensity: int = 0

    def __add__(self, other):
        return Dimensions(
            self.time + other.time,
            self.length + other.length,
            self.mass + other.mass,
            self.current + other.current,
            self.temperature + other.temperature,
            self.amount + other.amount,
            self.luminous_intensity + other.luminous_intensity
        )
    def __sub__(self, other):
        return Dimensions(
            self.time - other.time,
            self.length - other.length,
            self.mass - other.mass,
            self.current - other.current,
            self.temperature - other.temperature,
            self.amount - other.amount,
            self.luminous_intensity - other.luminous_intensity
        )

    # Inside Dimensions in dimensions.py:
    def __pow__(self, exponent: int):
        return Dimensions(
            self.time * exponent,
            self.length * exponent,
            self.mass * exponent,
            self.current * exponent,
            self.temperature * exponent,
            self.amount * exponent,
            self.luminous_intensity * exponent,
        )


    def __eq__(self, value):
        if not isinstance(value, Dimensions):
            return False
        return (
            self.time == value.time and
            self.length == value.length and
            self.mass == value.mass and
            self.current == value.current and
            self.temperature == value.temperature and
            self.amount == value.amount and
            self.luminous_intensity == value.luminous_intensity
        )
    def __repr__(self):
        return f"Dimensions(time={self.time}, length={self.length}, mass={self.mass}, current={self.current}, temperature={self.temperature}, amount={self.amount}, luminous_intensity={self.luminous_intensity})"
    def __str__(self):
        return f"Dimensions(time={self.time}, length={self.length}, mass={self.mass}, current={self.current}, temperature={self.temperature}, amount={self.amount}, luminous_intensity={self.luminous_intensity})"

class NumericDimensions:
    def __init__(self, value, dimensions):
        self.value = value
        self.dimensions = dimensions

    def __add__(self, other):
        if not isinstance(other, NumericDimensions):
            return NotImplemented

        if self.dimensions != other.dimensions:
            raise DimensionMismatchError(
                "Cannot add quantities with different dimensions."
                )

        return NumericDimensions(self.value + other.value, self.dimensions)

    def __sub__(self, other):
        if not isinstance(other, NumericDimensions):
            return NotImplemented

        if self.dimensions != other.dimensions:
            raise DimensionMismatchError(
                "Cannot subtract quantities with different dimensions."
                )
        return NumericDimensions(self.value - other.value, self.dimensions)

    def __mul__(self, other):
        if isinstance(other, bool):
            raise TypeError("Cannot multiply with a boolean.")
        if isinstance(other, (int, float)):
            return NumericDimensions(self.value * other, self.dimensions)
        elif isinstance(other, NumericDimensions):
            new_dimensions = self.dimensions + other.dimensions
            return NumericDimensions(self.value * other.value, new_dimensions)
        else:
            return NotImplemented

    def __truediv__(self, other):

        if isinstance(other, bool):
            raise TypeError("Cannot divide with a boolean.")
        if isinstance(other, (int, float)):
            return NumericDimensions(self.value / other, self.dimensions)
            
        elif isinstance(other, NumericDimensions):
            new_dimensions = self.dimensions - other.dimensions
            return NumericDimensions(self.value / other.value, new_dimensions)
        else:
            return NotImplemented

    def __rmul__(self, other):
        if isinstance(other, bool):
            raise TypeError("Cannot multiply with a boolean.")
        if isinstance(other, (int, float)):
            return self * other
        return NotImplemented

    def __rtruediv__(self, other):
        if isinstance(other, bool):
            raise TypeError("Cannot divide with a boolean.")
        if isinstance(other, (int, float)):
            return NumericDimensions(other, Dimensions()) / self
        return NotImplemented
        

    def __repr__(self):
        return f"{self.value} [{self.dimensions}]"
    def __str__(self):
        return f"{self.value} [{self.dimensions}]"


DIMENSIONLESS = Dimensions()


if __name__ == "__main__":
    quantity = NumericDimensions(192, Dimensions(length=1))
    print(2*quantity)  