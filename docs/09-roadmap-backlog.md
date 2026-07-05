# Roadmap И Backlog

Версия: 0.2  
Статус: Draft

## Фаза 0. Навести порядок в продукте

Статус: in progress.

Цель: остановить хаотичное развитие и зафиксировать, чем является Jin.

Результат:

- декомпозиция продукта;
- бизнес-анализ;
- системный анализ;
- SRS;
- архитектура;
- UX направление;
- backlog.

## Фаза 1. Career Cockpit MVP

Цель: сделать приложение, которым реально можно пользоваться как карьерным
диалоговым cockpit.

Состав:

- главный экран "Карьерный диалог";
- улучшенный glass UI;
- compact profile Jin;
- сохранение истории;
- career-scope ответы;
- базовый tracker;
- понятная навигация.

## Фаза 2. Vacancy Pipeline 1.0

Цель: стабильный процесс от вакансии до пакета.

Состав:

- ввод URL/текста;
- извлечение требований;
- fit/gap;
- package generator;
- needs confirmation;
- Markdown export.

## Фаза 3. Career Profile 1.0

Цель: сделать профиль полноценным source of truth.

Состав:

- редактор профиля;
- роли и навыки;
- достижения;
- проекты;
- языки;
- ограничения;
- импорт из memory.

## Фаза 4. Model Router

Цель: повысить качество без постоянного расхода API.

Состав:

- локальный provider;
- paid API provider;
- routing rules;
- cost guardrails;
- logs of model runs.

## Фаза 5. Platform 2.0 Base

Цель: подготовить Jin как первый модуль большой платформы.

Состав:

- общий shell;
- agent registry;
- shared visual system;
- domain memory walls;
- unified task/execution view.

## Immediate Backlog

| ID | Приоритет | Задача | Acceptance Criteria |
|---|---|---|---|
| JIN-001 | P0 | Утвердить декомпозицию продукта | пользователь подтвердил или дал правки |
| JIN-002 | P0 | Переработать главный экран под Career Dialogue | Чат является главным центром приложения |
| JIN-003 | P0 | Очистить UI до glass / Apple-like стиля | Меньше визуального шума, компактные кнопки |
| JIN-004 | P0 | Сделать русские labels во всем MVP | Нет случайного английского в UI |
| JIN-005 | P1 | Спроектировать tracker model | Есть поля application status / next action |
| JIN-006 | P1 | Добавить claims-to-confirm блок | Пакет показывает неподтвержденные факты |
| JIN-007 | P1 | Улучшить vacancy pipeline progress | Видно шаг, статус и результат |
| JIN-008 | P1 | Добавить backup/export SQLite | Можно сохранить данные |
| JIN-009 | P2 | Подключить local model provider | Рутинные задачи без paid API |
| JIN-010 | P2 | Добавить DOCX export | Черновик можно открыть в Word |
| JIN-011 | P2 | Добавить smoke tests API | Проверяются ключевые endpoints |
| JIN-012 | P3 | Подготовить platform shell spec | Jin готова стать частью общей платформы |

## Рекомендуемый следующий шаг

Не кодить сразу новые красивые элементы. Сначала утвердить:

1. `01-product-decomposition.md`
2. `02-business-analysis.md`
3. `03-system-analysis.md`
4. `04-requirements-srs.md`

После этого берем `JIN-002` и `JIN-003`: главный карьерный диалог и новый
визуальный стиль.

