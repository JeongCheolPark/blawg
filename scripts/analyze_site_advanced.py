"""
노동OK 웹사이트 구조 분석 스크립트 (고급 버전)

봇 탐지 우회를 위한 고급 설정:
- 실제 브라우저 헤더 사용
- 세션 유지
- 쿠키 처리
- Referer 설정
"""

import time
import requests
from bs4 import BeautifulSoup
from pathlib import Path


def analyze_page_structure(url: str):
    """페이지 구조 분석 (고급 requests 사용)"""

    print(f"페이지 분석 중: {url}")
    print("=" * 80)

    try:
        # 세션 생성 (쿠키 유지)
        session = requests.Session()

        # 실제 브라우저처럼 보이는 헤더
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
        }

        # 먼저 메인 페이지에 접속 (쿠키 획득)
        print("1단계: 메인 페이지 접속 중...")
        main_url = 'https://www.nodong.kr'
        response = session.get(main_url, headers=headers, timeout=10, allow_redirects=True)
        print(f"   메인 페이지 상태 코드: {response.status_code}")

        time.sleep(2)  # 자연스러운 대기

        # QnA 페이지 접속
        print("\n2단계: QnA 페이지 접속 중...")
        headers['Referer'] = main_url  # Referer 추가
        response = session.get(url, headers=headers, timeout=10, allow_redirects=True)

        print(f"   QnA 페이지 상태 코드: {response.status_code}")
        print(f"   응답 크기: {len(response.content)} bytes")

        if response.status_code != 200:
            print(f"   오류: {response.status_code}")
            print(f"   응답 내용 (일부): {response.text[:500]}")
            return

        html = response.text
        soup = BeautifulSoup(html, 'html.parser')

        print("\n3. 페이지 제목:")
        print(f"   {soup.title.string if soup.title else 'N/A'}")

        # 모든 링크 분석
        print("\n4. 전체 링크 분석:")
        print("-" * 80)

        all_links = soup.find_all('a', href=True)
        print(f"   총 링크 수: {len(all_links)}")

        # QnA 관련 링크 필터링
        qna_links = []
        for link in all_links:
            href = link.get('href', '')
            # 다양한 패턴 체크
            if any(keyword in href.lower() for keyword in ['qna', 'view', 'detail', 'question', 'board', '/q/', '/post']):
                qna_links.append(link)

        print(f"   QnA 관련 링크: {len(qna_links)}개")

        # 상위 20개 링크 상세 정보
        print("\n5. QnA 링크 상세 정보 (상위 20개):")
        print("-" * 80)

        for i, link in enumerate(qna_links[:20], 1):
            href = link.get('href')
            text = link.get_text(strip=True)[:100]
            classes = ' '.join(link.get('class', []))

            print(f"\n   [{i}] {text}")
            print(f"       URL: {href}")
            if classes:
                print(f"       클래스: {classes}")

            # 부모 요소 정보
            if link.parent:
                parent_tag = link.parent.name
                parent_classes = ' '.join(link.parent.get('class', []))
                print(f"       부모: <{parent_tag}> {parent_classes if parent_classes else ''}")

        # 리스트 구조 찾기
        print("\n\n6. 리스트 구조 (ul/ol):")
        print("-" * 80)

        lists = soup.find_all(['ul', 'ol'])
        print(f"   총 {len(lists)}개 리스트 발견")

        for i, lst in enumerate(lists[:10], 1):
            classes = ' '.join(lst.get('class', []))
            items = lst.find_all('li', recursive=False)

            print(f"\n   [{i}] <{lst.name}> (클래스: {classes if classes else '없음'})")
            print(f"       직계 자식 <li> 수: {len(items)}")

            if items and len(items) > 0:
                # 첫 항목 분석
                first_item = items[0]
                first_classes = ' '.join(first_item.get('class', []))
                first_text = first_item.get_text(strip=True)[:60]
                first_links = first_item.find_all('a')

                print(f"       첫 항목 클래스: {first_classes if first_classes else '없음'}")
                print(f"       첫 항목 텍스트: {first_text}")
                print(f"       첫 항목 링크 수: {len(first_links)}")

        # DIV 기반 컨테이너
        print("\n\n7. DIV 컨테이너:")
        print("-" * 80)

        keywords = ['list', 'item', 'post', 'article', 'qna', 'board', 'content', 'card']
        for keyword in keywords:
            divs = soup.find_all('div', class_=lambda x: x and keyword in str(x).lower())
            if divs:
                print(f"\n   '{keyword}' 포함 DIV: {len(divs)}개")
                for div in divs[:3]:
                    classes = ' '.join(div.get('class', []))
                    links = div.find_all('a', href=True)
                    print(f"   - {classes}")
                    print(f"     링크 {len(links)}개")

        # 페이지네이션
        print("\n\n8. 페이지네이션:")
        print("-" * 80)

        pag_keywords = ['pag', 'page', 'next', 'prev', 'more']
        for keyword in pag_keywords:
            elements = soup.find_all(class_=lambda x: x and keyword in str(x).lower())
            if elements:
                print(f"\n   '{keyword}' 관련: {len(elements)}개")
                for elem in elements[:3]:
                    classes = ' '.join(elem.get('class', []))
                    links = elem.find_all('a', href=True)
                    print(f"   - <{elem.name}> {classes}")
                    if links:
                        print(f"     링크 예시: {links[0].get('href')}")

        # 날짜/시간
        print("\n\n9. 날짜/시간 필드:")
        print("-" * 80)

        date_elements = soup.find_all(['time']) + soup.find_all(class_=lambda x: x and any(
            kw in str(x).lower() for kw in ['date', 'time', 'created', 'posted', 'reg']))

        if date_elements:
            print(f"   날짜 관련 요소: {len(date_elements)}개")
            for elem in date_elements[:5]:
                tag = elem.name
                classes = ' '.join(elem.get('class', []))
                text = elem.get_text(strip=True)[:50]
                print(f"   - <{tag}> {classes}: {text}")

        # Main 컨텐츠 영역
        print("\n\n10. Main 컨텐츠 영역:")
        print("-" * 80)

        main_elements = soup.find_all(['main', 'article', 'section'])
        for i, elem in enumerate(main_elements[:5], 1):
            classes = ' '.join(elem.get('class', []))
            print(f"   [{i}] <{elem.name}> {classes if classes else '(클래스 없음)'}")

        # HTML 저장
        Path('data').mkdir(exist_ok=True)
        html_path = 'data/page_structure.html'
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(soup.prettify())

        print("\n\n" + "=" * 80)
        print(f"✓ HTML 구조 저장 완료: {html_path}")
        print("=" * 80)

        # 추천 셀렉터 생성
        print("\n\n11. 추천 CSS 셀렉터:")
        print("-" * 80)

        if qna_links:
            # 가장 많이 사용된 클래스 찾기
            link_classes = []
            for link in qna_links[:10]:
                classes = link.get('class', [])
                link_classes.extend(classes)

            if link_classes:
                from collections import Counter
                common_classes = Counter(link_classes).most_common(3)
                print("\n   상담글 링크 추천 셀렉터:")
                for cls, count in common_classes:
                    print(f"   - a.{cls} (출현 {count}회)")

        print("\n   페이지 URL 패턴 확인 필요:")
        print("   - https://www.nodong.kr/qna?page=N")
        print("   - https://www.nodong.kr/qna/page/N")
        print("   실제 페이지네이션 링크를 확인하세요.")

    except requests.exceptions.RequestException as e:
        print(f"\n오류 발생: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n예상치 못한 오류: {e}")
        import traceback
        traceback.print_exc()


def main():
    """메인 실행"""
    url = "https://www.nodong.kr/qna"

    print("=" * 80)
    print("노동OK 웹사이트 구조 분석 (고급 버전)")
    print("=" * 80)
    print()

    analyze_page_structure(url)

    print("\n\n다음 단계:")
    print("1. data/page_structure.html 파일을 브라우저로 열어 확인")
    print("2. 위 추천 셀렉터를 참고하여 config/crawler_config.yaml 수정")
    print("3. python main.py --mode crawl --max-pages 1 으로 테스트")


if __name__ == '__main__':
    main()
