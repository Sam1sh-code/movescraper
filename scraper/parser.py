from playwright.async_api import Page
from models.schemas import RealEstateProperty
from loguru import logger

async def parse_rightmove(page: Page) -> list[RealEstateProperty]:
    parsed_data = []
    
    # === БЛОК 1: ИЗОЛИРОВАННАЯ РАБОТА С КУКИ (GDPR) ===
    try:
        logger.info("Ищу баннер с куками...")
        
        # Используем get_by_text, чтобы найти текст в любом элементе (не только в <button>)
        # exact=False позволяет найти кнопку, даже если там есть пробелы или текст чуть отличается
        reject_btn = page.get_by_text("Reject all", exact=False).first
        
        # Даем 5 секунд на появление окна и кликаем
        await reject_btn.click(timeout=5000)
        logger.success("Баннер cookies закрыт!")
        
        # Обязательно ждем пару секунд, чтобы анимация исчезновения окна завершилась
        await page.wait_for_timeout(2000) 
        
    except Exception:
        # Если кнопки нет (или таймаут) — ошибка перехватывается здесь, 
        # и скрипт спокойно продолжает работу, не падая целиком.
        logger.warning("Кнопка 'Reject All' не найдена или баннера нет. Идем дальше.")


    # === БЛОК 2: ОСНОВНОЙ ПАРСИНГ ОБЪЯВЛЕНИЙ ===
    try:
        logger.info("Ждем загрузки карточек объявлений...")
        
        # Ждем появления основного класса карточки на странице
        await page.wait_for_selector('.propertyCard', timeout=15000)

        # Собираем все найденные карточки в список
        cards = await page.locator('.propertyCard').all()
        logger.info(f"Найдено элементов на странице: {len(cards)}")

        for card in cards:
            try:
                # 1. Проверка валидности карточки
                # Rightmove часто вставляет пустые слоты или рекламу с тем же классом
                card_id = await card.get_attribute("id")
                if not card_id or "property-" not in card_id:
                    continue

                # 2. Извлечение данных
                # Заголовок (обычно это адрес объекта)
                title_loc = card.locator('address')
                title = await title_loc.inner_text() if await title_loc.count() > 0 else "Без названия"

                # Цена (знак фунта уберется автоматически в моделях Pydantic)
                price_loc = card.locator('.propertyCard-priceValue')
                price_text = await price_loc.inner_text() if await price_loc.count() > 0 else "0"

                # Ссылка на само объявление
                link_loc = card.locator('.propertyCard-link')
                url_path = await link_loc.get_attribute('href') if await link_loc.count() > 0 else ""
                url = f"https://www.rightmove.co.uk{url_path}" if url_path else ""

                # Дата добавления или снижения цены
                added_loc = card.locator('.propertyCard-branchSummary-addedOrReduced')
                added_on = await added_loc.inner_text() if await added_loc.count() > 0 else "Неизвестно"

                # 3. Валидация и очистка через Pydantic
                item = RealEstateProperty(
                    title=title.replace('\n', ', ').strip(), # Убираем переносы строк в адресе
                    price=price_text,
                    area_sqm=None, # Площади на странице поиска нет
                    latitude=None, # Координаты на странице поиска скрыты
                    longitude=None,
                    url=url,
                    added_on=added_on.strip()
                )
                parsed_data.append(item)

            except Exception as e:
                logger.warning(f"Ошибка при обработке отдельной карточки {card_id}: {e}")
                continue

    except Exception as e:
        logger.error(f"Глобальная ошибка при парсинге: {e}")
        # Если страница вообще не загрузилась или верстка кардинально поменялась
        await page.screenshot(path="data/error_screen_final.png")

    return parsed_data
