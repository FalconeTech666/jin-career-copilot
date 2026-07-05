# Jin Visual Design Direction

Version: 0.1  
Date: 2026-07-04  
Status: proposed baseline for redesign

## 1. Executive Verdict

Текущая оценка визуала: **2/10**. Проблема не в функциональности, а в том,
что интерфейс пока выглядит как ранний прототип: слабая визуальная иерархия,
дешёвое стекло, недостаточно зрелая типографика, странная плотность блоков,
слабая интеграция портрета Джин и слишком общий SaaS-вайб.

Цель следующего визуального этапа: **Executive Glass Cockpit**.

Интерфейс должен ощущаться как приватное локальное приложение карьерного
советника: дорого, спокойно, точно, современно, без маркетингового шума и
без ощущения игрушечного dashboard.

## 2. Current Visual Diagnosis

| Проблема | Как это воспринимается | Решение |
|---|---|---|
| Светлый размытый фон и стекло почти везде | Дёшево, блекло, нет веса | Перейти на dark-first graphite/navy основу |
| Слишком много glassmorphism | Эффект ради эффекта | Стекло использовать только как функциональный слой |
| Слабая типографическая шкала | Любительский интерфейс | Ввести строгую type scale и сократить количество весов |
| Слишком крупные и рыхлые элементы | Мало плотности, мало профессионализма | 8pt grid, более компактные карточки, стабильные отступы |
| Акценты выглядят случайно | Нет premium-системы | Ограничить экран до 1-2 активных акцентных цветов |
| Фото Джин выглядит как stock avatar | Персона не чувствуется как часть продукта | Сделать custom portrait set и встроить портрет как identity token |
| Диаграмма мыслей декоративная | Неясно, что она даёт | Сделать её системным индикатором действий агента |
| Визуальная насыщенность не управляется | Интерфейс устает и не держит фокус | Убрать шум, усилить контент и clear hierarchy |

## 3. Design References And Lessons

### Apple Liquid Glass

Источник: Apple представила Liquid Glass как единую визуальную систему, где
материал динамически отражает окружение и помогает сфокусироваться на контенте.

Что берём:

- стекло как слой над контентом, а не как весь интерфейс;
- ощущение глубины, но без потери читаемости;
- мягкие отражения, прозрачность и аккуратную динамику;
- сильный focus on content.

Что не берём:

- стекло ради стекла;
- низкий контраст;
- декоративные размытия, которые мешают читать.

### Apple Dark Mode, Color, Typography

Что берём:

- dark mode как комфортную основную среду;
- адаптивные цвета вместо случайных hex-цветов;
- типографику как главный инструмент иерархии;
- спокойную палитру, которая не спорит с задачей.

### Material 3 Expressive

Что берём:

- эмоциональность через цвет, форму и motion;
- акцентные состояния, которые помогают пользователю понимать прогресс;
- гибкую типографику.

Что ограничиваем:

- яркость и playful-эффекты не должны превращать Джин в consumer toy.

### Fluent 2

Что берём:

- дизайн-токены для цветов, шрифтов, радиусов, elevation и spacing;
- semantic naming: не `blue-1`, а `accent-primary`, `surface-raised`;
- возможность будущих тем: dark, light, high contrast.

### Linear

Что берём:

- уменьшение визуального шума;
- плотность;
- ровные alignment rules;
- purpose-built interface, где каждый блок делает конкретную работу.

### Claude Artifacts And ChatGPT Desktop

Что берём:

- разделение диалога и рабочей области;
- ощущение companion app;
- быстрый локальный доступ;
- отдельное пространство для создаваемых документов и карьерных пакетов.

### Figma / AI Design Systems 2025

Что берём:

- дизайн-система должна фиксировать не только компоненты, но и вкус продукта;
- AI-продукту особенно нужны явные правила, иначе визуал быстро распадается;
- документация по стилю является частью продукта, а не украшением.

## 4. Core Visual Direction

Название направления: **Executive Glass Cockpit**.

Ключевые ощущения:

- private;
- premium;
- calm;
- sharp;
- intelligent;
- local desktop;
- serious career operator.

Необходимый визуальный образ:

- тёмная графитовая база;
- контролируемые стеклянные поверхности;
- точная типографика;
- лёгкие blue/cyan акценты;
- редкий gold accent как маркер premium/status;
- меньше декоративности, больше ясности;
- Джин как живая профессиональная персона, но не как центр цирка.

