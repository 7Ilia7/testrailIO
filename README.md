# Test Management (MVP)

Самостоятельно хостимая система управления тестированием (TestRail-like) для QA-команд.

## Структура проекта

```
backend/
  config/
  apps/
    projects/
    testcases/
    testruns/
    users/
  manage.py
  requirements.txt
frontend/
  app/
  components/
  services/
  package.json
.env.example
```

## Быстрый старт

1) Создайте `.env` из примера:
```
cp .env.example .env
```

2) Backend:
```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

3) Frontend:
```
cd frontend
npm install
npm run dev
```

Откройте интерфейс: `http://localhost:3000`
Админка Django: `http://localhost:8000/admin/`

## Локальный запуск (кратко)

Backend:
```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000 --noreload
```

Frontend:
```
cd frontend
npm install
npm run dev
```

Открыть: `http://localhost:3000`

## Доступ для внешних пользователей (туннель)

Мы используем Localtunnel для быстрого внешнего доступа к админке/API.

1) Запустите туннель:
```
env npm_config_cache=./frontend/.npm-cache npx localtunnel --port 8000
```

2) Получите публичную ссылку (например `https://xxxxx.loca.lt`) и отправьте её:
```
https://<url>.loca.lt/admin/
```

3) Пароль туннеля:
```
curl https://loca.lt/mytunnelpassword
```
Это значение нужно ввести на промежуточной странице Localtunnel.

Примечание: для работы админки через туннель добавлен `CSRF_TRUSTED_ORIGINS` в `backend/config/settings.py`.

## API (кратко)

- JWT:
  - `POST /api/auth/token/`
  - `POST /api/auth/token/refresh/`
- Projects: `/api/projects/`
- Test suites: `/api/testcases/suites/`
- Test cases: `/api/testcases/cases/`
- Test runs: `/api/testruns/`
  - Добавить кейсы: `POST /api/testruns/{id}/add-cases/`
  - Сводка: `GET /api/testruns/{id}/summary/`
- Run cases: `/api/testruns/run-cases/`
  - Обновить статус: `POST /api/testruns/run-cases/{id}/update-status/`

## Примечания

- Все ключевые комментарии и аннотации в коде ведутся на русском языке.
- База по умолчанию SQLite, но можно переключиться на Postgres через `.env`.
