# 🚀 Развертывание бота на продакшене

## Выбор хостинга

### Рекомендуемые VPS провайдеры (Россия):

1. **Timeweb** (рекомендуется)
   - 4 CPU, 4GB RAM, 60GB SSD
   - ~1,500₽/мес
   - https://timeweb.com

2. **Beget**
   - VPS-Start (2GB RAM)
   - ~700₽/мес
   - https://beget.com

3. **RuVDS**
   - VDS-Base
   - ~900₽/мес
   - https://ruvds.com

### Минимальные требования:
- CPU: 2 ядра
- RAM: 2GB
- SSD: 20GB
- ОС: Ubuntu 22.04 LTS

---

## Шаг 1: Подготовка сервера

### 1.1 Подключение к серверу

```bash
ssh root@your_server_ip
```

### 1.2 Обновление системы

```bash
apt update && apt upgrade -y
```

### 1.3 Установка необходимого ПО

```bash
# Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Docker Compose
apt install docker-compose -y

# Git
apt install git -y

# Полезные утилиты
apt install htop nano curl wget -y
```

### 1.4 Настройка firewall

```bash
# UFW
ufw allow 22/tcp  # SSH
ufw allow 80/tcp  # HTTP (если будет веб-панель)
ufw allow 443/tcp # HTTPS
ufw enable
```

---

## Шаг 2: Развертывание бота

### 2.1 Клонирование репозитория

```bash
cd /opt
git clone https://github.com/your-repo/stroymaterials_bot.git
cd stroymaterials_bot
```

### 2.2 Настройка окружения

```bash
# Создаем .env
cp .env.example .env
nano .env
```

**Заполните .env файл:**
```env
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
ANTHROPIC_API_KEY=your_claude_api_key

DATABASE_URL=sqlite+aiosqlite:///./stroymaterials.db
REDIS_URL=redis://redis:6379/0

PARSER_TIMEOUT=10
MAX_CONCURRENT_PARSERS=3
USE_PROXY=false

CLAUDE_MODEL=claude-haiku-4-5-20251001
MAX_TOKENS=1000

LOG_LEVEL=INFO
```

Сохраните: `Ctrl+O`, `Enter`, `Ctrl+X`

### 2.3 Запуск через Docker Compose

```bash
# Сборка и запуск
docker-compose up -d

# Проверка логов
docker-compose logs -f bot

# Проверка статуса
docker-compose ps
```

---

## Шаг 3: Настройка автозапуска

### 3.1 Создание systemd сервиса

```bash
nano /etc/systemd/system/stroymaterials-bot.service
```

Вставьте:
```ini
[Unit]
Description=Stroymaterials Telegram Bot
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/stroymaterials_bot
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

### 3.2 Активация сервиса

```bash
systemctl daemon-reload
systemctl enable stroymaterials-bot
systemctl start stroymaterials-bot
```

### 3.3 Проверка статуса

```bash
systemctl status stroymaterials-bot
```

---

## Шаг 4: Мониторинг и логи

### 4.1 Просмотр логов

```bash
# Все логи
docker-compose logs -f

# Только бот
docker-compose logs -f bot

# Последние 100 строк
docker-compose logs --tail=100 bot

# Логи за сегодня
cd logs
cat bot_$(date +%Y-%m-%d).log
```

### 4.2 Мониторинг ресурсов

```bash
# Использование ресурсов контейнеров
docker stats

# Общее использование сервера
htop
```

### 4.3 Настройка алертов (опционально)

**Установка Telegram Alert Bot:**

```bash
# Скрипт для мониторинга
cat > /opt/monitor.sh << 'EOF'
#!/bin/bash
BOT_TOKEN="your_bot_token"
CHAT_ID="your_chat_id"

# Проверка работы бота
if ! docker-compose -f /opt/stroymaterials_bot/docker-compose.yml ps | grep -q "Up"; then
    curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
        -d chat_id=$CHAT_ID \
        -d text="⚠️ Бот упал! Перезапускаю..."
    
    cd /opt/stroymaterials_bot
    docker-compose restart bot
fi
EOF

chmod +x /opt/monitor.sh

# Добавить в crontab (каждые 5 минут)
crontab -e
# Добавить строку:
# */5 * * * * /opt/monitor.sh
```

---

## Шаг 5: Резервное копирование

### 5.1 Настройка бэкапов

```bash
# Скрипт для бэкапа
cat > /opt/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y-%m-%d_%H-%M)
BOT_DIR="/opt/stroymaterials_bot"

# Создаем директорию для бэкапов
mkdir -p $BACKUP_DIR

# Бэкап базы данных
cp $BOT_DIR/stroymaterials.db $BACKUP_DIR/db_$DATE.db

