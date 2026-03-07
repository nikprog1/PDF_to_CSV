# PDF → CSV (Tkinter)

Минимальное desktop‑приложение для извлечения табличных данных из PDF (банковские выписки и др.) с предпросмотром и экспортом в CSV.

Бизнес‑логика основана на проекте [pdfcsv](https://github.com/stexz01/pdfcsv) (stexz01). Лицензия: MIT.

## Возможности

- Загрузка PDF
- Предпросмотр распознанных строк в таблице
- Выгрузка результата в CSV (UTF‑8)

## Установка

```powershell
cd C:\Work\pdfcsv
pip install -e ./app
pip install -r mini_pdf_app/requirements.txt
```

## Запуск

```powershell
cd C:\Work\pdfcsv
python -m mini_pdf_app.ui.main_tk
```

## Требования

- Python 3.8+
- pdfplumber
- пакет `app` (ядро pdf→CSV)
