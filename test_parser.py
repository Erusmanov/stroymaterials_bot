"""Тестовый скрипт для проверки работы парсеров"""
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

from parsers.leroy_parser import leroy_parser
from parsers.petrovich_parser import petrovich_parser
from parsers.parser_manager import parser_manager


async def test_single_parser(parser, query: str):
    """Тест одного парсера"""
    logger.info(f"\n{'='*60}")
    logger.info(f"Testing {parser.name} with query: '{query}'")
    logger.info(f"{'='*60}\n")
    
    try:
        results = await parser.search(query, limit=3)
        
        if not results:
            logger.warning(f"No results found on {parser.name}")
            return
        
        logger.success(f"Found {len(results)} products on {parser.name}:")
        
        for i, product in enumerate(results, 1):
            logger.info(f"\n{i}. {product['name'][:80]}")
            logger.info(f"   Price: {product.get('price', 'N/A')} ₽")
            logger.info(f"   Delivery: {product.get('delivery_days', 'N/A')} days")
            logger.info(f"   URL: {product.get('url', 'N/A')[:80]}")
        
    except Exception as e:
        logger.error(f"Error testing {parser.name}: {e}", exc_info=True)
    finally:
        await parser.close_session()


async def test_parser_manager(query: str):
    """Тест менеджера парсеров"""
    logger.info(f"\n{'='*60}")
    logger.info(f"Testing Parser Manager with query: '{query}'")
    logger.info(f"{'='*60}\n")
    
    try:
        results = await parser_manager.search_all(query, limit_per_source=3)
        
        if not results:
            logger.warning("No results found")
            return
        
        logger.success(f"Found {len(results)} total products:")
        
        # Группируем по источникам
        by_source = {}
        for product in results:
            source = product.get('source', 'Unknown')
            if source not in by_source:
                by_source[source] = []
            by_source[source].append(product)
        
        for source, products in by_source.items():
            logger.info(f"\n{source}: {len(products)} products")
            for i, product in enumerate(products, 1):
                logger.info(f"  {i}. {product['name'][:60]} - {product.get('price', 'N/A')} ₽")
        
    except Exception as e:
        logger.error(f"Error testing parser manager: {e}", exc_info=True)
    finally:
        await parser_manager.close_all()


async def main():
    """Главная функция тестирования"""
    test_queries = [
        "кирпич",
        "цемент м500",
        "утеплитель",
    ]
    
    logger.info("Starting parser tests...\n")
    
    # Выбираем тестовый запрос
    query = test_queries[0]  # Можно изменить на другой
    
    # Тест 1: Леруа Мерлен
    await test_single_parser(leroy_parser, query)
    
    # Небольшая пауза
    await asyncio.sleep(2)
    
    # Тест 2: Петрович
    await test_single_parser(petrovich_parser, query)
    
    # Небольшая пауза
    await asyncio.sleep(2)
    
    # Тест 3: Все парсеры через менеджер
    await test_parser_manager(query)
    
    logger.info("\n" + "="*60)
    logger.info("Testing completed!")
    logger.info("="*60)


if __name__ == "__main__":
    asyncio.run(main())
