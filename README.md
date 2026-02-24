# AccessControlService

## Быстрый старт

### Локально (sqlite)

1. Установить зависимости:
```bash
pip install -r requirements.txt
```
2. Создать `.env` по примеру `.env.example`.
3. Выполнить миграции:
```bash
python manage.py migrate
```
4. Запустить сервер:
```bash
python manage.py runserver
```

### Docker (postgres + web)

```bash
docker compose up --build
```

Сервер: `http://127.0.0.1:8000`

## Что реализовано

- Собственная аутентификация на JWT (без использования `simplejwt` как основной логики).
- Пользовательский модуль `accounts`:
1. Регистрация по `email + пароль + ФИО`.
2. Логин по `email + пароль`.
3. Logout с отзывом `refresh` токена (`RevokedToken` blacklist по `jti`).
4. `GET/PUT/PATCH/DELETE /api/accounts/me/`.
5. Мягкое удаление (`is_active=False`) + logout.
- Система разграничения доступа `access` с отдельными таблицами и API управления.
- Mock-ресурсы `mockapp` для демонстрации `401/403`.

## Схема управления доступом

### Таблицы

1. `users` (`accounts.User`):
- `email` (уникальный логин)
- `last_name`, `first_name`, `middle_name` (ФИО)
- `is_active`, `is_staff`, `is_superuser`

2. `revoked_tokens` (`accounts.RevokedToken`):
- `jti` (уникальный идентификатор токена)
- `token_type` (`access|refresh`)
- `revoked_at`, `expires_at`

3. `access_roles` (`access.Role`):
- роль (`admin`, `user`, ...)

4. `access_resources` (`access.Resource`):
- защищаемые ресурсы (`documents`, `reports`, ...)

5. `access_actions` (`access.Action`):
- действия (`read`, `manage`, ...)

6. `access_rules` (`access.AccessRule`):
- правило `role + resource + action -> is_allowed`

7. `access_user_roles` (`access.UserRole`):
- назначение ролей пользователю

### Логика авторизации

1. Если пользователь не аутентифицирован, DRF возвращает `401 Unauthorized`.
2. Если пользователь аутентифицирован, но нет разрешающего правила, возвращается `403 Forbidden`.
3. Если есть разрешающее правило `is_allowed=True`, ресурс выдается.

## Тестовые данные (миграция `access.0002_seed_test_data`)

1. Роли: `admin`, `user`.
2. Ресурсы: `documents`, `reports`.
3. Действия: `read`, `manage`.
4. Правила:
- `admin` -> полный доступ ко всем ресурсам/действиям.
- `user` -> разрешен `documents.read`, запрет на `reports.read`.
5. Суперпользователю автоматически назначается роль `admin`.

## API

### Accounts

- `POST /api/accounts/register/`
- `POST /api/accounts/login/`
- `POST /api/accounts/logout/`
- `GET /api/accounts/me/`
- `PATCH /api/accounts/me/`
- `PUT /api/accounts/me/`
- `DELETE /api/accounts/me/`

### Access (только роль `admin`)

- `GET/POST /api/access/roles/`
- `GET/PATCH/DELETE /api/access/roles/{id}/`
- `GET/POST /api/access/user-roles/`
- `DELETE /api/access/user-roles/{id}/`
- `GET/POST /api/access/resources/`
- `GET/POST /api/access/actions/`
- `GET/POST /api/access/rules/`
- `GET/PATCH/DELETE /api/access/rules/{id}/`

### Mock business objects

- `GET /api/mock/documents/`
- `GET /api/mock/reports/`

## Что убрано как неиспользуемое

- `main.py`
- шаблонные пустые `tests.py` в приложениях
- шаблонные пустые `mockapp/admin.py`, `mockapp/models.py`
- неиспользуемые зависимости: `djangorestframework_simplejwt`, `pillow`
