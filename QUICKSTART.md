# 🚀 Быстрый старт

## Шаг 1: Получение токенов

### Telegram Bot Token
1. Откройте Telegram и найдите @BotFather
2. Отправьте команду `/newbot`
3. Следуйте инструкциям (имя бота, username)
4. Сохраните полученный токен (выглядит как `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Anthropic API Key
1. Перейдите на https://console.anthropic.com/
2. Зарегистрируйтесь или войдите
3. Перейдите в раздел "API Keys"
4. Создайте новый ключ
5. Сохраните ключ (выглядит как `sk-ant-...`)

**Важно**: На аккаунте Anthropic должны быть средства (минимум $5)

## Шаг 2: Настройка проекта

1. Скопируйте файл примера:
```bash
cp .env.example .env
```

2. Откройте `.env` в текстовом редакторе:
```bash
nano .env
# или
vim .env
# или любой другой редактор
```

3. Вставьте ваши токены:
```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxx
```

4. Сохраните файл (Ctrl+O, Enter, Ctrl+X в nano)

## Шаг 3: Запуск

### Вариант A: Через Docker (рекомендуется)

```bash
# Установите Docker (если не установлен):
# Linux:
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Запустите бота:
docker-compose up -d

# Проверьте логи:
docker-compose logs -f bot

# Остановка:
docker-compose down
```

### Вариант B: Локально через Python

```bash
# Запустите скрипт:
./run.sh

# Или вручную:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Шаг 4: Тестирование

1. Откройте Telegram
2. Найдите вашего бота по username
3. Отправьте `/start`
4. Попробуйте поиск: "кирпич красный"

## 🐛 Если что-то не работает

### Бот не отвечает
```bash
# Проверьте логи
docker-compose logs -f bot

# Проверьте правильность токена в .env
cat .env | grep TELEGRAM_BOT_TOKEN
```

### Ошибка Claude API
```bash
# Проверьте баланс: https://console.anthropic.com/
# Проверьте правильность ключа:
cat .env | grep ANTHROPIC_API_KEY
```

### Ошибка парсинга
- Подождите 30-60 секунд между запросами
- Некоторые сайты могут блокировать частые запросы
- Попробуйте другой запрос

## 📊 Тестирование парсеров

```bash
# Тест парсеров без запуска бота:
python test_parser.py
```

## ⚙️ Полезные команды

```bash
# Перезапуск бота (Docker):
docker-compose restart bot

# Просмотр всех логов:
docker-compose logs

# Очистка кэша и перезапуск:
docker-compose down -v
docker-compose up -d

# Обновление кода:
git pull
docker-compose down
docker-compose build
docker-compose up -d
```

## 📞 Помощь

Если возникли проблемы:
- Проверьте README.md (полная документация)
- Напишите в @acrelis_support
- Создайте issue в GitHub

---

**Готово! Бот должен работать 🎉**
