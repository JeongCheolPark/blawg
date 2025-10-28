"""
노동OK 웹사이트 구조 분석 스크립트

실제 페이지를 방문하여 HTML 구조를 분석하고
크롤러 설정에 필요한 셀렉터 정보를 출력합니다.
"""

import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def analyze_page_structure(url: str):
    """페이지 구조 분석"""

    print(f"페이지 분석 중: {url}")
    print("=" * 80)

    # Selenium 설정 (봇 탐지 우회)
    chrome_options = Options()

    # Headless 모드 (새 버전)
    chrome_options.add_argument('--headless=new')

    # 기본 설정
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')

    # 실제 브라우저처럼 보이기
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--start-maximized')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # 실제 User-Agent
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36')

    # 언어 설정
    chrome_options.add_argument('--lang=ko-KR')
    chrome_options.add_argument('--accept-lang=ko-KR,ko;q=0.9')

    # 추가 설정
    prefs = {
        "profile.default_content_setting_values.notifications": 2,
    }
    chrome_options.add_experimental_option("prefs", prefs)

    try:
        driver = webdriver.Chrome(options=chrome_options)

        # WebDriver 속성 숨기기 (봇 탐지 우회)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
        })

        print("브라우저 시작 완료, 페이지 로딩 중...")
        driver.get(url)

        # 페이지 로딩 대기
        time.sleep(3)

        # 페이지 소스 가져오기
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')

        print("\n1. 페이지 제목:")
        print(f"   {soup.title.string if soup.title else 'N/A'}")

        # 링크 분석
        print("\n2. 상담글로 보이는 링크들 (상위 10개):")
        print("-" * 80)

        links = soup.find_all('a', href=True)
        qna_links = [link for link in links if 'qna' in link.get('href', '').lower() or
                     'question' in link.get('href', '').lower() or
                     'view' in link.get('href', '').lower()]

        for i, link in enumerate(qna_links[:10], 1):
            href = link.get('href')
            text = link.get_text(strip=True)[:50]
            classes = ' '.join(link.get('class', []))
            parent_classes = ' '.join(link.parent.get('class', [])) if link.parent else ''

            print(f"\n   [{i}] 링크 텍스트: {text}")
            print(f"       URL: {href}")
            print(f"       클래스: {classes if classes else '(없음)'}")
            print(f"       부모 클래스: {parent_classes if parent_classes else '(없음)'}")

        # 리스트 구조 분석
        print("\n3. 리스트 구조 분석:")
        print("-" * 80)

        # ul/ol 태그 찾기
        lists = soup.find_all(['ul', 'ol'])
        for i, lst in enumerate(lists[:5], 1):
            classes = ' '.join(lst.get('class', []))
            items = lst.find_all('li')
            print(f"\n   [{i}] {lst.name} (클래스: {classes if classes else '(없음)'})")
            print(f"       항목 수: {len(items)}")
            if items:
                first_item_classes = ' '.join(items[0].get('class', []))
                print(f"       첫 항목 클래스: {first_item_classes if first_item_classes else '(없음)'}")

        # div 기반 리스트 찾기
        print("\n4. DIV 기반 리스트 구조:")
        print("-" * 80)

        common_list_classes = ['list', 'items', 'posts', 'articles', 'qna-list', 'board']
        for class_name in common_list_classes:
            divs = soup.find_all('div', class_=lambda x: x and class_name in str(x).lower())
            if divs:
                print(f"\n   '{class_name}' 관련 DIV 발견: {len(divs)}개")
                for div in divs[:2]:
                    classes = ' '.join(div.get('class', []))
                    print(f"   - 클래스: {classes}")

        # 페이지네이션 분석
        print("\n5. 페이지네이션 구조:")
        print("-" * 80)

        pagination_keywords = ['pagination', 'paging', 'page', 'next', 'prev']
        for keyword in pagination_keywords:
            elements = soup.find_all(class_=lambda x: x and keyword in str(x).lower())
            if elements:
                print(f"\n   '{keyword}' 관련 요소 발견: {len(elements)}개")
                for elem in elements[:2]:
                    classes = ' '.join(elem.get('class', []))
                    print(f"   - 태그: {elem.name}, 클래스: {classes}")

        # 날짜 필드 찾기
        print("\n6. 날짜 필드:")
        print("-" * 80)

        date_keywords = ['date', 'time', 'created', 'posted']
        for keyword in date_keywords:
            elements = soup.find_all(class_=lambda x: x and keyword in str(x).lower())
            if elements:
                print(f"\n   '{keyword}' 관련 요소: {len(elements)}개")
                for elem in elements[:2]:
                    classes = ' '.join(elem.get('class', []))
                    text = elem.get_text(strip=True)[:30]
                    print(f"   - 클래스: {classes}, 텍스트: {text}")

        # HTML 구조 샘플 저장
        print("\n7. HTML 구조 샘플:")
        print("-" * 80)

        body = soup.find('body')
        if body:
            # body의 직접 자식 중 주요 컨테이너 찾기
            main_containers = body.find_all(['main', 'div', 'section'], recursive=False)
            for container in main_containers[:3]:
                classes = ' '.join(container.get('class', []))
                print(f"\n   <{container.name} class='{classes}'>")

                # 하위 주요 요소 출력
                children = container.find_all(['div', 'ul', 'section'], recursive=False)
                for child in children[:3]:
                    child_classes = ' '.join(child.get('class', []))
                    print(f"     <{child.name} class='{child_classes}'>")

        # 전체 HTML을 파일로 저장
        with open('data/page_structure.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())

        print("\n\n전체 HTML 구조가 'data/page_structure.html'에 저장되었습니다.")
        print("이 파일을 열어서 실제 구조를 확인하세요.")

        driver.quit()

    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()


def main():
    """메인 실행"""
    url = "https://www.nodong.kr/qna"

    print("노동OK 웹사이트 구조 분석")
    print("=" * 80)

    analyze_page_structure(url)

    print("\n" + "=" * 80)
    print("분석 완료!")
    print("=" * 80)
    print("\n다음 단계:")
    print("1. 위 출력 결과를 확인하세요")
    print("2. data/page_structure.html 파일을 열어서 전체 구조를 확인하세요")
    print("3. 적절한 CSS 셀렉터를 찾아서 config/crawler_config.yaml을 업데이트하세요")


if __name__ == '__main__':
    main()