Запрещённые ощущения:

- дешёвый glassmorphism;
- random gradients;
- яркий cyberpunk;
- перегруженный dashboard;
- шаблонный HR SaaS;
- интерфейс ради картинки, а не ради работы.

## 5. Color System

### Base

| Token | Value | Usage |
|---|---:|---|
| `bg-main` | `#070A12` | Главный фон приложения |
| `bg-graphite` | `#0A1020` | Глубокий navy/graphite фон |
| `bg-panel` | `#101827` | Плотная поверхность панели |
| `surface-glass` | `rgba(18, 24, 38, 0.72)` | Основная glass surface |
| `surface-soft` | `rgba(255, 255, 255, 0.06)` | Вторичная поверхность |
| `border-soft` | `rgba(255, 255, 255, 0.10)` | Обычная граница |
| `border-strong` | `rgba(255, 255, 255, 0.16)` | Активная граница |

### Text

| Token | Value | Usage |
|---|---:|---|
| `text-primary` | `#F4F7FB` | Основной текст |
| `text-secondary` | `#A8B3C7` | Подписи и вторичный текст |
| `text-muted` | `#677189` | Неактивные элементы |
| `text-inverse` | `#071018` | Текст на светлых акцентах |

### Accent

| Token | Value | Usage |
|---|---:|---|
| `accent-cobalt` | `#4C8DFF` | Primary action, active step |
| `accent-cyan` | `#7DDCFF` | Live/AI/status glow |
| `accent-violet` | `#8B5CF6` | Secondary creative state |
| `accent-gold` | `#D8B66A` | Premium/status, very limited |
| `success` | `#58D68D` | Done/ready |
| `warning` | `#F2C94C` | Attention |
| `danger` | `#FF6B6B` | Risk/error |

Правило: на одном экране не использовать больше двух активных акцентных
цветов одновременно. Gold использовать как специю, а не как основу блюда.

## 6. Material And Transparency

Стекло должно быть дорогим и функциональным.

Правила:

- dark base всегда сильнее glass layer;
- glass не должен лежать на glass без причины;
- blur: `18-28px`, не больше по умолчанию;
- border: 1px, мягкий, без яркого neon outline;
- shadow должен создавать глубину, а не грязь;
- текст на glass обязан проходить readability check.

Рекомендованный material:

```css
background: rgba(18, 24, 38, 0.72);
backdrop-filter: blur(24px) saturate(140%);
border: 1px solid rgba(255, 255, 255, 0.12);
box-shadow:
  0 24px 80px rgba(0, 0, 0, 0.38),
  inset 0 1px 0 rgba(255, 255, 255, 0.08);
```

## 7. Typography

Preferred stack:

```css
font-family: Inter, "Segoe UI Variable", "SF Pro Display", "SF Pro Text", system-ui, sans-serif;
```

Type scale:

| Level | Size / line | Weight | Usage |
|---|---:|---:|---|
| Display | 28 / 34 | 750 | Главный экранный заголовок |
| H1 | 22 / 28 | 720 | Заголовок рабочей области |
| H2 | 18 / 24 | 680 | Заголовок блока |
| Body | 14 / 20 | 450 | Основной текст |
| Body small | 13 / 18 | 450 | Compact cards |
| Label | 11 / 14 | 650 | Uppercase labels, navigation |
| Micro | 10 / 12 | 600 | Tiny status/meta |

Правила:

- не использовать случайные `900/950`, если это не hero-wordmark;
- labels могут быть uppercase с `letter-spacing: 0.08em`;
- большие числа только там, где они реально являются KPI;
- текст должен дышать, но не быть рыхлым.

## 8. Layout Scale

Target desktop: 1440 x 900.  
Minimum comfortable width: 1280.

Recommended shell:

| Zone | Width | Role |
|---|---:|---|
| Command Rail | 248-264 px | Навигация, режимы, быстрые действия |
| Main Workspace | fluid, min 680 px | Диалог, pipeline, документы, vacancy flow |
| Agent Inspector | 320-360 px | Джин, статус, действия, neural activity |

Spacing system:

