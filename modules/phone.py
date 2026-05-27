"""
Модуль анализа телефонного номера.
Источники: phonenumbers (публичная библиотека), ip-api.com
"""

import phonenumbers
from phonenumbers import geocoder, carrier, timezone


CARRIER_MAP = {
    "MegaFon": "МегаФон",
    "MTS": "МТС",
    "Beeline": "Билайн",
    "Tele2": "Теле2",
    "Yota": "Йота",
    "Rostelecom": "Ростелеком",
}


def analyze_phone(number: str) -> dict:
    sections = []
    summary_parts = []

    try:
        parsed = phonenumbers.parse(number, None)
        valid = phonenumbers.is_valid_number(parsed)
        possible = phonenumbers.is_possible_number(parsed)

        country_code = parsed.country_code
        national = parsed.national_number
        intl_format = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
        e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)

        geo = geocoder.description_for_number(parsed, "ru") or "—"
        op = carrier.name_for_number(parsed, "ru") or carrier.name_for_number(parsed, "en") or "—"
        op = CARRIER_MAP.get(op, op)
        tzones = timezone.time_zones_for_number(parsed)
        tz_str = ", ".join(tzones) if tzones else "—"

        num_type = phonenumbers.number_type(parsed)
        type_map = {
            phonenumbers.PhoneNumberType.MOBILE: "Мобильный",
            phonenumbers.PhoneNumberType.FIXED_LINE: "Стационарный",
            phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE: "Мобильный/Стационарный",
            phonenumbers.PhoneNumberType.TOLL_FREE: "Бесплатный",
            phonenumbers.PhoneNumberType.VOIP: "VoIP",
        }
        type_str = type_map.get(num_type, "Неизвестно")

        sections.append({
            "id": "baseinfo",
            "title": "Базовая информация",
            "type": "details",
            "items": [
                ("Международный формат", intl_format),
                ("E.164", e164),
                ("Код страны", f"+{country_code}"),
                ("Национальный номер", str(national)),
                ("Тип номера", type_str),
                ("Валидный", "✅ Да" if valid else "❌ Нет"),
            ]
        })

        sections.append({
            "id": "carrier",
            "title": "Оператор и регион",
            "type": "details",
            "items": [
                ("Оператор", op),
                ("Регион", geo),
                ("Часовые пояса", tz_str),
            ]
        })

        # Telegram deep link (публичная информация)
        tg_link = f"https://t.me/+{e164.lstrip('+')}"
        wa_link = f"https://wa.me/{e164.lstrip('+')}"

        sections.append({
            "id": "messengers",
            "title": "Мессенджеры (публичные ссылки)",
            "type": "links",
            "items": [
                ("Telegram", tg_link),
                ("WhatsApp", wa_link),
            ]
        })

        summary_parts.append(f"📞 `{intl_format}`")
        summary_parts.append(f"🏢 Оператор: *{op}*")
        summary_parts.append(f"📍 Регион: *{geo}*")

    except Exception as e:
        sections.append({
            "id": "error",
            "title": "Ошибка",
            "type": "text",
            "content": f"Не удалось разобрать номер: {e}"
        })

    return {
        "sections": sections,
        "summary": "\n".join(summary_parts)
    }
