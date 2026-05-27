"""
Модуль поиска username на публичных платформах.
Проверяет существование публичных профилей по никнейму.
"""

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed


# Список публичных платформ для проверки
PLATFORMS = [
    {"name": "GitHub",       "url": "https://github.com/{}",              "check": "status"},
    {"name": "GitLab",       "url": "https://gitlab.com/{}",              "check": "status"},
    {"name": "Twitter/X",    "url": "https://twitter.com/{}",             "check": "status"},
    {"name": "Instagram",    "url": "https://www.instagram.com/{}/",      "check": "status"},
    {"name": "TikTok",       "url": "https://www.tiktok.com/@{}",         "check": "status"},
    {"name": "Reddit",       "url": "https://www.reddit.com/user/{}/",    "check": "status"},
    {"name": "Pinterest",    "url": "https://www.pinterest.com/{}/",      "check": "status"},
    {"name": "Medium",       "url": "https://medium.com/@{}",             "check": "status"},
    {"name": "Dev.to",       "url": "https://dev.to/{}",                  "check": "status"},
    {"name": "Twitch",       "url": "https://www.twitch.tv/{}",           "check": "status"},
    {"name": "YouTube",      "url": "https://www.youtube.com/@{}",        "check": "status"},
    {"name": "Keybase",      "url": "https://keybase.io/{}",              "check": "status"},
    {"name": "Telegram",     "url": "https://t.me/{}",                    "check": "telegram"},
    {"name": "Steam",        "url": "https://steamcommunity.com/id/{}/",  "check": "status"},
    {"name": "Habr",         "url": "https://habr.com/ru/users/{}/",      "check": "status"},
    {"name": "VK",           "url": "https://vk.com/{}",                  "check": "vk"},
    {"name": "Lichess",      "url": "https://lichess.org/@/{}",           "check": "status"},
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; OSINT-check/1.0)"
}


def check_platform(username: str, platform: dict) -> dict | None:
    url = platform["url"].format(username)
    try:
        r = requests.get(url, headers=HEADERS, timeout=8, allow_redirects=True)

        found = False
        if platform["check"] == "status":
            found = r.status_code == 200
        elif platform["check"] == "telegram":
            found = r.status_code == 200 and "tgme_page_title" in r.text
        elif platform["check"] == "vk":
            # VK возвращает 200 даже для несуществующих страниц
            found = r.status_code == 200 and "Profile" not in r.text and "page_not_found" not in r.text

        if found:
            return {"name": platform["name"], "url": url}
    except Exception:
        pass
    return None


def analyze_username(username: str) -> dict:
    sections = []
    found_profiles = []

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {
            executor.submit(check_platform, username, p): p
            for p in PLATFORMS
        }
        for future in as_completed(futures):
            result = future.result()
            if result:
                found_profiles.append(result)

    # Сортируем по имени платформы
    found_profiles.sort(key=lambda x: x["name"])

    if found_profiles:
        table_rows = [(p["name"], p["url"]) for p in found_profiles]
        sections.append({
            "id": "profiles",
            "title": f"Найденные профили ({len(found_profiles)} из {len(PLATFORMS)})",
            "type": "table",
            "headers": ["Платформа", "Ссылка"],
            "rows": table_rows
        })
    else:
        sections.append({
            "id": "profiles",
            "title": "Профили",
            "type": "text",
            "content": "Профили на проверенных платформах не найдены"
        })

    checked_names = [p["name"] for p in PLATFORMS]
    sections.append({
        "id": "checked",
        "title": "Проверенные платформы",
        "type": "tags",
        "items": checked_names
    })

    summary = f"👤 Username: `{username}`\n"
    summary += f"✅ Найдено профилей: *{len(found_profiles)}* из {len(PLATFORMS)}"
    if found_profiles:
        names = ", ".join(p["name"] for p in found_profiles[:5])
        if len(found_profiles) > 5:
            names += f" и ещё {len(found_profiles)-5}..."
        summary += f"\n📌 {names}"

    return {"sections": sections, "summary": summary}
