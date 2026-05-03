from playwright.async_api import Page
from models.schemas import RealEstateProperty
from loguru import logger
import re

async def get_property_links(page: Page) -> list[str]:
    """Collects links to properties from the search page"""
    links = []
    
    try:
        reject_btn = page.get_by_text("Reject all", exact=False).first
        await reject_btn.click(timeout=5000)
        await page.wait_for_timeout(1000)
    except Exception:
        pass

    try:
        logger.info("Collecting links to properties...")
        CARD_SELECTOR = '[data-testid^="propertyCard-"]'
        await page.wait_for_selector(CARD_SELECTOR, timeout=15000)

        cards = await page.locator(CARD_SELECTOR).all()
        for card in cards:
            link_loc = card.locator('a').first
            url_path = await link_loc.get_attribute('href') if await link_loc.count() > 0 else ""
            
            if url_path and not url_path.startswith('http'):
                links.append(f"https://www.rightmove.co.uk{url_path}")
                
        logger.success(f"Collected {len(links)} links!")
    except Exception as e:
        logger.error(f"Error occurred while collecting links: {e}")
        await page.screenshot(path="data/error_links.png")

    return list(set(links)) #return unique links


async def parse_detail_page(page: Page, url: str) -> RealEstateProperty | None:
    """Opens the property page, extracts data using JavaScript and returns a RealEstateProperty object."""
    try:
        logger.info(f"Parsing: {url}")
        await page.goto(url, wait_until="domcontentloaded")
        
        await page.wait_for_function("() => window.PAGE_MODEL !== undefined", timeout=10000)
        
        model = await page.evaluate("() => window.PAGE_MODEL")
        prop_data = model.get('propertyData', {})
        
        title = prop_data.get('address', {}).get('displayAddress', 'Без названия')
        price = str(prop_data.get('prices', {}).get('primaryPrice', '0'))
        
        location = prop_data.get('location', {})
        lat = location.get('latitude')
        lon = location.get('longitude')
        
        added_on = model.get('analyticsInfo', {}).get('analyticsProperty', {}).get('added')
        if not added_on:
            added_text = prop_data.get('text', {}).get('addingUpdateInfo', 'N/A')
            added_on = re.sub(r'<[^>]+>', '', added_text)

        area_sqm = None     #Finding area in js
        
        sizings = prop_data.get('sizings', [])
        if sizings and len(sizings) > 0:
            size_data = sizings[0]
            if size_data.get('minimumSizeInSqm'):
                area_sqm = float(size_data.get('minimumSizeInSqm'))
            elif size_data.get('minimumSizeInSqft'):
                sq_ft = float(size_data.get('minimumSizeInSqft'))
                area_sqm = round(sq_ft * 0.0929, 2)
                
        # Check HTML
        if not area_sqm:
            try:
                size_loc = page.locator('[data-testid="info-reel-SIZE-text"]')
                if await size_loc.count() > 0:
                    size_text = await size_loc.inner_text()
                    
                    # Result must be: "9,727 sq ft\n904 sq m"
                    match_sqm = re.search(r'([\d,\.]+)\s*sq\s*m', size_text)
                    if match_sqm:
                        clean_num = match_sqm.group(1).replace(',', '') 
                        area_sqm = float(clean_num)
                    else:
                        match_sqft = re.search(r'([\d,\.]+)\s*sq\s*ft', size_text)
                        if match_sqft:
                            clean_num = match_sqft.group(1).replace(',', '')
                            area_sqm = round(float(clean_num) * 0.0929, 2)
            except Exception as e:
                logger.debug(f"HTML parsing of area failed: {e}")

        # Создаем модель
        item = RealEstateProperty(
            title=title,
            price=price,
            area_sqm=area_sqm,
            latitude=lat,
            longitude=lon,
            url=url,
            added_on=str(added_on).strip()
        )
        return item
        
    except Exception as e:
        logger.warning(f"Failed to parse {url}. Error: {e}")
        return None