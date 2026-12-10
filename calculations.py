def area(width, height):
    return width * height


def perimeter(width, height):
    return 2 * (width + height)


def is_square(width, height):
    return width == height


def is_valid(width, height):
    return width > 0 and height > 0
