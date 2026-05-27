"""
Модуль проверки email.
Источники: HaveIBeenPwned (публичный API), Gravatar (публичный API)
"""

import requests
import hashlib
import re
import time


def analyze_email(email: str) -> dict:
    sections = []
    summary_parts = []

    email = email.strip().lower()

    # Базовая валидация
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return {
            "sections": [{"id": "error", "title": "Ошибка", "type": "text",
                          "content": "Некорректный формат email"}],
            "summary": "❌ Некорректный email"
        }

    domain = email.split("@")[1]
    summary_parts.append(f"📧 Email: `{email}`")
    summary_parts.append(f"🌐 Домен: *{domain}*")

    # ── Gravatar (публичный) ────────────────────────────────────────────────
    md5_hash = hashlib.md5(email.encode()).hexdigest()
    gravatar_url = f"https://www.gravatar.com/avatar/{md5_hash}?d=404"
    gravatar_profile = f"https://www.gravatar.com/{md5_hash}.json"

    try:
        r = requests.get(gravatar_profile, timeout=5)
        if r.status_code == 200:
            data = r.json().get("entry", [{}])[0]
            name = data.get("displayName") or data.get("preferredUsername") or "—"
            location = data.get("currentLocation", "—")
            about = data.get("aboutMe", "—")
            sections.append({
                "id": "gravatar",
                "title": "Gravatar профиль",
                "type": "details",
                "items": [
                    ("Имя",       name),
                    ("Локация",   location),
                    ("О себе",    about),
                    ("Аватар",    gravatar_url),
                ]
            })
            summary_parts.append(f"🖼 Gravatar: *{name}*")
        else:
            sections.append({
                "id": "gravatar",
                "title": "Gravatar",
                "type": "text",
                "content": "Профиль не найден"
            })
    except Exception:
        pass

    # ── HaveIBeenPwned ──────────────────────────────────────────────────────
    try:
        from config import HIBP_API_KEY
        headers = {
            "hibp-api-key": HIBP_API_KEY,
            "User-Agent": "OBSERVER-OSINT-Bot"
        }
        r = requests.get(
            f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}",
            headers=headers,
            params={"truncateResponse": "false"},
            timeout=10
        )

        if r.status_code == 200:
            breaches = r.json()
            breach_items = []
            for b in breaches:
                leaked = ", ".join(b.get("DataClasses", []))
                breach_items.append(
                    f"**{b['Name']}** ({b.get('BreachDate','?')[:4]}) — {leaked}"
                )

            sections.append({
                "id": "hibp",
                "title": f"Утечки данных ({len(breaches)} найдено)",
                "type": "list",
                "items": breach_items,
                "badge": "danger" if breaches else "ok"
            })
            summary_parts.append(f"🔓 Утечек: *{len(breaches)}*")

        elif r.status_code == 404:
            sections.append({
                "id": "hibp",
                "title": "Утечки данных",
                "type": "text",
                "content": "✅ Адрес не найден в известных утечках"
            })
            summary_parts.append("✅ Утечек не найдено")

        elif r.status_code == 401:
            sections.append({
                "id": "hibp",
                "title": "HaveIBeenPwned",
                "type": "text",
                "content": "⚠️ Требуется ключ API. Получите на haveibeenpwned.com/API/Key"
            })
    except Exception as e:
        sections.append({
            "id": "hibp",
            "title": "HaveIBeenPwned",
            "type": "text",
            "content": f"Ошибка: {e}"
        })

    # ── SMTP проверка существования ящика ──────────────────────────────────
    try:
        import smtplib
        import dns.resolver

        mx_records = dns.resolver.resolve(domain, "MX")
        mx_host = str(sorted(mx_records, key=lambda r: r.preference)[0].exchange).rstrip(".")

        with smtplib.SMTP(timeout=8) as smtp:
            smtp.connect(mx_host)
            smtp.ehlo("checker.local")
            smtp.mail("check@checker.local")
            code, _ = smtp.rcpt(email)
            exists = code == 250

        sections.append({
            "id": "smtp",
            "title": "SMTP проверка",
            "type": "details",
            "items": [
                ("MX-сервер",    mx_host),
                ("Ящик существует", "✅ Да" if exists else "❌ Нет / не подтверждено"),
            ]
        })
    except Exception:
        # Многие серверы блокируют такую проверку — это нормально
        sections.append({
            "id": "smtp",
            "title": "SMTP проверка",
            "type": "text",
            "content": "Сервер не поддерживает проверку без отправки письма"
        })

    return {"sections": sections, "summary": "\n".join(summary_parts)}
