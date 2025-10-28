"""
노동OK 웹사이트 구조 분석 스크립트 (Requests 버전)

Selenium 없이 requests만 사용하여 페이지 구조 분석
"""

import requests
from bs4 import BeautifulSoup
from pathlib import Path


def analyze_page_structure(url: str):
    """페이지 구조 분석 (requests 사용)"""

    print(f"페이지 분석 중: {url}")
    print("=" * 80)

    try:
        # requests로 페이지 가져오기
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        html = response.text
        soup = BeautifulSoup(html, 'html.parser')

        print("\n1. 페이지 제목:")
        print(f"   {soup.title.string if soup.title else 'N/A'}")

        # 링크 분석
        print("\n2. 상담글로 보이는 링크들 (상위 20개):")
        print("-" * 80)

        links = soup.find_all('a', href=True)
        qna_links = []

        for link in links:
            href = link.get('href', '')
            # qna, view, detail 등이 포함된 링크 찾기
            if any(keyword in href.lower() for keyword in ['qna', 'view', 'detail', 'question', 'board']):
                qna_links.append(link)

        for i, link in enumerate(qna_links[:20], 1):
            href = link.get('href')
            text = link.get_text(strip=True)[:80]
            classes = ' '.join(link.get('class', []))
            parent_classes = ' '.join(link.parent.get('class', [])) if link.parent else ''

            print(f"\n   [{i}] 텍스트: {text}")
            print(f"       URL: {href}")
            if classes:
                print(f"       클래스: {classes}")
            if parent_classes:
                print(f"       부모 클래스: {parent_classes}")

        # 리스트 구조 분석
        print("\n\n3. 리스트 구조 분석:")
        print("-" * 80)

        # ul/ol 태그 찾기
        lists = soup.find_all(['ul', 'ol'])
        for i, lst in enumerate(lists[:10], 1):
            classes = ' '.join(lst.get('class', []))
            items = lst.find_all('li')
            print(f"\n   [{i}] {lst.name} (클래스: {classes if classes else '(없음)'})")
            print(f"       항목 수: {len(items)}")
            if items:
                first_item_classes = ' '.join(items[0].get('class', []))
                print(f"       첫 항목 클래스: {first_item_classes if first_item_classes else '(없음)'}")
                # 첫 항목 내용 일부
                first_text = items[0].get_text(strip=True)[:50]
                print(f"       첫 항목 텍스트: {first_text}")

        # div 기반 리스트 찾기
        print("\n\n4. DIV 기반 리스트 구조:")
        print("-" * 80)

        common_list_classes = ['list', 'items', 'posts', 'articles', 'qna', 'board', 'content']
        for class_name in common_list_classes:
            divs = soup.find_all('div', class_=lambda x: x and class_name in str(x).lower())
            if divs:
                print(f"\n   '{class_name}' 관련 DIV: {len(divs)}개")
                for div in divs[:3]:
                    classes = ' '.join(div.get('class', []))
                    print(f"   - 클래스: {classes}")
                    # div 내 링크 수
                    links_in_div = div.find_all('a')
                    print(f"     링크 수: {len(links_in_div)}")

        # 페이지네이션 분석
        print("\n\n5. 페이지네이션 구조:")
        print("-" * 80)

        pagination_keywords = ['pagination', 'paging', 'page', 'next', 'prev']
        for keyword in pagination_keywords:
            elements = soup.find_all(class_=lambda x: x and keyword in str(x).lower())
            if elements:
                print(f"\n   '{keyword}' 관련 요소: {len(elements)}개")
                for elem in elements[:3]:
                    classes = ' '.join(elem.get('class', []))
                    print(f"   - 태그: {elem.name}, 클래스: {classes}")
                    # 내부 링크
                    links = elem.find_all('a', href=True)
                    if links:
                        print(f"     링크 예시: {links[0].get('href')}")

        # 날짜 필드 찾기
        print("\n\n6. 날짜 필드:")
        print("-" * 80)

        date_keywords = ['date', 'time', 'created', 'posted', 'reg']
        for keyword in date_keywords:
            elements = soup.find_all(class_=lambda x: x and keyword in str(x).lower())
            if elements:
                print(f"\n   '{keyword}' 관련 요소: {len(elements)}개")
                for elem in elements[:3]:
                    classes = ' '.join(elem.get('class', []))
                    text = elem.get_text(strip=True)[:50]
                    print(f"   - 클래스: {classes}, 텍스트: {text}")

        # article, section 태그 분석
        print("\n\n7. Article/Section 태그:")
        print("-" * 80)

        articles = soup.find_all(['article', 'section'])
        for i, article in enumerate(articles[:5], 1):
            classes = ' '.join(article.get('class', []))
            print(f"\n   [{i}] {article.name} (클래스: {classes if classes else '(없음)'})")
            # 내부 링크 수
            links = article.find_all('a')
            print(f"       링크 수: {len(links)}")

        # 전체 HTML을 파일로 저장
        Path('data').mkdir(exist_ok=True)
        with open('data/page_structure.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())

        print("\n\n" + "=" * 80)
        print("전체 HTML 구조가 'data/page_structure.html'에 저장되었습니다.")
        print("이 파일을 열어서 실제 구조를 확인하세요.")
        print("=" * 80)

    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()


def main():
    """메인 실행"""
    url = "https://www.nodong.kr/qna"

    print("노동OK 웹사이트 구조 분석 (Requests 버전)")
    print("=" * 80)

    analyze_page_structure(url)

    print("\n다음 단계:")
    print("1. 위 출력 결과를 확인하세요")
    print("2. data/page_structure.html 파일을 열어서 전체 구조를 확인하세요")
    print("3. 적절한 CSS 셀렉터를 찾아서 config/crawler_config.yaml을 업데이트하세요")


if __name__ == '__main__':
    main()