# Бэкап логов
tar -czf $BACKUP_DIR/logs_$DATE.tar.gz $BOT_DIR/logs/

# Удаление старых бэкапов (старше 30 дней)
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
EOF

chmod +x /opt/backup.sh

# Автоматический бэкап каждый день в 03:00
crontab -e
# Добавить:
# 0 3 * * * /opt/backup.sh
```

### 5.2 Восстановление из бэкапа

```bash
# Остановить бота
cd /opt/stroymaterials_bot
docker-compose down

# Восстановить БД
cp /opt/backups/db_2025-02-13_03-00.db ./stroymaterials.db

# Запустить бота
docker-compose up -d
```

---

## Шаг 6: Обновление бота

### 6.1 Обновление кода

```bash
cd /opt/stroymaterials_bot

# Сохранить изменения (если есть)
git stash

# Получить новый код
git pull origin main

# Применить изменения обратно (если были)
git stash pop

# Пересобрать контейнеры
docker-compose down
docker-compose build
docker-compose up -d
```

### 6.2 Обновление зависимостей

```bash
# Если изменились requirements.txt
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

---

## Шаг 7: Безопасность

### 7.1 Создание non-root пользователя

```bash
# Создаем пользователя
adduser botuser
usermod -aG docker botuser
usermod -aG sudo botuser

# Переключаемся
su - botuser
```

### 7.2 Настройка SSH

```bash
# Редактируем SSH конфиг
sudo nano /etc/ssh/sshd_config

# Меняем:
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes

# Перезапускаем SSH
sudo systemctl restart sshd
```

### 7.3 Fail2Ban (защита от брутфорса)

```bash
sudo apt install fail2ban -y
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

---

## Шаг 8: Оптимизация

### 8.1 Ротация логов Docker

```bash
# Создаем конфиг
sudo nano /etc/docker/daemon.json
```

Вставьте:
```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

```bash
# Перезапускаем Docker
sudo systemctl restart docker
```

### 8.2 Настройка swap (если мало RAM)

```bash
# Создаем swap файл 2GB
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Делаем постоянным
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

---

## Шаг 9: Тестирование продакшена

### 9.1 Чек-лист после развертывания

- [ ] Бот отвечает на `/start`
- [ ] Поиск работает
- [ ] Парсеры возвращают результаты
- [ ] База данных сохраняет записи
- [ ] Логи пишутся корректно
- [ ] Мониторинг работает
- [ ] Бэкапы создаются
- [ ] Алерты приходят

### 9.2 Нагрузочное тестирование

```bash
# Установка локально
pip install aiogram pytest

# Запуск тестов
python -m pytest tests/
```

---

## Шаг 10: Доменное имя (опционально)

### 10.1 Webhook вместо polling (рекомендуется)

```bash
# Установка nginx
sudo apt install nginx -y

# Настройка SSL (Let's Encrypt)
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d yourdomain.com
```

### 10.2 Настройка webhook

В коде бота изменить:
```python
# Вместо polling
await dp.start_polling(bot)

# Использовать webhook
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

app = web.Application()
webhook_path = f"/webhook/{BOT_TOKEN}"
webhook_url = f"https://yourdomain.com{webhook_path}"

await bot.set_webhook(url=webhook_url)
SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=webhook_path)
setup_application(app, dp, bot=bot)
web.run_app(app, host='0.0.0.0', port=8080)
```

---

## Полезные команды

```bash
# Рестарт всех сервисов
docker-compose restart

# Просмотр ресурсов
docker stats

# Очистка неиспользуемых образов
docker system prune -a

# Логи с фильтром
docker-compose logs | grep ERROR

# Подключение к контейнеру
docker-compose exec bot bash

# Остановка всего
docker-compose down

# Запуск с пересборкой
docker-compose up -d --build
```

---

## Troubleshooting

### Проблема: Бот не отвечает

```bash
# Проверить статус
docker-compose ps

# Проверить логи
docker-compose logs --tail=50 bot

# Перезапустить
docker-compose restart bot
```

### Проблема: Ошибка парсинга

```bash
# Проверить доступность сайтов
curl -I https://leroymerlin.ru
curl -I https://petrovich.ru

# Проверить прокси (если используется)
curl --proxy http://proxy:port https://google.com
```

### Проблема: Out of memory

```bash
# Проверить использование
free -h

# Добавить swap (см. Шаг 8.2)
# Или увеличить RAM на VPS
```

---

## Контакты поддержки

- Техническая поддержка: @acrelis_support
- Email: support@acrelis.com
- Документация: https://docs.yourbot.com

---

**Развертывание завершено! 🎉**

**Следующие шаги:**
1. Протестируйте все функции
2. Настройте мониторинг
3. Запустите маркетинг
4. Собирайте обратную связь
