# 🔐 Document Access Control System (ACL)

## 📌 Описание проекта

Проект представляет собой backend‑приложение на Django + DRF с реализацией:

-   JWT-аутентификации (access + refresh)
-   Мягкого удаления пользователей
-   Object-Level ACL (Access Control List)
-   Разграничения прав доступа 401 / 403
-   Административного управления правами
-   Docker-развертывания

Система позволяет управлять доступом пользователей к конкретным
документам на уровне отдельных операций (read / update / delete).

------------------------------------------------------------------------

# 🏗 Архитектура доступа

Используется гибридная модель:

-   **Role-Based Access Control (RBAC)** --- глобальная роль `admin`
-   **Access Control List (ACL)** --- индивидуальные права на каждый
    документ

## Сущности

### User

-   id (UUID)
-   email
-   role: `admin` \| `user`
-   first_name
-   last_name
-   middle_name
-   email
-   is_active
-   password_hash
-   created_at
-   updated_at

### Document

-   id (UUID)
-   title
-   content
-   owner → User
-   created_at
-   updated_at

### DocumentPermission (ACL)

-   document → Document
-   user → User
-   can_read (bool)
-   can_update (bool)
-   can_delete (bool)
-   created_at
-   уникальность пары (document, user)

------------------------------------------------------------------------

# 🔎 Логика принятия решений

При обращении к документу:

1.  Если пользователь не аутентифицирован → **401**
2.  Если роль `admin` → полный доступ
3.  Если пользователь владелец документа → полный доступ
4.  Иначе проверяется ACL-запись:
    -   GET → требуется can_read
    -   PATCH → требуется can_update
    -   DELETE → требуется can_delete
5.  Если права отсутствуют → **403**

6. Если can_update или can_delete = True, автоматически
включается can_read

------------------------------------------------------------------------

# 🚀 Запуск проекта

## 🔹 1. Через Docker (рекомендуется)

### Запуск

docker compose up --build

Автоматически заполняется БД тестовыми данными, выполняются миграции и выполняется runserver

Тестовые аккаунты будут доступны после запуска контейнера:

admin@test.com : admin12345
user1@test.com : user12345
user2@test.com : user12345

Приложение будет доступно на:

http://localhost:8000/register

------------------------------------------------------------------------

## 🔹 2. Локальный запуск без Docker

### Установка зависимостей

pip install -r requirements.txt

### Миграции

python manage.py makemigrations
python manage.py migrate

### Запуск

python manage.py runserver

------------------------------------------------------------------------

# 🔑 API Основные эндпоинты

## Аутентификация

POST /api/register
POST /api/login
POST /api/logout
POST /api/refresh

## Пользователь

GET /api/me
PATCH /api/me
DELETE /api/me

## Документы

GET /api/documents/
POST /api/documents/
GET /api/documents/`<id>`{=html}/
PATCH /api/documents/`<id>`{=html}/
DELETE /api/documents/`<id>`{=html}/

## ACL (admin only)

GET /api/document-permissions/?document=`<id>`{=html}/
POST /api/document-permissions/
PATCH /api/document-permissions/`<id>`{=html}/
DELETE /api/document-permissions/`<id>`{=html}/

------------------------------------------------------------------------

# 🧪 Проверка 401 / 403

-   Нет токена → 401
-   Есть токен, но нет прав → 403
-   Есть ACL с нужными правами → 200

------------------------------------------------------------------------

# 🛠 Технологии

-   Python 3.12
-   Django 6
-   DRF
-   PostgreSQL 16
-   Docker / Docker Compose

------------------------------------------------------------------------

# 📦 Особенности реализации

-   JWT access токен stateless
-   Refresh токены хранятся в БД
-   Logout ревокает refresh токен
-   Мягкое удаление пользователя через is_active
-   ACL реализован через отдельную таблицу DocumentPermission

------------------------------------------------------------------------

# 📎 Итог

Проект демонстрирует:

✔ корректную реализацию аутентификации
✔ разграничение доступа 401 / 403
✔ object-level ACL
✔ админское управление правами
✔ docker-развертывание
✔ тестовые данные для демонстрации
