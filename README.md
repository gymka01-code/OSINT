# 👁 OBSERVER — OSINT Telegram Bot

Бот для сбора публично доступных данных. Все источники — легальные открытые API.

## Возможности

| Команда | Что делает | Источники |
|---|---|---|
| `/phone +79991234567` | Оператор, регион, часовой пояс | phonenumbers (публичная библиотека) |
| `/domain example.com` | WHOIS, DNS, IP хостинга, MX, SPF | python-whois, ip-api.com |
| `/ip 8.8.8.8` | Геолокация, ISP, организация | ip-api.com (бесплатно) |
| `/email user@mail.ru` | Утечки данных, Gravatar профиль | HaveIBeenPwned, gravatar.com |
| `/username nickname` | Поиск на 17+ платформах | Публичные URL (GitHub, Reddit, VK...) |

Каждый запрос → HTML-отчёт в стиле OBSERVER, который можно сохранить и открыть в браузере.

---

## Установка

### 1. Клонировать / скопировать файлы

```
osint_bot/
  bot.py
  config.py
  report.py
  requirements.txt
  modules/
    phone.py
    ip_domain.py
    email_check.py
    username.py
```

### 2. Установить зависимости

```bash
pip install -r requirements.txt
```

### 3. Получить API ключи

**Telegram Bot Token** (обязательно):
- Напишите @BotFather → `/newbot` → скопируйте токен

**HaveIBeenPwned** (для проверки email, ~$4/мес):
- https://haveibeenpwned.com/API/Key

**ipinfo.io** (опционально, бесплатно до 50k/мес):
- https://ipinfo.io/signup

### 4. Настроить config.py

```python
BOT_TOKEN = "1234567890:AAF..."
HIBP_API_KEY = "ваш_ключ"   # Или оставьте пустым — ip-api.com работает без ключа
```

### 5. Запустить

```bash
python bot.py
```

---

## Структура проекта

```
bot.py          — точка входа, обработчики команд
config.py       — ключи API
report.py       — генератор HTML-отчётов
modules/
  phone.py      — анализ номера (phonenumbers)
  ip_domain.py  — WHOIS + DNS + геолокация
  email_check.py — HIBP + Gravatar + SMTP
  username.py   — поиск по платформам
```

---

## Важно

Бот работает **только с публично доступными данными**:
- Данные оператора/региона — публичная информация НУМАПС
- WHOIS — открытый реестр
- HaveIBeenPwned — сервис для проверки своих утечек
- Поиск username — HTTP-запросы к публичным страницам

Бот **не** имеет доступа к базам данных операторов, паспортным данным, 
адресам из закрытых реестров и любым другим непубличным источникам.