- base unit: 8px;
- page padding: 16-20px;
- panel gap: 12-16px;
- card padding: 14-18px;
- large section padding: 22-24px.

Radius scale:

| Token | Value | Usage |
|---|---:|---|
| `radius-xs` | 8px | Chips, tiny controls |
| `radius-sm` | 12px | Inputs, compact cards |
| `radius-md` | 16px | Cards |
| `radius-lg` | 22px | Main panels |
| `radius-xl` | 28px | App shell only |

Не использовать случайные радиусы вроде 27/31/36 без причины.

## 9. Main Screen Blocks

### 9.1 Command Rail

Роль: навигация и режимы работы Джин.

Design:

- тёмная плотная колонка;
- активный пункт: filled glass + left accent bar;
- иконки монохромные, без разноцветной каши;
- не использовать большие золотые outline.

### 9.2 Main Workspace

Роль: рабочий центр. Здесь пользователь делает действие.

Приоритетные режимы:

1. Career Dialogue.
2. Vacancy Package Flow.
3. CV / Cover Letter drafts.
4. Career Strategy Notes.
5. Documentation / tracker links.

Design:

- один главный фокус на экран;
- сильный header, но без огромного hero;
- рабочие карточки должны быть компактными и читабельными;
- chat должен ощущаться как профессиональный диалог, а не обычный support chat.

### 9.3 Vacancy Pipeline

Роль: показать путь от вакансии до готового пакета.

Новая модель:

- компактная horizontal timeline;
- активный шаг подсвечен cobalt/cyan;
- completed steps получают мягкий success state;
- прогресс должен быть понятен за 1 секунду.

Шаги:

1. Ссылка / текст вакансии.
2. Разбор требований.
3. Сопоставление с профилем.
4. Черновик CV.
5. Cover letter.
6. Финальная проверка.
7. Готовый пакет.

### 9.4 Agent Inspector

Роль: присутствие Джин и состояние системы.

Design:

- портрет 72-88px, не hero-photo;
- голова и лицо не должны быть обрезаны;
- рядом короткое описание роли;
- ниже: current mode, active task, confidence/status;
- neural activity panel как dark canvas, а не яркая игрушка.

### 9.5 Neural Activity Map

Роль: не “мысли”, а видимый статус рассуждения и работы агента.

Visual:

- чёрный/графитовый canvas;
- редкие cyan/blue nodes;
- центральный warm core;
- мягкие линии, низкий opacity;
- никакой перегрузки.

Semantic states:

- input parsing;
- requirement extraction;
- profile matching;
- risk check;
- draft generation;
- final review.

## 10. Jin Portrait Direction

Текущий портрет недостаточно сильный. Он не провален, но выглядит слишком
общим и stock-like.

Нужный образ:

- голубоглазая блондинка;
- строгая, профессиональная, но не холодная;
- приятное чувство юмора должно читаться в лёгкой мимике;
- navy/graphite blazer;
- soft studio light;
- blurred premium office background;
- realistic, not fantasy, not glamour.

UI rules:

- портрет не занимает главный фокус;
- crop: head and shoulders, 3/4 angle;
- лицо строго по центру frame;
- использовать единый portrait set: avatar, card image, app icon candidate.

Future asset task:

- сгенерировать 3 варианта портрета;
- выбрать один как canon;
- подготовить square avatar, rounded app tile, inspector portrait.

## 11. Motion

Motion должен создавать ощущение живого помощника, но не отвлекать.

Rules:

- transition: 120-180ms;
- easing: smooth, no bounce;
- active state pulse: very subtle;
- neural map: slow ambient motion;
- no aggressive spinning/loaders;
- если пользователь работает с текстом, motion уходит на второй план.

## 12. Accessibility And Quality Bar

Минимальный стандарт:

- текст readable на всех glass surfaces;
- contrast не ниже WCAG AA для основного текста;
- visible keyboard focus;
- no horizontal overflow at 1280px;
- reduced motion mode in future;
- reduced transparency/high contrast mode in future.

## 13. Implementation Phases

### Phase 1 - Tokens And Dark Foundation

- Ввести CSS variables для colors, text, radius, shadow, spacing.
- Перевести приложение на dark-first.
- Убрать случайные цвета и веса.

### Phase 2 - Layout Density

- Нормализовать shell ширины.
- Ужать отступы.
- Стабилизировать размеры карточек.
- Убрать визуальную рыхлость.

