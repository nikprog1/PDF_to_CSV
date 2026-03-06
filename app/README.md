# PDF to CSV — Core (мигрированное ядро)

Независимое приложение для извлечения табличных данных из PDF (в т.ч. банковских выписок) в CSV и другие форматы.

## Происхождение кода

Бизнес-логика извлечена из открытого репозитория [pdfcsv](https://github.com/stexz01/pdfcsv).

- **Copyright (c) 2025 stexz01**
- Исходный репозиторий: https://github.com/stexz01/pdfcsv
- Лицензия: MIT (см. [LICENSE](LICENSE))

## Установка

```powershell
cd app
pip install -e ".[excel]"
```

Без Excel: `pip install -e .`

## Использование

- **CLI**: `python -m app.cli path/to/file.pdf -o out.csv --columns 6`
- **Программно**: импорт `app.core.pipeline.run(...)` — см. документацию в коде.

## Структура

- `core/` — ядро (парсинг, позиционный анализ, экспорт), без зависимостей от UI.
- `cli/` — консольный интерфейс.
- `banking_keywords.py` — ключевые слова для детекции выписок (многоязычные).
