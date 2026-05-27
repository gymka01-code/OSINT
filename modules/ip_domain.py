"""
Модуль анализа IP и доменов.
Источники: ip-api.com (бесплатно), python-whois, DNS lookup
"""

import socket
import whois
import requests
import dns.resolver


def analyze_ip(ip: str) -> dict:
    sections = []
    summary_parts = []

    try:
        # ip-api.com — бесплатно, без ключа (до 45 req/min)
        r = requests.get(
            f"http://ip-api.com/json/{ip}",
            params={"fields": "status,message,country,countryCode,regionName,city,"
                              "zip,lat,lon,timezone,isp,org,as,query"},
            timeout=8
        )
        data = r.json()

        if data.get("status") == "success":
            items = [
                ("IP-адрес",       data.get("query", "—")),
                ("Страна",         f"{data.get('country','—')} ({data.get('countryCode','—')})"),
                ("Регион",         data.get("regionName", "—")),
                ("Город",          data.get("city", "—")),
                ("Индекс",         data.get("zip", "—")),
                ("Координаты",     f"{data.get('lat','—')}, {data.get('lon','—')}"),
                ("Часовой пояс",   data.get("timezone", "—")),
                ("ISP",            data.get("isp", "—")),
                ("Организация",    data.get("org", "—")),
                ("AS",             data.get("as", "—")),
            ]
            sections.append({"id": "geo", "title": "Геолокация IP", "type": "details", "items": items})

            lat, lon = data.get("lat"), data.get("lon")
            if lat and lon:
                sections.append({
                    "id": "map",
                    "title": "Карта",
                    "type": "map_link",
                    "lat": lat,
                    "lon": lon,
                    "label": f"{data.get('city','')}, {data.get('country','')}"
                })

            summary_parts.append(f"🌐 IP: `{data.get('query')}`")
            summary_parts.append(f"📍 {data.get('city')}, {data.get('country')}")
            summary_parts.append(f"🏢 ISP: *{data.get('isp')}*")
        else:
            sections.append({"id": "error", "title": "Ошибка", "type": "text",
                             "content": data.get("message", "Неизвестная ошибка")})

    except Exception as e:
        sections.append({"id": "error", "title": "Ошибка", "type": "text", "content": str(e)})

    return {"sections": sections, "summary": "\n".join(summary_parts)}


def analyze_domain(domain: str) -> dict:
    sections = []
    summary_parts = []

    # ── WHOIS ──────────────────────────────────────────────────────────────
    try:
        w = whois.whois(domain)
        reg_date = w.creation_date
        if isinstance(reg_date, list):
            reg_date = reg_date[0]

        exp_date = w.expiration_date
        if isinstance(exp_date, list):
            exp_date = exp_date[0]

        items = [
            ("Домен",         domain),
            ("Регистратор",   w.registrar or "—"),
            ("Зарегистрирован", str(reg_date)[:10] if reg_date else "—"),
            ("Истекает",      str(exp_date)[:10] if exp_date else "—"),
            ("Страна",        w.country or "—"),
            ("DNSSEC",        w.dnssec or "—"),
        ]
        sections.append({"id": "whois", "title": "WHOIS", "type": "details", "items": items})
        summary_parts.append(f"🌐 Домен: `{domain}`")
        if reg_date:
            summary_parts.append(f"📅 Зарегистрирован: *{str(reg_date)[:10]}*")
        if w.registrar:
            summary_parts.append(f"🏢 Регистратор: *{w.registrar}*")

    except Exception as e:
        sections.append({"id": "whois", "title": "WHOIS", "type": "text",
                        "content": f"Не удалось получить WHOIS: {e}"})

    # ── DNS A-записи → IP → геолокация ─────────────────────────────────────
    try:
        answers = dns.resolver.resolve(domain, "A")
        ips = [rdata.address for rdata in answers]

        dns_items = [("A-записи", ", ".join(ips))]

        # Геолокация первого IP
        if ips:
            r = requests.get(f"http://ip-api.com/json/{ips[0]}", timeout=6)
            geo = r.json()
            if geo.get("status") == "success":
                dns_items += [
                    ("Страна сервера",  f"{geo.get('country','—')} ({geo.get('countryCode','—')})"),
                    ("Город сервера",   geo.get("city", "—")),
                    ("ISP/Хостинг",     geo.get("isp", "—")),
                    ("Организация",     geo.get("org", "—")),
                ]

        sections.append({"id": "dns", "title": "DNS и хостинг", "type": "details", "items": dns_items})

    except Exception as e:
        sections.append({"id": "dns", "title": "DNS", "type": "text",
                        "content": f"Не удалось получить DNS: {e}"})

    # ── MX-записи ──────────────────────────────────────────────────────────
    try:
        mx_answers = dns.resolver.resolve(domain, "MX")
        mx_list = [str(r.exchange).rstrip(".") for r in mx_answers]
        sections.append({
            "id": "mx",
            "title": "Почтовые серверы (MX)",
            "type": "list",
            "items": mx_list
        })
    except Exception:
        pass

    # ── TXT (SPF/DKIM hints) ───────────────────────────────────────────────
    try:
        txt_answers = dns.resolver.resolve(domain, "TXT")
        txts = [b.decode() for r in txt_answers for b in r.strings]
        spf = [t for t in txts if "v=spf" in t.lower()]
        if spf:
            sections.append({
                "id": "spf",
                "title": "SPF-запись (антиспуфинг)",
                "type": "code",
                "content": spf[0]
            })
    except Exception:
        pass

    return {"sections": sections, "summary": "\n".join(summary_parts)}
