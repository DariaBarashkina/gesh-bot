# Telegram-бот «Домик в Шерегеше»
[![CI/CD](https://github.com/DariaBarashkina/gesh-bot/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/DariaBarashkina/gesh-bot/actions/workflows/ci-cd.yml)

Два Telegram-бота для аренды дома на курорте Шерегеш:

1. **Информационный бот** (`info_bot/gesh_bot.py`) — меню с информацией о доме, ценах, расположении, удобствах, правилах и фото, связь с администратором через группу.
2. **Бот бронирования и оплаты** (`booking_bot/gesh_pay_bot.py`) — пошаговое оформление заявки: даты → гости → документ → подтверждение админом → договор → оплата → финальное меню с деталями.

---

## 🛠 Стек

- **Python 3.12** — язык
- **python-telegram-bot >= 21** — фреймворк для Telegram
- **python-dotenv** — секреты в `.env`
- **SQLite** — хранение заявок (файл `bookings.db`, монтируется volume)
- **Docker + Docker Compose** — контейнеризация
- **GitHub Actions** — CI (pytest + flake8) + CD (деплой на VPS по SSH)
- **pytest** — тесты
- **flake8** — линтер

---

## Возможности

### Информационный бот
- **Inline-меню** с разделами (о домике, цены, расположение, удобства, фото, правила, FAQ, контакты)
- **Фото в меню** — главное фото и отдельное фото дома по кнопке «📸 Фото»
- **Связь с администратором** — пользователь пишет вопрос, он уходит в группу админов, любой админ отвечает через Reply, ответ приходит пользователю
- **Кнопка «⬅️ Назад в меню»** под каждым ответом
- **Обработка устаревших сообщений** — если сообщение старше 48 часов, бот подсказывает нажать `/start`
- **Команда `/pay <user_id>`** — админ из группы отправляет пользователю ссылку на бот бронирования
- **Секреты в `.env`** — токен и ID группы не попадают в репозиторий

### Бот бронирования и оплаты
- **Пошаговый сценарий**: даты → количество гостей → документ
- **Валидация дат**: нельзя в прошлое, минимум 2 ночи, выезд позже заезда
- **Проверка занятости** — при пересечении с существующей бронью показывает занятые дни
- **Расчёт стоимости** по цене за сутки
- **Отправка заявки в группу админов** с кнопками «✅ Принять» / «❌ Отклонить» / «🚫 Отменить»
- **Отклонение с причиной** — админ пишет причину, она уходит пользователю
- **Автоматическая отправка договора** после одобрения + кнопка «Ознакомлен»
- **Оплата с подтверждением** — пользователь нажимает «Я оплатил», админ подтверждает
- **Карточка заявки** — все данные: даты, заезд/выезд, гости, сумма, статус
- **Правила проживания** — отдельной кнопкой из карточки
- **`/my`** — список своих заявок кнопками, по нажатию открывается карточка
- **Связь с админом** через Reply — как в инфо-боте
- **Статусы**: `pending` → `approved` → `waiting_payment_confirmation` → `paid` → `cancelled` / `rejected` / `completed`
- **Сохранение БД между перезапусками** — volume `./booking_data:/app/data`

---

## 📁 Структура проекта

```
gesh-bot/
├── .github/
│ └── workflows/
│ └── ci-cd.yml # CI (pytest + flake8) + CD (деплой)
├── info_bot/
│ ├── gesh_bot.py # Информационный бот
│ ├── texts.py # Тексты и клавиатуры инфо-бота
│ ├── requirements.txt
│ ├── Dockerfile
│ ├── assets/
│ │ ├── photo.png # Главное фото меню
│ │ └── house.jpg # Фото дома
│ └── tests/
│ └── test_smoke.py
├── booking_bot/
│ ├── gesh_pay_bot.py # Бот бронирования
│ ├── texts_booking.py # Тексты и клавиатуры
│ ├── database.py # Работа с SQLite
│ ├── requirements.txt
│ ├── Dockerfile
│ ├── assets/
│ │ └── contract.pdf # Договор
│ └── tests/
│ ├── test_smoke.py
│ └── test_database.py
├── scripts/
│ └── reset_db.sh # Сброс БД перед первым запуском
├── docker-compose.yml # Для локального запуска и VPS
├── .env # Секреты (НЕ в git)
├── .env.example # Шаблон
├── .gitignore
├── requirements-dev.txt # pytest, flake8
├── setup.cfg # Настройки flake8
└── README.md # Этот файл
```

---

## 🚀 Быстрый старт (локально)

### 1. Клонировать репозиторий
```bash
git clone git@github.com:DariaBarashkina/gesh-bot.git
cd gesh-bot
```


2. Создать и активировать виртуальное окружение
Windows (cmd):
```bash
python -m venv venv
venv\Scripts\activate
```

Windows (PowerShell):
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Установить зависимости
```bash
python -m pip install --upgrade pip
pip install -r info_bot/requirements.txt
pip install -r booking_bot/requirements.txt
pip install -r requirements-dev.txt
```

4. Создать .env в корне
Windows:
```cmd
type nul > .env
```
macOS / Linux:
```bash
touch .env
```
Заполнить (см. раздел «Настройка .env»).

5. Положить файлы в assets/ каждого бота

info_bot/assets/photo.png — главное фото меню

info_bot/assets/house.jpg — фото дома

booking_bot/assets/contract.pdf — договор

6. Запустить ботов
Информационный:

```bash
cd info_bot
python gesh_bot.py
```

Бот бронирования:
```bash
cd booking_bot
python gesh_pay_bot.py
```

Оба процесса независимы — можно запускать одновременно.

🐳 Запуск через Docker (локально)
# Сборка и запуск
```
docker compose up --build
```

## Логи
```
docker compose logs -f
```

## Остановка
```
docker compose down
```

## Перезапуск только бота бронирования
```
docker compose restart booking_bot
```
⚙️ Настройка .env
Создайте файл .env в корне проекта (на основе .env.example):

env
### -------- Информационный бот --------
BOT_TOKEN=123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ADMIN_GROUP_ID=-1001234567890
LINK_AVITO=https://www.avito.ru/...

### -------- Бот бронирования --------
BOOKING_BOT_TOKEN=987654321:BBHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
BOOKING_ADMIN_GROUP_ID=-1001234567890
BOOKING_BOT_USERNAME=gesh_pay_bot

### -------- БД --------
BOOKING_DB_PATH=/app/data/bookings.db

## Где взять значения

| Переменная | Где взять |
|---|---|
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) → `/newbot` или `/mybots` → **API Token** |
| `ADMIN_GROUP_ID` | Добавить бота в группу → отправить сообщение → `https://api.telegram.org/bot<TOKEN>/getUpdates` → `"chat":{"id":-100...}` |
| `LINK_AVITO` | Ссылка на ваше объявление Avito |
| `BOOKING_BOT_TOKEN` | Второй бот в [@BotFather](https://t.me/BotFather) → **API Token** |
| `BOOKING_ADMIN_GROUP_ID` | ID группы для заявок (можно тот же, что у инфо-бота) |
| `BOOKING_BOT_USERNAME` | Username второго бота **без `@`** |
| `BOOKING_DB_PATH` | Путь к БД в контейнере (`/app/data/bookings.db`) |

> ⚠️ **Важно:** `ADMIN_GROUP_ID` и `BOOKING_ADMIN_GROUP_ID` должны быть **отрицательными** и (для супергрупп) начинаться с `-100`.
>
> Если ID не подходит — включите в настройках группы **«Темы»** или сделайте её публичной: она автоматически станет супергруппой.

## Настройка ботов в Telegram
1. Создать двух ботов

* /newbot → информационный бот → BOT_TOKEN
* /newbot → бот бронирования → BOOKING_BOT_TOKEN

2. Отключить privacy mode (обязательно для обоих!)

Чтобы боты видели Reply от других админов в группе:

@BotFather → /mybots → выберите бота
Bot Settings → Group Privacy → Turn off

Перезапустите бота

Повторите для обоих ботов.

3. Добавить ботов в группу админов

* Создайте группу (или используйте существующую).
* Добавьте обоих ботов.
* Сделайте их администраторами (права: «Отправлять сообщения», «Читать сообщения»).
* Отправьте любое сообщение в группу, чтобы получить chat_id через getUpdates.

## Тесты

### Все тесты
```
pytest info_bot/tests/ booking_bot/tests/ -v
```

### Только инфо-бот
```
pytest info_bot/tests/ -v
```

### Только бот бронирования
```
pytest booking_bot/tests/ -v
```

### Линтер
```
flake8 info_bot/ booking_bot/ --select=E9,F63,F7,F82
```

CI настроен через GitHub Actions: при пуше в main и на pull request прогоняются тесты и flake8 для обоих ботов. Если тесты зелёные — деплой на VPS.

## База данных
Бот бронирования использует SQLite (bookings.db).

Локально: booking_bot/bookings.db (или booking_data/bookings.db при запуске через Docker).

В Docker: volume ./booking_data:/app/data — БД сохраняется на хосте и не теряется при перезапуске контейнера.

Сброс БД перед первым запуском
Если накопились тестовые записи:
```bash
chmod +x scripts/reset_db.sh
./scripts/reset_db.sh
```

Или вручную:
```bash
rm -f booking_bot/bookings.db
rm -f booking_data/bookings.db
```

При следующем запуске init_db() создаст пустую таблицу.

## 📊 Статусы заявок

| Статус | Что значит |
|---|---|
| `pending` | Отправлена админу, ждёт решения |
| `approved` | Одобрена, пользователь получил договор |
| `waiting_payment_confirmation` | Пользователь нажал «Я оплатил», ждёт подтверждения |
| `paid` | Оплата подтверждена админом |
| `completed` | Завершена (после подтверждения договора) |
| `cancelled` | Отменена админом |
| `rejected` | Отклонена с причиной |

---

## 🚢 Деплой на VPS

### 1. Подготовить VPS

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-plugin

sudo mkdir -p /var/www/gesh-bot
sudo chown $USER:$USER /var/www/gesh-bot
git clone https://github.com/ВАШ_РЕПО/gesh-bot.git /var/www/gesh-bot
cd /var/www/gesh-bot

cp .env.example .env
nano .env  # заполнить токены и ID

mkdir -p booking_data

docker compose up -d --build
```

### 2. Настроить GitHub Secrets
В репозитории → Settings → Secrets and variables → Actions → New repository secret:

* Secret	Значение
* VPS_HOST	IP или домен VPS
* VPS_USER	SSH-пользователь (например, root или ubuntu)
* VPS_SSH_KEY	Приватный SSH-ключ (содержимое id_ed25519)

### 3. SSH-ключ для деплоя
```bash
ssh-keygen -t ed25519 -f gesh_deploy -C "github-actions" -N ""
```
* gesh_deploy.pub → добавить на VPS в ~/.ssh/authorized_keys
* gesh_deploy → скопировать в секрет VPS_SSH_KEY

### 4. CI/CD

`.github/workflows/ci-cd.yml` — при пуше в `main`:

1. Прогоняются тесты и `flake8` для `info_bot` и `booking_bot`.
2. Если успешно — SSH на VPS, `git pull`, `docker compose up -d --build`.

---

## Проверка работоспособности

### Информационный бот

| # | Действие | Ожидаемый результат |
|---|---|---|
| 1 | `/start` | Фото + меню |
| 2 | «🏠 О домике» | Подпись меняется, фото остаётся |
| 3 | «⬅️ Назад в меню» | Подпись возвращается к приветствию |
| 4 | «📸 Фото» | Фото меняется на `house.jpg` |
| 5 | «📞 Связаться с нами» | Бот просит ввести вопрос |
| 6 | Ввод вопроса | Группа админов получает `ID: <user_id>` |
| 7 | Reply в группе | Пользователь получает ответ + «⬅️ Вернуться» |
| 8 | `/pay <user_id>` в группе | Пользователю приходит ссылка на бот бронирования |

### Бот бронирования

| # | Действие | Ожидаемый результат |
|---|---|---|
| 1 | `/start` | Приветствие + просьба ввести даты |
| 2 | `/my` | Список своих заявок кнопками |
| 3 | Ввод дат в прошлом | «❌ Нельзя забронировать даты в прошлом» |
| 4 | Ввод 1 ночи | «❌ Минимальный срок — 2 ночи» |
| 5 | Ввод занятых дат | «❌ На выбранные даты уже есть бронь» + занятые дни |
| 6 | Корректные даты | Даты, ночи, заезд 15:00, выезд 12:00, сумма, запрос гостей |
| 7 | Ввод гостей | Запрос документа |
| 8 | Отправка фото документа | Заявка в группу, «Ожидайте» |
| 9 | Админ: «✅ Принять» | Пользователю: договор + «Ознакомлен» |
| 10 | «Ознакомлен» | Фото дома + меню «Оплатить / Связаться» |
| 11 | «💰 Оплатить» → «✅ Я оплатил» | «⏳ Ожидаем подтверждения» |
| 12 | Админ: «✅ Подтвердить оплату» | `paid_menu`: «Моя заявка», «Правила», «Связаться» |
| 13 | «📋 Моя заявка» | Карточка с деталями |
| 14 | Админ: «❌ Отклонить» → причина | Пользователю: причина + «Связаться / Начать сначала» |

---

## Команды

### Инфо-бот (в группе админов)

| Команда | Что делает |
|---|---|
| `/pay <user_id>` | Отправить пользователю ссылку на бот бронирования |
| Reply на `ID: ...` | Ответ пользователю |

### Бот бронирования (в группе админов)

| Команда | Что делает |
|---|---|
| `/calendar` | Список активных броней |
| `/bookings` | То же, что `/calendar` |
| `/cancel_booking <id>` | Отменить бронь по номеру |

### Бот бронирования (для пользователей)

| Команда | Что делает |
|---|---|
| `/start` | Начать новую заявку |
| `/my` | Список своих заявок кнопками |

---

## 🛠 Возможные проблемы

### `Chat not found` при отправке в группу

- `ADMIN_GROUP_ID` / `BOOKING_ADMIN_GROUP_ID` неверный или бот не в группе.
- Перепроверьте через `getUpdates`.
- Убедитесь, что группа — супергруппа (ID начинается с `-100`).

### `ImportError: cannot import name 'X'`

- В модуле нет переменной `X`.
- Проверка: `python -c "import texts_booking; print(dir(texts_booking))"`.

### `TimedOut` при загрузке фото

- Увеличьте `media_write_timeout` (в коде 180 секунд).
- Сожмите фото до 200–300 КБ.
- Используйте `file_id` (см. ниже).

### `Message is not modified`

- Не ошибка, контент не изменился. Обрабатывается — игнорируется.

### `Message can't be edited`

- Сообщение старше 48 часов. Бот присылает подсказку `/start`.

### Бот не видит Reply от других админов

- Включён privacy mode. Отключите: **Bot Settings** → **Group Privacy** → **Turn off**.

### `context.user_data` обнуляется

- `user_data` живёт только пока работает процесс. После перезапуска — теряется.
- Для заявок используется SQLite — данные не теряются.

### БД не сохраняется между перезапусками

- Проверьте, что `docker-compose.yml` содержит `volumes: - ./booking_data:/app/data`.
- Убедитесь, что папка `booking_data` существует на хосте.

### `unable to open database file`

- Папка `booking_data` не создана или нет прав.
- `database.py` создаёт её автоматически (`DB_PATH.parent.mkdir(parents=True, exist_ok=True)`), но лучше создать заранее: `mkdir -p booking_data`.

---

👨‍💻 Автор
Daria Barashkina
GitHub: @DariaBarashkina