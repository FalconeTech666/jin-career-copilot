# Архитектура C4

Версия: 0.2  
Статус: Draft

## Уровень 1: Context

```mermaid
flowchart LR
    I["пользователь"] --> J["Jin Career Cockpit"]
    J --> DB["Локальная SQLite база"]
    J --> MEM["Career memory files"]
    J --> LM["Опциональная локальная LLM"]
    J --> EXP["Markdown / DOCX / PDF exports"]
    I --> REC["Рекрутеры / компании"]
    J -. "только draft, без автоотправки" .-> REC
```

Jin находится между Ильей и внешним рынком вакансий. Она готовит решения и
черновики, но не совершает внешние действия без пользователя.

## Уровень 2: Containers

```mermaid
flowchart TB
    UI["Frontend: HTML/CSS/JS"]
    API["Backend: Flask/Python"]
    DB["SQLite: jin.sqlite"]
    FILES["Career memory / exports"]
    ROUTER["Model Router"]
    LLM["Local/API model"]

    UI --> API
    API --> DB
    API --> FILES
    API --> ROUTER
    ROUTER --> LLM
```

## Уровень 3: Components

```mermaid
flowchart TB
    API["Flask app.py"]
    CHAT["Career chat service"]
    VAC["Vacancy pipeline service"]
    PROF["Profile service"]
    ART["Artifact generator"]
    TRACK["Tracker service"]
    STORE["SQLite repository"]
    EXPORT["Export service"]

    API --> CHAT
    API --> VAC
    API --> PROF
    API --> ART
    API --> TRACK
    API --> STORE
    API --> EXPORT
```

## Текущие физические файлы

| Файл | Роль |
|---|---|
| `jin/app.py` | Flask backend, API, SQLite, генерация ответов |
| `jin/static/index.html` | UI shell |
| `jin/static/app.css` | Visual system |
| `jin/static/app.js` | Frontend state and API calls |
| `jin/data/jin.sqlite` | Local database |
| `jin/run-jin-desktop.cmd` | Local start script |
| `iron_horde/memory/domains/career/` | Career memory and decisions |
| `jin/docs/` | Product documentation |

## Архитектурные решения

### ADR-01: Local-first

Решение: Jin работает локально на ПК пользователя.  
Причина: приватность, низкая стоимость, контроль данных.  
Последствие: нужно самостоятельно решать backup, updates и local model routing.

### ADR-02: Flask + static frontend для MVP

Решение: MVP остается простым: Flask backend и статический frontend.  
Причина: скорость разработки и понятность.  
Последствие: позже можно обернуть в Tauri/Electron, не меняя доменную логику.

### ADR-03: SQLite как первая база

Решение: использовать SQLite.  
Причина: локально, просто, достаточно для одного пользователя.  
Последствие: при росте платформы понадобится migration strategy.

### ADR-04: Модули вместо одного монолита UI

Решение: Chat, Vacancy Pipeline, Tracker, Profile, Artifacts - отдельные
логические модули.  
Причина: Jin должна масштабироваться в платформу 2.0.  
Последствие: потребуется строгая структура frontend/backend.

## Будущая архитектура

Возможное развитие:

- Tauri shell для настоящего desktop app;
- локальная модель через Ollama / LM Studio;
- очередь задач для долгих операций;
- отдельный shared platform core для других агентов;
- encrypted local storage для sensitive данных;
- plugin/tool registry для Орды.

