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
