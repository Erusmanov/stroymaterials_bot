#!/bin/bash

# Скрипт для быстрого запуска бота

echo "🤖 Stroymaterials Bot - Quick Start"
echo "===================================="
echo ""

# Проверка .env файла
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  Please edit .env file and add your tokens:"
    echo "   - TELEGRAM_BOT_TOKEN"
    echo "   - ANTHROPIC_API_KEY"
    echo ""
    echo "Then run this script again."
    exit 1
fi

# Проверка Docker
if command -v docker-compose &> /dev/null; then
    echo "🐳 Starting with Docker Compose..."
    docker-compose up -d
    echo ""
    echo "✅ Bot started in Docker!"
    echo "📊 Check logs: docker-compose logs -f bot"
    echo "🛑 Stop bot: docker-compose down"
else
    echo "🐍 Starting with Python..."
    
    # Проверка venv
    if [ ! -d "venv" ]; then
        echo "📦 Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Активация venv
    source venv/bin/activate
    
    # Установка зависимостей
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
    
    # Запуск бота
    echo "🚀 Starting bot..."
    python main.py
fi
