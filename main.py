import asyncio
from scraper.engine import RightmoveEngine 
from scraper.parser import get_property_links, parse_detail_page
from utils.storage import save_to_json, save_to_csv 
from loguru import logger

async def process_link(context, link, semaphore):
    """Worker: takes a link, opens a new tab, parses it, and closes the tab"""
    async with semaphore: # Wait if maximum number of tabs are already open
        page = await context.new_page()     #Open a new tab
        try:
            item = await parse_detail_page(page, link)
            return item
        finally:
            await page.close() 

async def run_scraper(location_id: str, pages_to_scrape: int, max_tabs: int):
    logger.info(f"Start: Rightmove Deep Scan | Region: {location_id} | Pages: {pages_to_scrape} | Tabs: {max_tabs}")
    
#location_id to link
    base_url = f"https://www.rightmove.co.uk/property-for-sale/find.html?locationIdentifier={location_id}"
    
    engine = RightmoveEngine(headless=True) 
    
    try:
        await engine.start()
        main_page = await engine.get_page(base_url)
        all_links = []
        
        for i in range(pages_to_scrape):
            offset = i * 24 
            page_url = f"{base_url}&index={offset}"
            
            logger.info(f"Scraping links from page {i + 1}...")
            await main_page.goto(page_url)
            await main_page.wait_for_timeout(2000)
            
            links = await get_property_links(main_page)
            all_links.extend(links)
            
        all_links = list(set(all_links))
        logger.success(f"Total unique links collected: {len(all_links)}")
        
        #Use semaphore to limit the number of concurrent tabs
        semaphore = asyncio.Semaphore(max_tabs) 
        
        tasks = [process_link(engine.context, link, semaphore) for link in all_links]
        results_raw = await asyncio.gather(*tasks)
        results = [r for r in results_raw if r]
        
        logger.success(f"Total successfully collected objects: {len(results)}")
        
        if results:
            save_to_json(results, filename="data/rightmove_results.json")
            save_to_csv(results, filename="data/rightmove_results.csv")
            
    except Exception as e:
        logger.error(f"Global error: {e}")
    finally:
        await engine.stop()