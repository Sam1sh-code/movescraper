import asyncio
from scraper.engine import RightmoveEngine 
from scraper.parser import parse_rightmove
from utils.storage import save_to_json, save_to_csv 
from loguru import logger

async def main():
    logger.info("Старт программы парсинга Rightmove")
    
    # Ссылка на поиск недвижимости в Лондоне (Rightmove)
    target_url = "https://www.rightmove.co.uk/property-for-sale/find.html?locationIdentifier=REGION%5E87490"
    
    engine = RightmoveEngine(headless=False)
    
    try:
        await engine.start()
        page = await engine.get_page(target_url)
        
        logger.info("Ожидание инициализации внутренних скриптов Rightmove...")
        await page.wait_for_timeout(3000)
        
        # Передаем страницу в наш новый парсер Rightmove
        results = await parse_rightmove(page)
        
        logger.success(f"Итого успешно собрано объектов: {len(results)}")
        
        # Сохраняем результаты, если они есть. 
        # Явно указываем новые имена файлов для Rightmove!
        if results:
            save_to_json(results, filename="data/rightmove_results.json")
            save_to_csv(results, filename="data/rightmove_results.csv")
            
    except Exception as e:
        logger.error(f"Глобальная ошибка: {e}")
    finally:
        await engine.stop()

if __name__ == "__main__":
    asyncio.run(main())