import re
import time
from datetime import date
from typing import Optional

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from src.models.pydantic_models import RulingCreate

MONTH_NAMES = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4,
    "мая": 5, "июня": 6, "июля": 7, "августа": 8,
    "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12,
}


class LegalSiteScraper:
    SITE = "https://sudact.ru"

    def __init__(self, driver_path: str = "chromedriver", headless: bool = True):
        opts = Options()
        if headless:
            opts.add_argument("--headless")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        self.driver = webdriver.Chrome(options=opts)
        self.waiter = WebDriverWait(self.driver, 10)

    def shutdown(self):
        self.driver.quit()

    def go_to(self, url: str):
        self.driver.get(url)
        time.sleep(2)

    def fetch_body_text(self) -> str:
        el = self.waiter.until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        return el.text

    def fetch_page_source(self) -> str:
        return self.driver.page_source

    def extract_article(self, html: str) -> dict:
        soup = BeautifulSoup(html, "html.parser")
        title_tag = soup.find("h1") or soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""

        container = soup.find("div", class_=re.compile(r"content|text|article"))
        if not container:
            container = soup.find("body")

        text = container.get_text(separator="\n", strip=True) if container else ""

        hyperlinks = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("/") or self.SITE in href:
                full = href if href.startswith("http") else self.SITE + href
                hyperlinks.append({"label": a.get_text(strip=True), "url": full})

        return {"title": title, "text": text, "links": hyperlinks}

    def scrape_page(self, url: str) -> RulingCreate:
        self.go_to(url)
        html = self.fetch_page_source()
        data = self.extract_article(html)
        soup = BeautifulSoup(html, "html.parser")

        raw = data["text"]

        case_ref = None
        m = re.search(r"(?:дело|Дело)\s*[N№]\s*([А-ЯA-Z0-9-/]+)", raw)
        if m:
            case_ref = m.group(1)

        ruling_date = None
        m = re.search(
            r"(\d{1,2})\s+(января|февраля|марта|апреля|мая|июня|"
            r"июля|августа|сентября|октября|ноября|декабря)\s+(\d{4})",
            raw,
        )
        if m:
            mn = MONTH_NAMES.get(m.group(2).lower())
            if mn:
                try:
                    ruling_date = date(int(m.group(3)), mn, int(m.group(1)))
                except (ValueError, OverflowError):
                    ruling_date = None

        magistrate = None
        m = re.search(r"Судья[:\s]*([А-ЯЁ][а-яё]+\s+[А-ЯЁ]\.[А-ЯЁ]\.)", raw)
        if m:
            magistrate = m.group(1)

        location = None
        m = re.search(r"г\.\s*([А-ЯЁ][а-яё]+)", raw)
        if m:
            location = m.group(1)

        return RulingCreate(
            ruling_number=None,
            ruling_date=ruling_date,
            case_ref=case_ref,
            location=location,
            magistrate=magistrate,
            body_text=raw,
        )

    def list_links(self, page_url: str) -> list[dict]:
        self.go_to(page_url)
        html = self.fetch_page_source()
        soup = BeautifulSoup(html, "html.parser")
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "law" in href and href.endswith("/"):
                full = href if href.startswith("http") else self.SITE + href
                links.append({"label": a.get_text(strip=True), "url": full})
        return links
