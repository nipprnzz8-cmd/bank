# NOLIMIN BANK PRO

Полноценный демонстрационный банковский веб-проект: HTML templates + CSS + JavaScript, Python Flask, SQLAlchemy, PostgreSQL (Docker) или SQLite (локально по умолчанию).

## Запуск быстро (SQLite)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```
Откройте http://127.0.0.1:5000

## Запуск с PostgreSQL
Скопируйте `.env.example` в `.env`, установите Docker и запустите:
```bash
docker compose up --build
```
Откройте http://localhost:8000

## Демонстрационные учётные записи
- Администратор: `admin` / `admin`
- Пользователь: `demo` / `demo12345`

Учётная запись admin/admin автоматически создаётся только при первом создании базы. Это намеренно небезопасный пароль для локальной демонстрации. Не публикуйте приложение с этими учётными данными и не используйте их в реальном сервисе.

## Реализовано
- Серверная проверка роли ADMIN на каждом маршруте `/admin`.
- Регистрация, вход, выход, хеширование паролей, CSRF для форм.
- Личный кабинет, скрытие баланса, операции, поиск истории.
- Виртуальные демонстрационные карты и управление статусом администратором.
- Пополнение и переводы между тестовыми счетами.
- Admin dashboard: статистика, таблицы, поиск пользователей, создание тестового пользователя, блокировка, журнал, настройки.
- Адаптивное нижнее меню на мобильных устройствах.

## Важные ограничения и безопасность
Это учебный проект, не настоящий банк. Балансы и карты виртуальные. Вводите только вымышленные данные. Для реального публичного размещения замените admin/admin, установите случайный SECRET_KEY, включите HTTPS и COOKIE_SECURE=1, добавьте rate limiting, MFA, миграции Alembic, полноценный аудит, CSP/security headers, резервные копии, тесты, блокировки строк БД для конкурентных операций и защиту от CSRF для всех изменяющих запросов. Админ-маршруты уже проверяют роль на сервере; скрытие ссылок в интерфейсе не является механизмом авторизации.


## NOLIMIN BANK — Private RUB edition
- Public registration is disabled; the administrator creates member accounts.
- New members receive a zero RUB virtual balance.
- The bundled demo user and sample data are removed at application startup.
- Internal balance movements are virtual ledger entries only; no real payments are processed.
- Configure ADMIN_USERNAME, ADMIN_PASSWORD (12+ characters), and SECRET_KEY in Render Environment before inviting friends.
- If an administrator already exists in the database, deployment does not overwrite that account's password.
- Virtual accounts are fictional and are not valid payment instruments.
