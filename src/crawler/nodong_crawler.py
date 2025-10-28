"""
노동OK 웹사이트 크롤러
상담글을 수집하여 구조화된 데이터로 저장
"""

import time
import json
import yaml
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class NodongCrawler:
    """노동OK 웹사이트 크롤러"""

    def __init__(self, config_path: str = "config/crawler_config.yaml"):
        """
        초기화

        Args:
            config_path: 설정 파일 경로
        """
        self.config = self._load_config(config_path)
        self.nodong_config = self.config.get('nodong', {})
        self.base_url = self.nodong_config.get('base_url')
        self.articles = []

    def _load_config(self, config_path: str) -> Dict:
        """설정 파일 로드"""
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return {}

    def _get_selenium_driver(self):
        """Selenium WebDriver 생성 (봇 탐지 우회)"""
        chrome_options = Options()

        # Headless 모드
        if self.nodong_config.get('crawling', {}).get('headless', True):
            chrome_options.add_argument('--headless=new')

        # 기본 설정
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')

        # 봇 탐지 우회
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # 실제 User-Agent
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')

        # 언어 설정
        chrome_options.add_argument('--lang=ko-KR')

        # 알림 차단
        prefs = {
            "profile.default_content_setting_values.notifications": 2,
        }
        chrome_options.add_experimental_option("prefs", prefs)

        driver = webdriver.Chrome(options=chrome_options)

        # WebDriver 속성 숨기기
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
        })

        return driver

    def crawl_list_page(self, page: int = 1) -> List[Dict]:
        """
        목록 페이지에서 상담글 링크 수집

        Args:
            page: 페이지 번호

        Returns:
            상담글 정보 리스트
        """
        list_config = self.nodong_config.get('list_page', {})
        url_pattern = list_config.get('url_pattern', self.base_url)
        url = url_pattern.format(page=page)

        articles = []

        try:
            use_selenium = self.nodong_config.get('crawling', {}).get('use_selenium', False)

            if use_selenium:
                driver = self._get_selenium_driver()
                driver.get(url)
                time.sleep(2)  # 페이지 로딩 대기
                html = driver.page_source
                driver.quit()
            else:
                response = requests.get(url, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                html = response.text

            soup = BeautifulSoup(html, 'html.parser')
            selectors = list_config.get('selectors', {})

            # 링크 추출 (실제 셀렉터로 교체 필요)
            article_links = soup.select(selectors.get('article_links', 'a'))

            for link in article_links:
                article = {
                    'url': link.get('href'),
                    'title': link.select_one(selectors.get('title', '.title')),
                    'preview': link.select_one(selectors.get('preview', '.preview')),
                    'date': link.select_one(selectors.get('date', '.date')),
                    'crawled_at': datetime.now().isoformat()
                }

                # None 값 처리
                article['title'] = article['title'].text.strip() if article['title'] else ''
                article['preview'] = article['preview'].text.strip() if article['preview'] else ''
                article['date'] = article['date'].text.strip() if article['date'] else ''

                # 상대 URL을 절대 URL로 변환
                if article['url'] and not article['url'].startswith('http'):
                    article['url'] = f"{self.base_url.rstrip('/')}/{article['url'].lstrip('/')}"

                if article['url']:
                    articles.append(article)

            print(f"페이지 {page}에서 {len(articles)}개 상담글 링크 수집")

        except Exception as e:
            print(f"페이지 {page} 크롤링 중 오류: {e}")

        delay = self.nodong_config.get('crawling', {}).get('delay_seconds', 2)
        time.sleep(delay)

        return articles

    def crawl_detail_page(self, url: str) -> Optional[Dict]:
        """
        상세 페이지에서 상담 내용 수집

        Args:
            url: 상담글 URL

        Returns:
            상담 내용
        """
        detail_config = self.nodong_config.get('detail_page', {})

        try:
            use_selenium = self.nodong_config.get('crawling', {}).get('use_selenium', False)

            if use_selenium:
                driver = self._get_selenium_driver()
                driver.get(url)
                time.sleep(2)
                html = driver.page_source
                driver.quit()
            else:
                response = requests.get(url, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                html = response.text

            soup = BeautifulSoup(html, 'html.parser')
            selectors = detail_config.get('selectors', {})

            # 내용 추출
            title_elem = soup.select_one(selectors.get('title', 'h1'))
            content_elem = soup.select_one(selectors.get('content', '.content'))
            date_elem = soup.select_one(selectors.get('date', '.date'))
            category_elem = soup.select_one(selectors.get('category', '.category'))

            article = {
                'url': url,
                'title': title_elem.text.strip() if title_elem else '',
                'content': content_elem.text.strip() if content_elem else '',
                'date': date_elem.text.strip() if date_elem else '',
                'category': category_elem.text.strip() if category_elem else '',
                'crawled_at': datetime.now().isoformat()
            }

            print(f"상담글 수집 완료: {article['title'][:30]}...")

            delay = self.nodong_config.get('crawling', {}).get('delay_seconds', 2)
            time.sleep(delay)

            return article

        except Exception as e:
            print(f"URL {url} 크롤링 중 오류: {e}")
            return None

    def crawl_all(self, max_pages: Optional[int] = None) -> List[Dict]:
        """
        전체 상담글 크롤링

        Args:
            max_pages: 최대 페이지 수 (None이면 설정값 사용)

        Returns:
            수집된 상담글 리스트
        """
        if max_pages is None:
            max_pages = self.nodong_config.get('crawling', {}).get('max_pages', 10)

        print(f"노동OK 크롤링 시작 (최대 {max_pages} 페이지)")

        all_articles = []

        # 1단계: 목록 페이지에서 링크 수집
        for page in range(1, max_pages + 1):
            article_links = self.crawl_list_page(page)
            all_articles.extend(article_links)

            if not article_links:
                print(f"페이지 {page}에 더 이상 글이 없습니다.")
                break

        print(f"총 {len(all_articles)}개 링크 수집 완료")

        # 2단계: 각 링크에서 상세 내용 수집
        detailed_articles = []
        for i, article in enumerate(all_articles, 1):
            print(f"[{i}/{len(all_articles)}] 상세 내용 수집 중...")
            detail = self.crawl_detail_page(article['url'])
            if detail:
                detailed_articles.append(detail)

        self.articles = detailed_articles
        print(f"\n크롤링 완료: {len(detailed_articles)}개 상담글 수집")

        return detailed_articles

    def save_to_json(self, output_path: str = "data/nodong_articles.json"):
        """
        수집된 데이터를 JSON 파일로 저장

        Args:
            output_path: 출력 파일 경로
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.articles, f, ensure_ascii=False, indent=2)

        print(f"데이터 저장 완료: {output_path}")

    def load_from_json(self, input_path: str = "data/nodong_articles.json"):
        """
        JSON 파일에서 데이터 로드

        Args:
            input_path: 입력 파일 경로
        """
        input_file = Path(input_path)
        if input_file.exists():
            with open(input_file, 'r', encoding='utf-8') as f:
                self.articles = json.load(f)
            print(f"데이터 로드 완료: {len(self.articles)}개 상담글")
        else:
            print(f"파일이 존재하지 않습니다: {input_path}")


def main():
    """크롤러 실행"""
    crawler = NodongCrawler()

    # 크롤링 실행
    articles = crawler.crawl_all(max_pages=2)

    # JSON으로 저장
    crawler.save_to_json()

    print(f"\n수집된 상담글 예시:")
    if articles:
        print(json.dumps(articles[0], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
