from __future__ import annotations

import json
import os
import re
import sqlite3
import textwrap
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
DATA_DIR = ROOT / "data"
EXPORTS_DIR = ROOT / "exports"
DB_PATH = DATA_DIR / "jin.sqlite"
CONFIG_PATH = ROOT / "config.json"
CAREER_MEMORY = ROOT.parent / "iron_horde" / "memory" / "domains" / "career"
MASTER_PROFILE_PATH = CAREER_MEMORY / "master-profile.md"

HOST = "127.0.0.1"
PORT = int(os.getenv("JIN_PORT", "8787"))

STOPWORDS = {
    "and",
    "the",
    "with",
    "for",
    "from",
    "your",
    "you",
    "our",
    "will",
    "are",
    "this",
    "that",
    "have",
    "has",
    "как",
    "для",
    "или",
    "что",
    "это",
    "будет",
    "нужно",
    "опыт",
    "работа",
    "работы",
    "und",
    "der",
    "die",
    "das",
    "mit",
    "fur",
    "für",
    "eine",
    "einer",
    "werden",
}

HIGH_SIGNAL_TERMS = {
    "system analyst",
    "business analyst",
    "product manager",
    "project manager",
    "delivery manager",
    "requirements",
    "stakeholder",
    "documentation",
    "process",
    "integration",
    "api",
    "sql",
    "uml",
    "bpmn",
    "jira",
    "confluence",
    "amazon",
    "seller central",
    "analytics",
    "reporting",
    "excel",
    "csv",
    "data",
    "metrics",
    "kpi",
    "english",
    "german",
}


