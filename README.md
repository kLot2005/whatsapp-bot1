# 🤖 WhatsApp GPT-Бот для юридической компании

Этот проект представляет собой интеллектуального WhatsApp-бота, который помогает пользователям с юридическими вопросами по долгам и кредитам. Бот общается с клиентами, собирает данные, использует GPT для генерации ответов и сохраняет информацию в базу данных.

---

## 🚀 Стек технологий

- 🐍 Python 3.12
- ⚡ FastAPI
- 🐘 PostgreSQL
- 🔥 Redis
- 🧠 OpenAI / DeepSeek (через OpenRouter API)
- 📲 Meta WhatsApp Cloud API
- 🐳 Docker + Docker Compose

---

## 📦 Установка и запуск

1. **Клонируй репозиторий:**

```bash
git clone https://github.com/yourusername/whatsapp-chatBot.git
cd whatsapp-chatBot
```

2. **Создай `.env` файл в корне проекта:**

```env
# PostgreSQL
DB_USER=myuser
DB_PASS=mypassword
DB_NAME=whatsapp
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_HOST=127.0.0.1
REDIS_PORT=6379

# GPT (DeepSeek)
DEEPSEEK_API_KEY=sk-твой_ключ_от_deepseek

# Meta WhatsApp Cloud API
META_ACCESS_TOKEN=your_meta_access_token
META_PHONE_NUMBER_ID=your_phone_number_id
VERIFY_TOKEN=your_verify_token

# Безопасность
ENCRYPTION_KEY=...
```

3. **Запусти проект с Docker Compose:**

```bash
docker-compose up --build
```

---

## ⚙️ Структура проекта

```
whatsapp-chatBot/
app/
│
├── core/              # Основная бизнес-логика (GPT, AI, менеджеры)
│   ├── gpt.py
│   ├── deepseek.py
│   └── menedger.py
│
├── services/          # Внешние интеграции (Meta API, Bitrix и др.)
│   ├── messenger.py
│   ├── create_task_in_bitrix.py
│   └── security.py
│
├── db/                # Работа с БД и инициализация
│   ├── database.py
│   ├── init.sql
│   ├── redis_client.py
│   └── utils.py
│
├── routers/           # Роуты FastAPI
│   └── whatsapp.py
│
├── state/             # Хранение логики состояний
│   └── lead_state.py
│
├── validators/        # Валидация данных
│   ├── credit_types.py
│   └── user_data.py
│
├── workers/           # Очереди, фоновые задачи
│   ├── send_worker.py
│   ├── queue_senders.py
│   └── config.py
│
├── logger_config.py   # Логгер
└── config.py          # Конфигурация проекта (dotenv, ключи и т.п.)
```

---

## 🔧 Возможности

- 📲 Общение с клиентами через WhatsApp (Meta Cloud API)
- 🧠 Ответы с помощью GPT (OpenRouter / DeepSeek)
- 💾 Хранение информации в PostgreSQL
- ⚙️ Управление состоянием через Redis
- ✅ Валидация данных (ФИО, ИИН, кредиты, доходы и др.)
- 📋 Пошаговая анкета для оценки банкротства

---

## 🧪 Примеры API

### `GET /whatsapp`
Верификация Webhook Meta (подтверждение подписки).

### `POST /whatsapp`
Webhook для получения входящих сообщений от Meta WhatsApp Cloud API.

---

## 📄 Лицензия

MIT — свободно использовать, менять и распространять.

## 👨‍💻 Автор

Разработчик: @danilstenkin
