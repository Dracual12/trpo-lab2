"""Запуск программы расчета фигур."""

from calculations import area
from settings import APP_NAME, VERSION


def main():
    """Выводит название, версию и пример расчета."""
    print(f"{APP_NAME}, версия: {VERSION}")
    print(f"Площадь прямоугольника 4 x 3: {area(4, 3)}")


if __name__ == "__main__":
    main()
    print("Расчет завершен")
