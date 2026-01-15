import time
import pandas as pd
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import os

class DynamicWebParser:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
        self.setup_driver()
    
    def setup_driver(self):
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        print("✅ Браузер запущен")
    
    def wait_for_element(self, by: By, selector: str, timeout: int = 10):
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, selector))
        )
    
    def scroll_to_bottom(self, pause_time: float = 1.0):
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        while True:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause_time)
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
    
    def get_page_source(self) -> str:
        return self.driver.page_source
    
    def close(self):
        if self.driver:
            self.driver.quit()
            print("✅ Браузер закрыт")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

class HabrParser(DynamicWebParser):
    def __init__(self, headless: bool = True):
        super().__init__(headless)
        self.base_url = "https://habr.com"
    
    def parse_articles(self, page_count: int = 2) -> List[Dict]:
        all_articles = []
        print("Начинаем парсинг статей с Habr...")
        
        for page_num in range(1, page_count + 1):
            print(f"  Страница {page_num}/{page_count}")
            url = f"{self.base_url}/ru/all/page{page_num}/"
            self.driver.get(url)
            
            self.wait_for_element(By.CLASS_NAME, "tm-articles-list__item", timeout=15)
            self.scroll_to_bottom(pause_time=0.5)
            
            html = self.get_page_source()
            articles = self._extract_articles_from_html(html)
            all_articles.extend(articles)
            
            if page_num < page_count:
                time.sleep(2)
        
        print(f"✅ Всего собрано статей: {len(all_articles)}")
        return all_articles
    
    def _extract_articles_from_html(self, html: str) -> List[Dict]:
        soup = BeautifulSoup(html, 'html.parser')
        articles = []
        
        article_elements = soup.find_all('article', class_='tm-articles-list__item')
        
        for article in article_elements:
            try:
                title_elem = article.find('h2', class_='tm-title')
                title = title_elem.text.strip() if title_elem else "Без заголовка"
                
                link_elem = article.find('a', class_='tm-title__link')
                link = f"{self.base_url}{link_elem['href']}" if link_elem and link_elem.get('href') else ""
                
                author_elem = article.find('a', class_='tm-user-info__username')
                author = author_elem.text.strip() if author_elem else "Неизвестный"
                
                time_elem = article.find('time')
                pub_time = time_elem['datetime'] if time_elem and time_elem.get('datetime') else ""
                
                hubs = []
                hub_elements = article.find_all('a', class_='tm-publication-hub__link')
                for hub in hub_elements:
                    hubs.append(hub.text.strip())
                
                rating_elem = article.find('span', class_='tm-votes-meter__value')
                rating = rating_elem.text.strip() if rating_elem else "0"
                
                preview_elem = article.find('div', class_='article-formatted-body')
                preview = preview_elem.text.strip() if preview_elem else ""
                if len(preview) > 200:
                    preview = preview[:200] + '...'
                
                article_data = {
                    'title': title,
                    'link': link,
                    'author': author,
                    'publication_time': pub_time,
                    'hubs': ', '.join(hubs[:3]),
                    'rating': rating,
                    'preview': preview,
                    'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                articles.append(article_data)
                
            except Exception as e:
                continue
        
        return articles