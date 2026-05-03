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

async def main():
    logger.info("Starting: Rightmove Deep Scan + Pagination + Tabs")
    
    base_url = "https://www.rightmove.co.uk/property-for-sale/find.html?locationIdentifier=REGION%5E87490"
    engine = RightmoveEngine(headless=True)
    
    try:
        await engine.start()
        main_page = await engine.get_page(base_url)
        all_links = []
        
        # take pages_src
        pages_to_scrape = 40 # 3 pages for start(42 objects max), but you can increase this number to scrape more pages
        
        for i in range(pages_to_scrape):
            offset = i * 24 # Rightmove views 24 objects per page, so for page 2 offset=24, for page 3 offset=48, etc.
            page_url = f"{base_url}&index={offset}"
            
            logger.info(f"Scraping links from page {i + 1}...")
            await main_page.goto(page_url)
            await main_page.wait_for_timeout(2000)
            
            links = await get_property_links(main_page)
            all_links.extend(links)
            
        all_links = list(set(all_links))
        logger.success(f"Total unique links collected: {len(all_links)}")
        
        # 
        logger.info("Starting turbo mode (3 tabs simultaneously)...")
                    #Semaphore takes limit of concurrent tasks. Here we allow 3 tabs to be open at the same time.
        semaphore = asyncio.Semaphore(10) 
        
                    #Create a list of tasks for each link
        tasks = [process_link(engine.context, link, semaphore) for link in all_links] #for test
        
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

if __name__ == "__main__":
    asyncio.run(main())