import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import Stealth  
from loguru import logger

class RightmoveEngine:
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.browser = None
        self.context = None
        self.playwright = None

    async def start(self):
        """Starts the Playwright browser in Stealth mode."""
        logger.info("Starting Playwright...")
        self.playwright = await async_playwright().start()
        
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 750}
        )

        stealth = Stealth()
        await stealth.apply_stealth_async(self.context)
        
        logger.success("Brauser starting in Stelth mode")

    async def get_page(self, url: str):
        """Opens a new page and navigates to the specified URL."""
        page = await self.context.new_page()
        
        logger.info(f"Navigating to page: {url}")
        await page.goto(url, wait_until="domcontentloaded")
        return page

    async def stop(self):
        """Stops the Playwright browser and cleans up resources."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Brauser closed")