def utc_now() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS profile (
              key TEXT PRIMARY KEY,
              value TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS vacancies (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              company TEXT NOT NULL DEFAULT '',
              role TEXT NOT NULL DEFAULT '',
              url TEXT NOT NULL DEFAULT '',
              text TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'evaluating',
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS artifacts (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              vacancy_id INTEGER NOT NULL,
              kind TEXT NOT NULL,
              title TEXT NOT NULL,
              content TEXT NOT NULL,
              model_mode TEXT NOT NULL,
              created_at TEXT NOT NULL,
              FOREIGN KEY(vacancy_id) REFERENCES vacancies(id)
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              role TEXT NOT NULL,
              content TEXT NOT NULL,
              model_mode TEXT NOT NULL DEFAULT 'offline',
              created_at TEXT NOT NULL
            );
            """
        )
        row = conn.execute("SELECT value FROM profile WHERE key='master'").fetchone()
        if row is None:
            seed = (
                MASTER_PROFILE_PATH.read_text(encoding="utf-8")
                if MASTER_PROFILE_PATH.exists()
                else ""
            )
            conn.execute(
                "INSERT INTO profile(key, value, updated_at) VALUES (?, ?, ?)",
                ("master", seed, utc_now()),
            )


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


def json_response(handler: SimpleHTTPRequestHandler, payload: Any, status: int = 200) -> None:
    raw = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(raw)))
    handler.end_headers()
    handler.wfile.write(raw)


def read_json(handler: SimpleHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    return json.loads(raw)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def extract_keywords(text: str, limit: int = 28) -> list[str]:
    normalized = normalize_text(text).lower()
    phrases: list[str] = []
    for term in HIGH_SIGNAL_TERMS:
        if term in normalized:
            phrases.append(term)

    tokens = re.findall(r"[a-zа-яё0-9+#.-]{3,}", normalized, flags=re.IGNORECASE)
    filtered = [
        token.strip(".,:;!?()[]{}")
        for token in tokens
        if token not in STOPWORDS and not token.isdigit()
    ]
    counts = Counter(filtered)
    ranked = phrases + [word for word, _ in counts.most_common(limit * 2)]

    result: list[str] = []
    seen: set[str] = set()
    for item in ranked:
        if item and item not in seen:
            result.append(item)
            seen.add(item)
        if len(result) >= limit:
            break
    return result


def infer_role(text: str) -> str:
    head = "\n".join(line.strip() for line in text.splitlines()[:8] if line.strip())
    patterns = [
        r"(system analyst|business analyst|product manager|project manager|delivery manager|data analyst)",
        r"(системн\w+\s+аналитик\w*|бизнес[-\s]аналитик\w*|продукт\w+\s+менеджер\w*)",
    ]
    for pattern in patterns:
        match = re.search(pattern, head, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip().title()
    return ""


def fit_analysis(profile: str, vacancy: str) -> dict[str, Any]:
    vacancy_keywords = extract_keywords(vacancy, limit=32)
    profile_keywords = set(extract_keywords(profile, limit=80))
    matched = [term for term in vacancy_keywords if term in profile_keywords]
    partial = [
        term
        for term in vacancy_keywords
        if term not in matched and any(term in pk or pk in term for pk in profile_keywords)
    ]
    gaps = [term for term in vacancy_keywords if term not in matched and term not in partial]
    score = min(96, round(((len(matched) * 1.0 + len(partial) * 0.45) / max(len(vacancy_keywords), 1)) * 100))
    if score < 18 and ("amazon" in profile.lower() or "product" in profile.lower()):
        score += 8
    verdict = "strong-fit" if score >= 70 else "workable-fit" if score >= 45 else "needs-positioning"
    return {
        "score": score,
        "verdict": verdict,
        "vacancy_keywords": vacancy_keywords,
        "matched": matched[:14],
        "partial": partial[:10],
        "gaps": gaps[:14],
    }


CAREER_TOPIC_MARKERS = {
    "career",
    "cv",
    "resume",
    "cover",
    "letter",
    "job",
    "vacancy",
    "interview",
    "offer",
    "salary",
    "hr",
    "recruiter",
    "linkedin",
    "position",
    "role",
    "company",
    "work",
    "kpi",
    "manager",
    "аналитик",
    "анкета",
    "вакан",
    "джоб",
    "зарплат",
    "интерв",
    "карьер",
    "компан",
    "мотивац",
    "оффер",
    "отклик",
    "позици",
    "резюме",
    "рекрутер",
    "работ",
    "собесед",
    "стажиров",
}


def is_career_topic(message: str) -> bool:
    normalized = normalize_text(message).lower()
    if len(normalized) < 4:
        return False
    return any(marker in normalized for marker in CAREER_TOPIC_MARKERS)


def latest_vacancy_context(limit: int = 5) -> str:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT company, role, status, updated_at
            FROM vacancies
            ORDER BY updated_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    if not rows:
        return "Пока нет сохранённых вакансий."
    lines = []
    for row in rows:
        company = row["company"] or "компания не указана"
        role = row["role"] or "роль не указана"
        lines.append(f"- {company}: {role} ({row['status']}, {row['updated_at']})")
    return "\n".join(lines)


def build_chat_prompt(profile: str, message: str, history: list[dict[str, Any]]) -> str:
    compact_history = "\n".join(
        f"{item['role']}: {item['content'][:600]}"
        for item in history[-8:]
    )
    return f"""
You are Jin, the user's personal HR consultant and career strategist.
Answer in Russian unless the user asks otherwise.
Stay strictly inside career, job search, CV, interviews, workplace strategy,
salary negotiations, professional positioning and application tracking.
Do not answer unrelated general technical or random questions; redirect them to
career context.
Do not invent experience, companies, certifications, dates, metrics or language
levels. Mark uncertain claims as "needs confirmation".

ILYА PROFILE:
{profile[:7000]}

RECENT VACANCIES:
{latest_vacancy_context()}

RECENT CHAT:
{compact_history}

the user ASKS:
{message}

Return a practical answer with:
- short verdict;
- concrete recommendation;
- what information is missing if needed;
- next step.
""".strip()


REPLY_MODE_INSTRUCTIONS = {
    "plan": "Answer as: verdict -> risk -> action -> next step.",
    "brief": "Answer briefly. Give only the essential recommendation and next step.",
    "deep": "Give a deeper analysis: context, options, risks, what to verify and action plan.",
    "message": "Prepare a ready-to-send recruiter/HR message when possible. Keep it professional and concise.",
}


def build_offline_chat_reply(profile: str, message: str) -> str:
    normalized = normalize_text(message)
    lower = normalized.lower()
    profile_words = extract_keywords(profile, limit=16)
    profile_hint = ", ".join(profile_words[:7]) or "профиль ещё нужно заполнить"

    if not is_career_topic(normalized):
        return (
            "Я держу фокус на карьерном треке, вакансиях, резюме, интервью и рабочих решениях. "
            "Этот вопрос выглядит вне моего контура. Если хочешь, переформулируй его через карьеру: "
            "например, какую роль выбрать, как ответить рекрутеру, как усилить CV или как вести себя на работе."
        )

    if any(token in lower for token in ["карьер", "трек", "развив", "маршрут", "рост", "куда", "system analyst", "системн"]):
        return (
            "Вердикт: движение в сторону System / Business Analyst выглядит логичным, но его нужно подавать не как резкий переход, "
            "а как эволюцию из product / operations / data-driven роли.\n\n"
            "Сильный нарратив: ты умеешь брать хаос из бизнеса, превращать его в структуру, задачи, требования, метрики, владельцев "
            "и контроль результата. Это близко к аналитической роли, даже если формально опыт был Amazon Product Manager.\n\n"
            "Маршрут на ближайший этап:\n"
            "- выбрать целевые роли: Junior+/Middle System Analyst, Business Analyst, Product/System Analyst;\n"
            "- добрать доказуемые инструменты: requirements, BPMN/UML, API basics, SQL basics, Jira/Confluence;\n"
            "- собрать 3-4 кейса из текущей работы: отчетность, root-cause analysis, постановка задач агентам/командам, процессные улучшения;\n"
            "- сделать мастер-CV под аналитика и затем адаптировать его под каждую вакансию.\n\n"
            "Следующий шаг: дай мне одну реальную вакансию System Analyst. Я покажу, как именно переложить твой текущий опыт под её требования."
        )

    if any(token in lower for token in ["вакан", "job", "vacancy", "позици", "role", "company"]):
        return (
            "Вердикт: вакансию лучше разбирать через три слоя: требования, совпадение с твоим профилем и риск позиции.\n\n"
            f"Что уже можно опирать на профиль: {profile_hint}.\n\n"
            "Рекомендация: пришли текст вакансии или ссылку с описанием. Я выделю hard requirements, скрытый seniority, "
            "что стоит подсветить в CV, где есть gaps и стоит ли вообще тратить время на отклик.\n\n"
            "Следующий шаг: вставь вакансию в модуль \"Вакансия\" или прямо сюда текстом."
        )

    if any(token in lower for token in ["резюме", "cv", "resume", "cover", "сопровод"]):
        return (
            "Вердикт: резюме нужно собирать не как общий документ, а как точное позиционирование под роль.\n\n"
            "Я буду держать структуру: сильный summary, релевантные навыки, опыт через доказуемые действия, "
            "и отдельный блок claims-to-confirm, чтобы не появлялись выдуманные факты.\n\n"
            "Что нужно от тебя: целевая вакансия, язык CV, допустимый формат и факты, которые точно можно защищать на интервью."
        )

    if any(token in lower for token in ["собесед", "interview", "интерв", "hr", "рекрутер"]):
        return (
            "Вердикт: подготовку к интервью нужно строить вокруг истории перехода и 3-5 сильных кейсов.\n\n"
            "Рекомендация: упаковываем твой опыт как product/operations/data-driven профиль: работа с метриками, "
            "структурирование хаоса, коммуникация с командами, контроль задач и решений.\n\n"
            "Следующий шаг: дай роль и компанию. Я соберу список вероятных вопросов, STAR-кейсы и безопасные формулировки."
        )

    if any(token in lower for token in ["зарплат", "salary", "offer", "оффер", "переговор"]):
        return (
            "Вердикт: по деньгам нельзя идти на эмоциях; нужна вилка, BATNA и аргументы ценности.\n\n"
            "Рекомендация: сначала фиксируем минимум, желаемый уровень, рынок, формат работы и риски роли. "
            "Потом готовим спокойную формулировку для переговоров без давления и без слабой позиции.\n\n"
            "Следующий шаг: напиши страну, роль, текущую вилку и что уже сказал работодатель."
        )

    if any(token in lower for token in ["работ", "kpi", "началь", "команд", "конфликт", "менеджер"]):
        return (
            "Вердикт: рабочую ситуацию нужно решать через защиту репутации и управляемые факты.\n\n"
            "Рекомендация: отделяем эмоции от доказательств, фиксируем ожидания, владельцев, сроки и письменные договорённости. "
            "Если есть риск для KPI или отношений с руководством, отвечаем коротко, спокойно и с вариантом решения.\n\n"
            "Следующий шаг: скинь ситуацию, кто участники, что от тебя хотят и какой результат тебе нужен."
        )

    return (
        "Вердикт: могу помочь как карьерный стратег, но мне нужно чуть больше контекста.\n\n"
        "Рабочие направления: выбор вакансии, CV, cover letter, ответы рекрутеру, интервью, зарплатные переговоры, "
        "рабочие конфликты, KPI и долгосрочный карьерный маршрут.\n\n"
        "Следующий шаг: сформулируй, какое решение нужно получить: податься / не податься, что ответить, как усилить CV "
        "или какой карьерный ход выбрать."
    )


def apply_reply_mode(reply: str, reply_mode: str) -> str:
    if reply_mode == "brief":
        paragraphs = [part.strip() for part in reply.split("\n\n") if part.strip()]
        return "\n\n".join(paragraphs[:2])
    if reply_mode == "message":
        return (
            f"{reply}\n\n"
            "Если нужен именно готовый текст для рекрутера, скинь исходное сообщение и желаемый тон. "
            "Я соберу короткий вариант без лишней воды."
        )
    if reply_mode == "deep":
        return (
            f"{reply}\n\n"
            "Дополнительный контроль: отдельно проверь, какие факты можно подтвердить документально или примером на интервью. "
            "Я не буду усиливать CV неподтвержденными claims."
        )
    return reply


def save_chat_message(role: str, content: str, model_mode: str = "offline") -> dict[str, Any]:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO chat_messages(role, content, model_mode, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (role, content, model_mode, utc_now()),
        )
        row = conn.execute(
            "SELECT * FROM chat_messages WHERE id=?",
            (int(cursor.lastrowid),),
        ).fetchone()
    message = row_to_dict(row)
    return message or {}


def load_config() -> dict[str, Any]:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {
        "provider": os.getenv("JIN_MODEL_PROVIDER", "offline"),
        "model": os.getenv("JIN_MODEL_NAME", "llama3.1"),
        "base_url": os.getenv("JIN_MODEL_BASE_URL", "http://127.0.0.1:11434"),
        "api_key_env": "JIN_MODEL_API_KEY",
    }


def call_model(prompt: str) -> tuple[str | None, str]:
    config = load_config()
    provider = config.get("provider", "offline")
    if provider == "offline":
        return None, "offline"

    model = config.get("model", "llama3.1")
    base_url = str(config.get("base_url", "")).rstrip("/")
    timeout = int(config.get("timeout_seconds", 60))

    try:
        if provider == "ollama":
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            }
            request = urllib.request.Request(
                f"{base_url}/api/chat",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            return data.get("message", {}).get("content"), "ollama"

        if provider == "openai_compatible":
            api_key = os.getenv(config.get("api_key_env", "JIN_MODEL_API_KEY"), "")
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            }
            headers = {"Content-Type": "application/json"}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            request = urllib.request.Request(
                f"{base_url}/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"], "openai_compatible"
    except (KeyError, json.JSONDecodeError, urllib.error.URLError, TimeoutError) as error:
        return f"MODEL_FALLBACK: {error}", "offline-fallback"

    return None, "offline"


def build_offline_package(profile: str, vacancy_row: dict[str, Any], language: str = "ru") -> dict[str, str]:
    vacancy = vacancy_row["text"]
    analysis = fit_analysis(profile, vacancy)
    company = vacancy_row.get("company") or "Company"
    role = vacancy_row.get("role") or infer_role(vacancy) or "Target role"

    matched = ", ".join(analysis["matched"]) or "needs stronger evidence"
    partial = ", ".join(analysis["partial"]) or "not identified"
    gaps = ", ".join(analysis["gaps"][:8]) or "not critical"

    cv = f"""# Tailored CV Draft — {role}

## Professional Summary

Amazon Product / Operations specialist with hands-on experience in sales
analysis, SKU planning, PPC coordination, stock risk control, Buy Box issues,
pricing logic, reporting and cross-functional task management. Strong fit for
roles that require structured thinking, requirements clarification, data-driven
decisions and clear communication between business and delivery teams.

## Target Positioning

- Target role: {role}
- Target company: {company}
- Main narrative: business-driven analyst / product operator who can turn
  unclear operational problems into structured requirements, reports and
  actions.
- Match score: {analysis["score"]}% / {analysis["verdict"]}

## Relevant Strengths

- Amazon marketplace portfolio work: SKU performance, sales planning, pricing, margin
  and PPC coordination.
- Data and reporting: CSV/Excel analysis, seller analytics-style metrics, variance
  checks and management summaries.
- Requirements mindset: turning business questions into tasks, evidence,
  owners, next actions and control points.
- Communication: English business updates, business chat coordination and stakeholder
  follow-up.
- AI operations: structured work with AI task board agents and local Prime workflows.

## Keyword Alignment

- Confirmed / strong: {matched}
- Partial / needs positioning: {partial}
- Gaps to prepare or avoid overclaiming: {gaps}

## Proof Blocks To Confirm Before Sending

- Exact employment dates and previous roles.
- Education and certificates.
- Language levels.
- Exact tools: Jira, Confluence, SQL, BPMN/UML, API documentation if applicable.
- Quantified achievements that the user is comfortable defending in interview.
"""

    cover = f"""# Cover Letter Draft — {company}

Hello,

I am interested in the {role} position because it combines business logic,
structured analysis and practical delivery. In my current work I deal with
Amazon marketplace portfolio performance, sales and margin analysis, PPC coordination,
stock and Buy Box risks, weekly planning and cross-functional task control.

This experience taught me to work with unclear business problems, break them
down into facts and actions, coordinate different stakeholders and prepare
clear reports for decision-making. I am especially interested in roles where I
can grow as a system/business analyst and help teams translate business needs
into structured requirements and working solutions.

I would be glad to discuss how my analytical and product-operational background
can be useful for your team.

Best regards,
the user
"""

    prep = f"""# Interview Prep — {role}

## Core Story

the user is not positioning himself as a pure technical specialist yet. The stronger
angle is: product/operator with analytical discipline, business ownership and
real experience turning messy inputs into structured action.

## Questions To Prepare

- Tell me about your current role and how you work with data.
- How do you collect and clarify requirements?
- Give an example of a problem where you found the root cause.
- How do you communicate with different departments?
- What tools have you used and what do you want to improve?
- Why are you moving toward system/business analysis?

## Risk Points

- Do not overclaim SQL/API/UML/BPMN if not ready to defend.
- Explain Amazon experience through transferable skills: data, processes,
  requirements, stakeholders, risk control.
- Prepare 2-3 STAR examples before sending the CV.
"""
    return {"cv": cv, "cover_letter": cover, "interview_prep": prep}


def build_model_prompt(profile: str, vacancy: dict[str, Any], analysis: dict[str, Any], language: str) -> str:
    return f"""
You are Jin, the user's personal HR consultant and career strategist.
Create a concise tailored career package in {language}.
Do not invent experience, companies, certifications, dates, or language levels.
Mark uncertain claims as "needs confirmation".

PROFILE:
{profile[:8000]}

VACANCY:
Company: {vacancy.get("company")}
Role: {vacancy.get("role")}
URL: {vacancy.get("url")}
Text:
{vacancy.get("text", "")[:8000]}

FIT ANALYSIS:
{json.dumps(analysis, ensure_ascii=False, indent=2)}

Return sections:
1. Fit verdict
2. Tailored CV draft
3. Cover letter
4. Interview prep
5. Claims to confirm before sending
"""


def save_artifact(vacancy_id: int, kind: str, title: str, content: str, model_mode: str) -> int:
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO artifacts(vacancy_id, kind, title, content, model_mode, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (vacancy_id, kind, title, content, model_mode, utc_now()),
        )
        artifact_id = int(cursor.lastrowid)
    safe_title = re.sub(r"[^a-zA-Z0-9а-яА-ЯёЁ._-]+", "-", title).strip("-")[:80]
    export_path = EXPORTS_DIR / f"{artifact_id:04d}-{safe_title}.md"
    export_path.write_text(content, encoding="utf-8")
    return artifact_id


class JinHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def log_message(self, format: str, *args: Any) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {format % args}")

    def do_GET(self) -> None:
        if self.path == "/api/bootstrap":
            self.handle_bootstrap()
            return
        if self.path.startswith("/api/export/"):
            self.handle_export()
            return
        if self.path == "/favicon.ico":
            self.send_response(HTTPStatus.NO_CONTENT)
            self.end_headers()
            return
        if self.path in {"/", ""}:
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:
        try:
            if self.path == "/api/profile":
                self.handle_save_profile()
            elif self.path == "/api/vacancies":
                self.handle_create_vacancy()
            elif self.path == "/api/generate":
                self.handle_generate()
            elif self.path == "/api/chat":
                self.handle_chat()
            else:
                json_response(self, {"error": "Unknown endpoint"}, HTTPStatus.NOT_FOUND)
        except json.JSONDecodeError:
            json_response(self, {"error": "Invalid JSON"}, HTTPStatus.BAD_REQUEST)
        except Exception as error:  # noqa: BLE001 - local app should surface diagnostics.
            json_response(self, {"error": str(error)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def handle_bootstrap(self) -> None:
        with connect() as conn:
            profile = conn.execute("SELECT value FROM profile WHERE key='master'").fetchone()
            vacancies = conn.execute(
                "SELECT * FROM vacancies ORDER BY updated_at DESC, id DESC LIMIT 30"
            ).fetchall()
            artifacts = conn.execute(
                """
                SELECT artifacts.*, vacancies.company, vacancies.role
                FROM artifacts
                JOIN vacancies ON vacancies.id = artifacts.vacancy_id
                ORDER BY artifacts.created_at DESC, artifacts.id DESC
                LIMIT 20
                """
            ).fetchall()
            chat_messages = conn.execute(
                """
                SELECT *
                FROM chat_messages
                ORDER BY created_at ASC, id ASC
                LIMIT 80
                """
            ).fetchall()
        json_response(
            self,
            {
                "profile": row_to_dict(profile),
                "vacancies": [row_to_dict(row) for row in vacancies],
                "artifacts": [row_to_dict(row) for row in artifacts],
                "chat_messages": [row_to_dict(row) for row in chat_messages],
                "model": load_config(),
            },
        )

    def handle_save_profile(self) -> None:
        payload = read_json(self)
        value = str(payload.get("value", "")).strip()
        if not value:
            json_response(self, {"error": "Profile cannot be empty"}, HTTPStatus.BAD_REQUEST)
            return
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO profile(key, value, updated_at) VALUES ('master', ?, ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
                """,
                (value, utc_now()),
            )
        MASTER_PROFILE_PATH.write_text(value + "\n", encoding="utf-8")
        json_response(self, {"ok": True})

    def handle_create_vacancy(self) -> None:
        payload = read_json(self)
        text = str(payload.get("text", "")).strip()
        if not text:
            json_response(self, {"error": "Vacancy text is required"}, HTTPStatus.BAD_REQUEST)
            return
        company = str(payload.get("company", "")).strip()
        role = str(payload.get("role", "")).strip() or infer_role(text)
        url = str(payload.get("url", "")).strip()
        now = utc_now()
        with connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO vacancies(company, role, url, text, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'evaluating', ?, ?)
                """,
                (company, role, url, text, now, now),
            )
            vacancy_id = int(cursor.lastrowid)
            vacancy = conn.execute("SELECT * FROM vacancies WHERE id=?", (vacancy_id,)).fetchone()
        json_response(self, {"ok": True, "vacancy": row_to_dict(vacancy)})

    def handle_generate(self) -> None:
        payload = read_json(self)
        vacancy_id = int(payload.get("vacancy_id", 0))
        language = str(payload.get("language", "ru"))
        with connect() as conn:
            vacancy_row = conn.execute("SELECT * FROM vacancies WHERE id=?", (vacancy_id,)).fetchone()
            profile_row = conn.execute("SELECT value FROM profile WHERE key='master'").fetchone()
        if vacancy_row is None:
            json_response(self, {"error": "Vacancy not found"}, HTTPStatus.NOT_FOUND)
            return
        if profile_row is None:
            json_response(self, {"error": "Master profile not found"}, HTTPStatus.BAD_REQUEST)
            return

        profile = profile_row["value"]
        vacancy = row_to_dict(vacancy_row) or {}
        analysis = fit_analysis(profile, vacancy["text"])
        prompt = build_model_prompt(profile, vacancy, analysis, language)
        model_text, model_mode = call_model(prompt)

        if model_text and not model_text.startswith("MODEL_FALLBACK"):
            content = model_text
            title = f"Jin package - {vacancy.get('company') or 'Company'} - {vacancy.get('role') or 'Role'}"
            artifact_id = save_artifact(vacancy_id, "model_package", title, content, model_mode)
        else:
            package = build_offline_package(profile, vacancy, language)
            content = "\n\n---\n\n".join(package.values())
            if model_text:
                content += f"\n\n---\n\n# Model note\n\n{model_text}\n"
            title = f"Offline package - {vacancy.get('company') or 'Company'} - {vacancy.get('role') or 'Role'}"
            artifact_id = save_artifact(vacancy_id, "offline_package", title, content, model_mode)

        with connect() as conn:
            artifact = conn.execute("SELECT * FROM artifacts WHERE id=?", (artifact_id,)).fetchone()
        json_response(
            self,
            {
                "ok": True,
                "analysis": analysis,
                "artifact": row_to_dict(artifact),
            },
        )

    def handle_chat(self) -> None:
        payload = read_json(self)
        message = str(payload.get("message", "")).strip()
        reply_mode = str(payload.get("reply_mode", "plan")).strip()
        mode_instruction = REPLY_MODE_INSTRUCTIONS.get(reply_mode, REPLY_MODE_INSTRUCTIONS["plan"])
        if not message:
            json_response(self, {"error": "Message cannot be empty"}, HTTPStatus.BAD_REQUEST)
            return

        with connect() as conn:
            profile_row = conn.execute("SELECT value FROM profile WHERE key='master'").fetchone()
            history_rows = conn.execute(
                """
                SELECT role, content, model_mode, created_at
                FROM chat_messages
                ORDER BY created_at DESC, id DESC
                LIMIT 12
                """
            ).fetchall()

        profile = profile_row["value"] if profile_row else ""
        history = [row_to_dict(row) or {} for row in reversed(history_rows)]
        user_message = save_chat_message("user", message, "human")

        model_text: str | None = None
        model_mode = "offline"
        if is_career_topic(message):
            prompt = build_chat_prompt(
                profile,
                f"{message}\n\nPreferred response mode: {mode_instruction}",
                history,
            )
            model_text, model_mode = call_model(prompt)

        if not model_text or model_text.startswith("MODEL_FALLBACK"):
            reply = apply_reply_mode(build_offline_chat_reply(profile, message), reply_mode)
            if model_text and model_text.startswith("MODEL_FALLBACK"):
                reply += f"\n\nТехническая пометка: локальная модель не ответила, использован offline-режим."
            model_mode = "offline"
        else:
            reply = model_text.strip()

        assistant_message = save_chat_message("assistant", reply, model_mode)
        json_response(
            self,
            {
                "ok": True,
                "user_message": user_message,
                "assistant_message": assistant_message,
            },
        )

    def handle_export(self) -> None:
        match = re.match(r"^/api/export/(\d+)$", self.path)
        if not match:
            json_response(self, {"error": "Invalid export path"}, HTTPStatus.BAD_REQUEST)
            return
        artifact_id = int(match.group(1))
        with connect() as conn:
            artifact = conn.execute("SELECT * FROM artifacts WHERE id=?", (artifact_id,)).fetchone()
        if artifact is None:
            json_response(self, {"error": "Artifact not found"}, HTTPStatus.NOT_FOUND)
            return
        raw = artifact["content"].encode("utf-8")
        filename = f"jin-artifact-{artifact_id:04d}.md"
        self.send_response(200)
        self.send_header("Content-Type", "text/markdown; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def main() -> None:
    init_db()
    print(
        textwrap.dedent(
            f"""
            Jin Career Cockpit is running.
            Open: http://{HOST}:{PORT}
            Data: {DB_PATH}
            Exports: {EXPORTS_DIR}
            """
        ).strip()
    )
    server = ThreadingHTTPServer((HOST, PORT), JinHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nJin stopped.")


if __name__ == "__main__":
    main()

