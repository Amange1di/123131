# Personal Finance Tracker

Приложение на PyQt6 и SQLAlchemy для учёта доходов и расходов.

## Структура

- `database/models.py` - модели SQLAlchemy
- `database/db.py` - подключение к SQLite и инициализация
- `services/transaction_service.py` - логика работы с транзакциями
- `ui/main_window.py` - главное окно приложения
- `ui/add_transaction_dialog.py` - окно добавления операции
- `main.py` - точка входа

## Запуск

1. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
2. Запустите приложение:
   ```bash
   python main.py
   ```
