# 노동OK 페이지 구조 분석 방법

여러분의 로컬 컴퓨터에서 실행하세요.

## 1. 필요한 패키지 설치

```bash
pip install -r requirements.txt
```

## 2. Chrome 설치 확인

Chrome 브라우저가 설치되어 있어야 합니다.

## 3. 분석 스크립트 실행

```bash
python scripts/analyze_site_structure.py
```

## 4. 결과 확인

- 터미널에 페이지 구조 정보가 출력됩니다
- `data/page_structure.html` 파일이 생성됩니다
- 이 파일을 브라우저로 열어서 HTML 구조를 확인하세요

## 5. 크롤러 설정 업데이트

`config/crawler_config.yaml` 파일을 열고 실제 CSS 셀렉터로 수정:

### 예시: 상담글 링크 찾기

`data/page_structure.html` 파일을 열어서:

1. **상담글 제목이 있는 링크를 찾기**
   - 브라우저 개발자 도구(F12)로 확인
   - 예: `<a href="/qna/view/123" class="qna-title">상담 제목</a>`
   - 셀렉터: `a.qna-title` 또는 `a[href*='/qna/view']`

2. **목록 컨테이너 찾기**
   - 상담글들이 담긴 부모 요소
   - 예: `<div class="qna-list">`
   - 셀렉터: `.qna-list a`

3. **페이지네이션 찾기**
   - 다음 페이지 링크
   - 예: `<a href="/qna?page=2">2</a>`
   - URL 패턴 확인

### 설정 파일 업데이트 예시

```yaml
nodong:
  base_url: "https://www.nodong.kr/qna"

  list_page:
    url_pattern: "https://www.nodong.kr/qna?page={page}"
    selectors:
      article_links: "a.qna-title"  # 실제 클래스명으로 교체
      title: ".title"
      preview: ".content"
      date: ".date"

  detail_page:
    selectors:
      title: "h1.page-title"
      content: ".qna-content"
      date: ".created-at"
      category: ".category"
```

## 6. 테스트 크롤링

설정을 수정한 후 테스트:

```bash
python main.py --mode crawl --max-pages 1
```

1페이지만 크롤링해서 결과를 확인하세요.

---

## 방법 2: 수동으로 페이지 구조 확인

Chrome 개발자 도구를 사용:

1. https://www.nodong.kr/qna 방문
2. F12 (개발자 도구)
3. Elements 탭에서 HTML 구조 확인
4. 상담글 링크를 클릭하여 선택
5. 오른쪽 클릭 → Copy → Copy selector
6. 복사한 셀렉터를 `config/crawler_config.yaml`에 입력

---

## 문제 해결

### 403 Forbidden 오류

웹사이트가 봇을 차단하는 경우:

1. `use_selenium: true` 설정 (이미 설정됨)
2. `delay_seconds` 늘리기 (예: 3-5초)
3. User-Agent 변경 (크롤러 코드에서)

### 요소를 찾을 수 없음

- CSS 셀렉터가 틀렸을 가능성
- 개발자 도구로 정확한 셀렉터 확인
- 브라우저의 "Copy selector" 기능 사용
