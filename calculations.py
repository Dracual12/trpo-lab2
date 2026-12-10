"""Расчеты для прямоугольников."""


def area(width, height):
    """Возвращает площадь прямоугольника."""
    return width * height


def perimeter(width, height):
    """Возвращает периметр прямоугольника."""
    return 2 * (width + height)


def is_square(width, height):
    """Проверяет равенство сторон."""
    return width == height


def is_valid(width, height):
    """Проверяет, что обе стороны положительны."""
    return width > 0 and height > 0


def diagonal(width: float, height: float) -> float:
    """Возвращает диагональ прямоугольника с положительными сторонами.

    Пример: diagonal(3, 4) возвращает 5.0.
    При нулевой или отрицательной стороне возникает ValueError.
    """
    from math import hypot

    if not is_valid(width, height):
        raise ValueError("Стороны должны быть положительными")
    return hypot(width, height)
