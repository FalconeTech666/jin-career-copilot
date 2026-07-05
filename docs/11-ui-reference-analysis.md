# UI Reference Analysis: Jin

Версия: 0.1  
Статус: Draft  
Цель: собрать сильные референсы для функционала и внешнего вида Jin.

## Вывод

Jin должна брать функциональную логику у карьерных продуктов, а качество
интерфейса - у лучших AI/work/productivity приложений.

Главная формула:

**Teal/Huntr/Simplify по job-search функциональности + Claude/ChatGPT по AI
workflow + Linear/Notion по чистоте продуктового интерфейса.**

## Референсы по карьерному функционалу

### 1. Teal

Ссылка: https://www.tealhq.com/

Что важно:

- единое место для job opportunities;
- сохранение вакансий из разных job boards;
- job tracker;
- resume analysis;
- несколько версий резюме;
- Chrome extension как быстрый сборщик вакансий.

Что берем для Jin:

- идею `Career CRM`;
- сохранение вакансий в один tracker;
- связь вакансии, резюме и статуса;
- будущий browser capture сценарий.

Что не берем:

- перегруз маркетинговыми score;
- зависимость от cwarehouse contactd-first модели;
- generic resume-builder ощущение.

### 2. Huntr

Ссылка: https://huntr.co/

Что важно:

- job tracker;
- tailored resumes;
- cover letters;
- contact tracker;
- kanban view;
- сохранение описаний, зарплат, контактов, документов.

Что берем для Jin:

- статусы application pipeline;
- карточку вакансии как CRM entity;
- notes, contacts, deadlines;
- visual board для откликов.

Что не берем:

- слишком CRM-heavy подход для первого MVP;
- autofill как центральный сценарий.

### 3. Simplify Copilot

Ссылка: https://simplify.jobs/copilot

Что важно:

- autofill applications;
- tailored resumes and cover letters;
- автоматическое сохранение application в dashboard;
- AI помогает отвечать на вопросы формы.

Что берем для Jin:

- flow "один профиль -> много откликов";
- AI-generated answers под конкретную вакансию;
- идею автоматического tracker update после действия.

Что не берем сейчас:

- автоматическую отправку;
- auto-fill внешних форм;
- browser automation в MVP.

### 4. Rezi

Ссылка: https://www.rezi.ai/

Что важно:

- AI resume builder;
- ATS optimization;
- resume + cover letter package;
- score / recommendations.

Что берем для Jin:

- structured CV quality check;
- блок `что усилить`;
- связь вакансии и CV draft;
- future ATS-style review.

Что не берем:

- чистый resume-builder фокус;
- превращение Jin в шаблонизатор документов.

## Референсы по AI workflow

### 5. ChatGPT Desktop

Ссылка: https://chatgpt.com/features/desktop/

Что важно:

- desktop access;
- быстрый вызов с любого места;
- работа с файлами, screenshots и контекстом;
- companion window logic.

Что берем для Jin:

- локальное app-like окно;
- быстрый доступ;
- ощущение "помощник рядом", а не сайт;
- позже hotkey / companion mode для быстрого карьерного вопроса.

### 6. Claude Artifacts

Ссылка: https://support.claude.com/en/articles/9487310-what-are-artifacts-and-how-do-i-use-them

Что важно:

- отдельное окно для значимого результата;
- чат и artifact живут рядом;
- удобно редактировать, смотреть и возвращаться к результату.

Что берем для Jin:

- отдельную область результата;
- CV/cover letter/interview prep как artifacts;
- связь чата и документа;
- возможность итераций по конкретному документу.

## Референсы по product/work UI

### 7. Linear

Ссылка: https://linear.app/

Что важно:

- минималистичная структура;
- скорость;
- фокус;
- product/team workflow;
- tasks/issues/projects без лишней визуальной каши.

Что берем для Jin:

- чистую левую навигацию;
- компактные задачи/статусы;
- быстрые transitions;
- минимум лишних панелей.

### 8. Notion

Ссылка: https://www.notion.com/

Что важно:

- docs + projects + knowledge base;
- одно место для разных типов работы;
- структурные страницы;
- гибкость.

Что берем для Jin:

- career knowledge base;
- профиль как structured page;
- документы и tracker в одной системе;
- будущий режим "career wiki".

## Рекомендуемая структура Jin после анализа

### Главный экран

- `Command Rail`: навигация и режимы.
- `Main Workspace`: чат или pipeline.
- `Agent Inspector`: Jin, состояние, action map.

### Главные режимы

1. `Карьерный диалог`
2. `Вакансия -> пакет`
3. `Отклики`
4. `Профиль`
5. `Документы`
6. `Настройки модели`

### Главные сущности

- `Career Profile`
- `Vacancy`
- `Application`
- `Artifact`
- `Recruiter Contact`
- `Interview Prep`
- `Confirmation Claim`

## Что это значит для дизайна

### Не делать

- превращать приложение в таблицу;
- делать просто "чат + картинка";
- прятать готовые документы в тексте сообщений;
- перегружать правую панель;
- делать action map чистой декорацией.

### Делать

- центрировать работу вокруг действия пользователя;
- показывать понятный статус агента;
- отделять chat от artifacts;
- дать tracker как CRM, но не перегружать его;
- сделать красивый, спокойный, дорогой visual tone.

## Предварительный UX verdict

Текущий layout выбран правильно. Его не нужно ломать. Его нужно довести:

- левую панель сделать более точной;
- центральный чат сделать главным и спокойным;
- pipeline сделать понятнее и статуснее;
- правую карту действий связать с реальными событиями;
- tracker развить в application CRM;
- добавить отдельный профиль и документы.

## Источники

- Teal: https://www.tealhq.com/
- Huntr: https://huntr.co/
- Simplify Copilot: https://simplify.jobs/copilot
- Rezi: https://www.rezi.ai/
- ChatGPT Desktop: https://chatgpt.com/features/desktop/
- Claude Artifacts: https://support.claude.com/en/articles/9487310-what-are-artifacts-and-how-do-i-use-them
- Linear: https://linear.app/
- Notion: https://www.notion.com/

