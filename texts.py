"""ВСЕ тексты бота — правь здесь: цены, формулировки, название.

Разметка — HTML (<b>жирный</b>). Пользовательский ввод обязательно
оборачиваем в escape(), иначе спецсимволы сломают сообщение.
"""
from html import escape

from config import BRAND, OWNER_USERNAME

# ───────────────────── Кнопки главного меню ─────────────────────
BTN_LEAD = "📝 Оставить заявку"
BTN_HOW = "🎬 Как это работает"
BTN_PRICE = "💰 Стоимость"
BTN_CONTACT = "👨‍💻 Связаться с автором"
BTN_HOME = "🏠 Главное меню"

# ───────────────────── Кнопки формы заявки ─────────────────────
BTN_TYPE_NAME = "✏️ Ввести другое имя"
BTN_PHONE = "📱 Отправить мой номер"
BTN_SKIP_COMMENT = "⏭ Пропустить"
BTN_SEND = "✅ Отправить заявку"
BTN_AGAIN = "✏️ Заново"
BTN_CANCEL = "❌ Отменить"

# ───────────────────── Темы заявок (код → подпись) ─────────────────────
CATEGORIES = {
    "record": "📅 Запись на услугу",
    "question": "❓ Вопрос",
    "coop": "🤝 Сотрудничество",
    "other": "💬 Другое",
}


# ═══════════════════ ГЛАВНОЕ МЕНЮ ═══════════════════

def welcome() -> str:
    dev = f"\n\n👨‍💻 Демо-бот разработчика @{escape(OWNER_USERNAME)}" if OWNER_USERNAME else ""
    return f"""👋 <b>Привет! Это {escape(BRAND)}</b>

Я принимаю заявки от ваших клиентов <b>24/7</b>: имя, телефон и тема обращения мгновенно уходят владельцу в Telegram.

Попробуйте прямо сейчас — нажмите <b>{BTN_LEAD}</b> и пройдите путь клиента за 30 секунд. Ровно такую форму получит ваш салон, студия или магазин.{dev}"""


def how() -> str:
    return f"""🎬 <b>Как это работает</b>

1️⃣ Клиент нажимает «{BTN_LEAD}»
2️⃣ Проходит 3 коротких шага: имя → телефон → тема
3️⃣ За 30 секунд заявка приходит владельцу в Telegram
4️⃣ Все заявки и статистика — в админ-панели бота

<b>Зачем бизнесу:</b>
• Заявки не теряются в директе и WhatsApp
• Клиент пишет ночью — утром всё в одном месте
• Никаких конструкторов с ежемесячной подпиской — код ваш

👉 Попробуйте сами: «{BTN_LEAD}» — это займёт 30 секунд."""


# ⚠️ ЦЕНЫ ПРАВЬ ПОД СЕБЯ (файлы texts.py, блок price)
def price() -> str:
    return f"""💰 <b>Стоимость</b>

🟢 Бот-визитка с приёмом заявок — <b>от 15 000 ₽</b>
🟢 Бот с записью на услуги — <b>от 30 000 ₽</b>
🔁 Перенос / дубль бота в MAX — <b>от 15 000 ₽</b>
🛠 Поддержка и доработки — <b>от 10 000 ₽/мес</b>

Срок: простой бот — 3–5 дней. Каждый проект под ключ: разработка, запуск, инструкция.
Гарантия: бесплатные правки 14 дней после сдачи.

💬 Обсудить задачу → кнопка «{BTN_CONTACT}» ниже."""


def contact() -> str:
    who = f"✍️ Telegram: @{escape(OWNER_USERNAME)}" if OWNER_USERNAME else "✍️ Укажи OWNER_USERNAME в файле .env"
    return f"""👨‍💻 <b>Связаться с автором</b>

Разрабатываю ботов для бизнеса: Telegram и MAX.
Расскажу, что нужно именно вам, назову точную цену и срок.

{who}

💬 Пишите — отвечу в течение дня."""


def help_text() -> str:
    return """ℹ️ <b>Команды</b>

/start — главное меню
/cancel — отменить текущую заявку
/admin — панель владельца (статистика)
/help — эта справка"""


# ═══════════════════ ФОРМА ЗАЯВКИ ═══════════════════

def ask_name(first: str) -> str:
    if first:
        return f"""📝 <b>Шаг 1/4 — имя</b>

Как к вам обращаться? Можно взять имя из профиля: «{escape(first)}»"""
    return """📝 <b>Шаг 1/4 — имя</b>

Как к вам обращаться? Напишите имя текстом:"""


def name_chosen(name: str) -> str:
    return f"""✅ Имя принято: <b>{escape(name)}</b>"""


