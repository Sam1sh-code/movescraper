# Rightmove Property Scraper Pro 🏠🚀

A high-performance, asynchronous web scraper built with Python and Playwright to extract real estate data from Rightmove (UK). Features a modern GUI and utilizes a hybrid parsing approach (DOM + internal JSON API) to bypass dynamic React class mutations and GDPR banners.

## ✨ Key Features
* **Modern GUI:** Easy-to-use control panel built with `customtkinter` (Dark Mode support).
* **Asynchronous Concurrency:** Scrapes multiple property pages simultaneously using Playwright and `asyncio` for maximum speed.
* **Deep Data Extraction:** Extracts exact coordinates (Latitude/Longitude), raw prices, calculates Price per SqM, and formats dates automatically.
* **Hybrid Parsing Engine:** Extracts hidden Next.js/React state data (`window.PAGE_MODEL`) to bypass standard HTML parsing limitations.
* **Robust Validation:** Uses `Pydantic` for strict data cleaning and on-the-fly metric conversions (e.g., Sq Ft to Sq M).
* **Auto-Export:** Saves scraped data directly to `.csv` (for Excel/analytics) and `.json` (for databases).

## 🛠️ Tech Stack
* **Python 3.10+**
* **Playwright** (Headless browser automation)
* **CustomTkinter** (Modern UI)
* **Pydantic** (Data validation & typing)
* **Loguru** (Advanced terminal logging)
* **Poetry** (Dependency management)

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/Sam1sh-code/rightmove-scraper-pro.git](https://github.com/Sam1sh-code/rightmove-scraper-pro.git)
   cd rightmove-scraper-pro

2. Install dependencies using Poetry:

    Bash
    poetry install

3. Install Playwright browsers (Chromium):

    Bash
    poetry run playwright install chromium

-    Usage
Launch the scraper via the graphical interface:

    Bash
    poetry run python gui.py

1. Select the target London district from the dropdown menu
2. Adjust the number of pages (scraping depth) and parallel tabs (speed).
3. Click Start and monitor the live progress in your terminal.
4. Access your compiled datasets in the data/ directory!

Disclaimer
This project is created for educational purposes and portfolio demonstration only. Please ensure your web scraping activities comply with Rightmove's Terms of Service and local data protection regulations (e.g., GDPR). It is highly recommended to use proxies to prevent IP rate-limiting during large-scale extractions.