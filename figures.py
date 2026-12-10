"""Расчеты для квадрата и куба."""


def square_area(side):
    """Возвращает площадь квадрата."""
    return side * side


def square_perimeter(side):
    """Возвращает периметр квадрата."""
    return 4 * side


def cube_volume(edge):
    """Возвращает объем куба."""
    return edge**3


def cube_surface(edge):
    """Возвращает площадь поверхности куба."""
    return 6 * edge**2