### Phase 3 - Components

- Пересобрать Command Rail.
- Пересобрать Main Workspace cards.
- Пересобрать Pipeline timeline.
- Пересобрать Agent Inspector.
- Пересобрать chat visual style.

### Phase 4 - Jin Identity

- Создать portrait set.
- Обновить avatar integration.
- Зафиксировать правила использования образа.

### Phase 5 - Neural Activity

- Сделать map более похожей на живую сеть.
- Привязать визуальные states к реальным этапам работы.

### Phase 6 - Visual QA

- Сделать screenshots at 1280, 1440, 1600.
- Проверить overflow, readability, contrast.
- Оценить визуал по шкале пользователя.

## 14. Acceptance Criteria

Редизайн считается успешным, если:

- субъективная оценка пользователя поднимается минимум до 7/10;
- интерфейс выглядит как локальное premium desktop app, а не сайт-шаблон;
- основной сценарий понятен без объяснений;
- все блоки имеют ясную роль;
- на экране нет лишней декоративности;
- glass выглядит дорого и не мешает читать;
- Джин присутствует в интерфейсе, но не перетягивает внимание;
- визуальный стиль можно переиспользовать для будущей платформы 2.0.

## 15. Design Decision

Фиксируем:

1. Не дорабатываем текущую light-glass тему точечно.
2. Переходим на dark-first visual system.
3. Стекло используем как материал, а не как самоцель.
4. Главная метафора продукта: **private executive career cockpit**.
5. Дизайн-система становится частью архитектуры Jin Platform 2.0.

## 16. Implementation Pass 2026-07-04

Status: completed first visual redesign pass.

Implemented:

- `jin/static/app.css` rebuilt around dark-first design tokens.
- Main shell now uses graphite/navy background, controlled glass surfaces,
  compact spacing, stricter typography and limited cobalt/cyan/gold accents.
- Command Rail, Main Workspace, chat, pipeline, tracker, Agent Inspector and
  neural activity map received the first premium visual pass.
- Secondary focus-card hides below 1320px to protect workspace width.
- Sidebar and Agent Inspector now use internal vertical scroll on short desktop
  screens instead of clipping content.
- Jin portrait framing was tightened, but full portrait set is still a separate
  task.

Verification:

- Python compile: passed.
- JS syntax check: passed.
- Browser console: no warning/error logs after reload.
- Responsive checks: 1440x900, 1280x720, 1024x768, 768x900 and 390x844.
- Horizontal overflow: not detected in tested viewports.
- Pipeline and tracker views were checked separately.

Remaining:

- Create and approve new Jin portrait set.
- Add light/high-contrast themes later, after dark theme stabilizes.
- Continue component polish after the user's visual review.

## 17. Research Sources

- Apple Newsroom, Liquid Glass announcement: https://www.apple.com/newsroom/2025/06/apple-introduces-a-delightful-and-elegant-new-software-design/
- Apple Human Interface Guidelines, Materials: https://developer.apple.com/design/human-interface-guidelines/materials
- Apple Human Interface Guidelines, Dark Mode: https://developer.apple.com/design/human-interface-guidelines/dark-mode
- Apple Human Interface Guidelines, Color: https://developer.apple.com/design/human-interface-guidelines/color
- Apple Human Interface Guidelines, Typography: https://developer.apple.com/design/human-interface-guidelines/typography
- Google Material 3 Expressive: https://m3.material.io/blog/building-with-m3-expressive
- Google I/O 2025, Expressive UI: https://io.google/2025/explore/5c5f8dfb-4082-4bbf-ab5c-c2a8b9e14625/
- Microsoft Fluent 2, Design Tokens: https://fluent2.microsoft.design/design-tokens
- Microsoft Fluent 2, Typography: https://fluent2.microsoft.design/typography
- Linear, redesigned interface notes: https://linear.app/changelog/2023-01-24-redesigned-interface
- Anthropic, Claude Artifacts: https://www.anthropic.com/news/claude-3-5-sonnet
- OpenAI Help Center, ChatGPT Desktop App: https://help.openai.com/en/articles/9982051-using-the-chatgpt-macos-app
- Figma, AI era design systems: https://www.figma.com/blog/design-systems-in-the-ai-era/

