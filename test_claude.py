"""Тестовый скрипт для проверки работы Claude API"""
import asyncio
import sys
from loguru import logger

# Настройка логирования
logger.remove()
logger.add(
    sys.stderr,
    level="INFO",
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>"
)

from ai.claude_client import claude_client


async def test_query_analysis():
    """Тест анализа запросов"""
    test_queries = [
        "нужен кирпич М150 красный для строительства дома",
        "утеплитель для балкона недорого",
        "цемент М500 50кг с быстрой доставкой",
        "профлист оцинкованный для забора",
        "гипсокартон влагостойкий",
    ]
    
    logger.info("Testing Claude API - Query Analysis\n")
    logger.info("="*60)
    
    for query in test_queries:
        logger.info(f"\nQuery: '{query}'")
        logger.info("-"*60)
        
        try:
            result = await claude_client.analyze_user_query(query)
            
            logger.success("Analysis result:")
            logger.info(f"  Category: {result.get('category')}")
            logger.info(f"  Keywords: {result.get('keywords')}")
            logger.info(f"  Price range: {result.get('price_range')}")
            logger.info(f"  Delivery priority: {result.get('delivery_priority')}")
            logger.info(f"  Search query: {result.get('search_query')}")
            logger.info(f"  Specifications: {result.get('specifications')}")
            
        except Exception as e:
            logger.error(f"Error: {e}", exc_info=True)
        
        # Пауза между запросами
        await asyncio.sleep(1)
    
    logger.info("\n" + "="*60)
    logger.info("Query analysis testing completed!")


async def test_product_normalization():
    """Тест нормализации названий товаров"""
    test_products = [
        "Кирпич керамический рядовой полнотелый М-150 250x120x65 мм ГОСТ",
        "Кирпич М150 полнотелый керамич. 250х120х65",
        "Профлист С8-1150 оцинкованный с полимерным покрытием 0.5мм RAL 3005",
        "Утеплитель Rockwool Лайт Баттс 50мм 1200x600 мм (упаковка 10 шт)",
    ]
    
    logger.info("\n\nTesting Claude API - Product Normalization\n")
    logger.info("="*60)
    
    for product_name in test_products:
        logger.info(f"\nOriginal: {product_name}")
        
        try:
            normalized = await claude_client.normalize_product_name(product_name)
            logger.success(f"Normalized: {normalized}")
            
        except Exception as e:
            logger.error(f"Error: {e}", exc_info=True)
        
        # Пауза между запросами
        await asyncio.sleep(1)
    
    logger.info("\n" + "="*60)
    logger.info("Product normalization testing completed!")


async def test_product_ranking():
    """Тест ранжирования товаров"""
    mock_products = [
        {
            "name": "Кирпич М150 красный",
            "price": 15.0,
            "delivery_days": 3,
            "source": "Леруа Мерлен"
        },
        {
            "name": "Кирпич М150 красный полнотелый",
            "price": 12.0,
            "delivery_days": 7,
            "source": "Петрович"
        },
        {
            "name": "Кирпич керамический М150",
            "price": 18.0,
            "delivery_days": 1,
            "source": "ОБИ"
        },
    ]
    
    user_query = "кирпич М150 недорого"
    
    logger.info("\n\nTesting Claude API - Product Ranking\n")
    logger.info("="*60)
    logger.info(f"\nUser query: '{user_query}'")
    logger.info("\nProducts before ranking:")
    for i, p in enumerate(mock_products, 1):
        logger.info(f"{i}. {p['name']} - {p['price']}₽ ({p['delivery_days']} дн.)")
    
    try:
        # Анализируем запрос
        analysis = await claude_client.analyze_user_query(user_query)
        
        # Ранжируем товары
        ranked = await claude_client.rank_products(mock_products, user_query, analysis)
        
        logger.info("\nProducts after ranking:")
        for i, p in enumerate(ranked, 1):
            logger.success(f"{i}. {p['name']} - {p['price']}₽ ({p['delivery_days']} дн.)")
        
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
    
    logger.info("\n" + "="*60)
    logger.info("Product ranking testing completed!")


async def main():
    """Главная функция тестирования"""
    logger.info("Starting Claude API tests...\n")
    
    try:
        # Тест 1: Анализ запросов
        await test_query_analysis()
        
        # Тест 2: Нормализация товаров
        await test_product_normalization()
        
        # Тест 3: Ранжирование товаров
        await test_product_ranking()
        
        logger.info("\n" + "="*60)
        logger.info("✅ All tests completed successfully!")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Testing failed: {e}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())