def ask_phone() -> str:
    return f"""📱 <b>Шаг 2/4 — телефон</b>

Нажмите кнопку ниже — номер подтянется автоматически.
Или просто напишите номер текстом.

Отмена — команда /cancel"""


def phone_accepted() -> str:
    return "✅ Номер принят!"


def ask_category() -> str:
    return """📂 <b>Шаг 3/4 — тема обращения</b>

Выберите, что вам нужно:"""


def ask_comment() -> str:
    return f"""💬 <b>Шаг 4/4 — комментарий</b>

Напишите, что вам нужно (одной строкой).
Если нечего добавить — нажмите «{BTN_SKIP_COMMENT}»."""


def confirm_text(data: dict) -> str:
    cat = CATEGORIES.get(data.get("cat", ""), CATEGORIES["other"])
    comment = escape(data.get("comment") or "—")
    return f"""📋 <b>Проверьте заявку</b>

👤 Имя: <b>{escape(data.get("name", ""))}</b>
📞 Телефон: <b>{escape(data.get("phone", ""))}</b>
📂 Тема: <b>{escape(cat)}</b>
💬 Комментарий: {comment}

Всё верно? Нажмите «{BTN_SEND}»."""


def sent(name: str) -> str:
    return f"""✅ <b>Заявка отправлена!</b>

Спасибо, {escape(name)}! Мы свяжемся с вами в ближайшее время.

— — —
Это демо-форма {escape(BRAND)}. Ровно такие заявки ваш бизнес будет получать круглосуточно."""


def cancelled() -> str:
    return f"""❌ <b>Заявка отменена</b>

Ничего страшного — можно начать заново в любом момент."""


def wrong_phone() -> str:
    return """⚠️ Не похоже на номер 🙂
Пример: +79991234567
Или нажмите кнопку «📱 Отправить мой номер»."""


# ═══════════════════ ПОДСКАЗКИ ДЛЯ «НЕПРАВИЛЬНЫХ» ДЕЙСТВИЙ ═══════════════════

def hint_name() -> str:
    return "Пришлите имя текстом 🙂"


def hint_phone() -> str:
    return "Пришлите номер текстом или кнопкой «📱 Отправить мой номер» 🙂"


def hint_category() -> str:
    return "Нажмите кнопку ниже 🙂"


def hint_comment() -> str:
    return f"Напишите комментарий текстом или нажмите «{BTN_SKIP_COMMENT}» 🙂"


def hint_confirm() -> str:
    return "Нажмите кнопку ниже 🙂"


def not_understood() -> str:
    return "Не понял 🙂 Нажмите /start — главное меню."


# ═══════════════════ УВЕДОМЛЕНИЯ И СТАТИСТИКА (ДЛЯ АДМИНА) ═══════════════════

def admin_lead(lead_id: int, data: dict, user) -> str:
    cat = CATEGORIES.get(data.get("cat", ""), CATEGORIES["other"])
    uname = f"@{user.username}" if user.username else "без username"
    return f"""🔔 <b>Новая заявка #{lead_id}</b>

👤 {escape(data.get("name", ""))}
📞 {escape(data.get("phone", ""))}
📂 {escape(cat)}
💬 {escape(data.get("comment") or "—")}

Клиент: {uname} · id {user.id}"""


def _fmt_ts(ts: str) -> str:
    """'2026-11-25 14:30:00' → '25.11 14:30'."""
    try:
        return f"{ts[8:10]}.{ts[5:7]} {ts[11:16]}"
    except (TypeError, IndexError):
        return str(ts)


def admin_stats(total: int, today: int, week: int, cats: list, recent: list) -> str:
    lines = [
        "📊 <b>Статистика заявок</b>",
        "",
        f"Всего: <b>{total}</b>",
        f"Сегодня: <b>{today}</b>",
        f"За 7 дней: <b>{week}</b>",
    ]
    if cats:
        lines += ["", "<b>По темам (30 дней):</b>"]
        lines += [f"  {label} — {n}" for label, n in cats]
    if recent:
        lines += ["", "<b>Последние заявки:</b>"]
        for r in recent:
            mark = " ✅" if r.get("status") == "done" else ""
            lines.append(f"  #{r['id']} · {escape(r['name'])} · {_fmt_ts(r['created_at'])}{mark}")
    else:
        lines += ["", "Пока пусто — отправьте тестовую заявку из меню."]
    return "\n".join(lines)


def admin_done(row: dict) -> str:
    return f"""✅ <b>Заявка #{row['id']} принята</b>

👤 {escape(row["name"])}
📞 {escape(row["phone"])}

Статус: обработана."""
