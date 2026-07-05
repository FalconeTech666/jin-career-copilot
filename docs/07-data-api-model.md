# Данные И API

Версия: 0.2  
Статус: Draft

## Принципы данных

- Career data хранится отдельно от CommerceOps, Legacy и Owned Brand.
- Source of truth по Илье должен быть структурирован.
- Неподтвержденные факты нельзя использовать как уверенные claims.
- Каждый внешний документ должен иметь статус.
- История диалогов нужна для контекста, но должна быть управляемой.

## Текущие сущности

### profile

Назначение: карьерный профиль пользователя.

Поля:

- `id`;
- `name`;
- `target_roles`;
- `summary`;
- `experience`;
- `skills`;
- `languages`;
- `achievements`;
- `constraints`;
- `updated_at`.

### vacancies

Назначение: сохраненные вакансии.

Поля:

- `id`;
- `company`;
- `role`;
- `url`;
- `text`;
- `status`;
- `created_at`;
- `updated_at`.

### artifacts

Назначение: сгенерированные документы.

Поля:

- `id`;
- `vacancy_id`;
- `type`;
- `title`;
- `content`;
- `status`;
- `created_at`;
- `updated_at`.

### chat_messages

Назначение: история карьерного диалога.

Поля:

- `id`;
- `role`;
- `content`;
- `topic`;
- `created_at`.

## Будущие сущности

### applications

Для полноценного tracker:

- `id`;
- `vacancy_id`;
- `company`;
- `role`;
- `source`;
- `status`;
- `next_action`;
- `deadline`;
- `last_contact_at`;
- `notes`.

### confirmations

Для неподтвержденных claims:

- `id`;
- `artifact_id`;
- `claim`;
- `status`;
- `source`;
- `confirmed_at`.

### model_runs

Для наблюдаемости:

- `id`;
- `provider`;
- `mode`;
- `input_summary`;
- `output_summary`;
- `cost_estimate`;
- `created_at`;
- `quality_score`.

## Текущие API endpoints

| Endpoint | Метод | Назначение |
|---|---|---|
| `/api/bootstrap` | GET | Начальные данные приложения |
| `/api/chat` | POST | Карьерный диалог |
| `/api/profile` | GET/POST | Профиль |
| `/api/vacancies` | GET/POST | Вакансии |
| `/api/vacancies/<id>/analyze` | POST | Анализ вакансии |
| `/api/vacancies/<id>/package` | POST | Генерация пакета |
| `/api/artifacts/<id>/download` | GET | Экспорт Markdown |

## Правила API

- Ответы должны быть JSON.
- Ошибки должны быть человекочитаемыми.
- Внешняя отправка запрещена.
- Долгие операции позже должны перейти в task queue.
- API не должен раскрывать секреты.

## Data Quality Rules

| Правило | Зачем |
|---|---|
| Дата создания обязательна | Чтобы видеть историю |
| Статус обязателен для вакансии и артефакта | Чтобы управлять pipeline |
| Claims без источника помечаются | Чтобы не портить резюме |
| Career-домен отдельный | Чтобы не смешивать проекты |
| Удаление должно быть осознанным | Чтобы не потерять карьерную память |

