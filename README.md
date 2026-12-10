# Расчет фигур

Лабораторная работа 2. Непрерывная интеграция и подготовка выпуска.

## Установка и запуск

Требуется Python 3.12.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -B main.py
```

## Проверки

```sh
python3 -m black --check .
python3 -m unittest discover -v
```

Семь тестов проверяют прямоугольник, квадрат, куб, положительные стороны и диагональ.
Функция `diagonal(3, 4)` возвращает `5.0`. Для неположительных сторон возникает `ValueError`.

## CI/CD

В `.github/workflows/main.yml` настроен workflow CI:

1. `build` устанавливает зависимости, проверяет Black и запускает unittest.
2. `docs` после успешного build генерирует HTML-документацию pdoc.
3. Документация сохраняется как артефакт каждого успешного запуска.
4. При push в main документация дополнительно коммитится в ветку `documentation`.

Workflow запускается на push (кроме documentation), Pull Request в main и тег версии.
Main защищена обязательными проверками build и docs, включая администраторов.
Изменения поступают через Pull Request; включенное auto-merge ожидает проверок.

## Ветки

- `main`: проверенная версия программы.
- `development`: разработка расчета диагонали.
- `feature-fail`: демонстрация падающего теста и исправления.
- `release`: подготовка версии 1.4.0.
- `documentation`: HTML, собранный GitHub Actions.

## Документация API

```sh
python3 -m pdoc -o docs calculations figures messages settings main
```

Открыть `docs/index.html`. Готовый вариант доступен в артефакте documentation
на странице успешного запуска Actions. В `build.json` указаны версия и коммит,
по которым сформирована документация. Обновлять HTML вручную не требуется.

## Локальный хук из первой работы

```sh
cp hooks/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Хук проверяет код перед локальным коммитом. GitHub Actions независимо
проверяет отправленный код и блокирует слияние при ошибке тестов.
