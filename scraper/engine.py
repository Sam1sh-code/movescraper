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
        """Запуск браузера с настройками невидимости"""
        logger.info("Запуск браузера Playwright...")
        self.playwright = await async_playwright().start()
        
        # Запускаем Chromium
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        
        # Создаем контекст с эмуляцией реального пользователя
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080}
        )
        
        # НОВЫЙ СПОСОБ: Применяем Stealth ко всему контексту сразу
        stealth = Stealth()
        await stealth.apply_stealth_async(self.context)
        
        logger.success("Браузер успешно запущен в Stealth-режиме")

    async def get_page(self, url: str):
        """Открывает страницу (Stealth уже работает под капотом)"""
        page = await self.context.new_page()
        
        logger.info(f"Переход на страницу: {url}")
        # Изменили networkidle на domcontentloaded
        await page.goto(url, wait_until="domcontentloaded")
        return page

    async def stop(self):
        """Закрытие браузера и очистка ресурсов"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Браузер закрыт")