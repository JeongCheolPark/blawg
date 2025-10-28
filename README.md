# 변호사 블로그 자동화 시스템

노동OK 웹사이트의 상담글을 수집하여 변호사 블로그 콘텐츠로 자동 변환하는 시스템

## 기능

1. **크롤러**: 노동OK 웹사이트에서 상담글 수집
2. **AI 분석**: Claude API로 쟁점, 관련 법리, 해결방안 추출
3. **블로그 생성**: 네이버 블로그 형식으로 자동 생성
4. **발행 준비**: 수동 발행을 위한 파일 생성

## 설치

```bash
pip install -r requirements.txt
```

## 설정

### 1. API 키 설정

`.env` 파일을 생성하고 API 키를 설정하세요:

```bash
cp .env.example .env
```

`.env` 파일 편집:

```
ANTHROPIC_API_KEY=your_api_key_here
NAVER_BLOG_ID=your_blog_id
NAVER_CLIENT_ID=your_client_id
NAVER_CLIENT_SECRET=your_client_secret
```

### 2. 크롤러 설정 (중요!)

**먼저 페이지 구조를 분석하세요:**

```bash
# 노동OK 사이트 구조 분석
python scripts/analyze_site_structure.py
```

이 스크립트는:
- https://www.nodong.kr/qna 페이지를 방문하여 HTML 구조 분석
- 상담글 링크, 제목, 날짜 등의 CSS 셀렉터 출력
- 전체 HTML을 `data/page_structure.html`에 저장

**그 다음 크롤러 설정 파일을 수정하세요:**

1. `scripts/analyze_site_structure.py`의 출력 결과 확인
2. `data/page_structure.html` 파일을 브라우저로 열어서 HTML 구조 확인
3. `config/crawler_config.yaml` 파일에서 적절한 CSS 셀렉터로 수정

예시:
```yaml
selectors:
  article_links: "a[href*='qna']"  # 실제 구조에 맞게 수정
  title: ".title"
  date: ".date"
```

## 사용법

### 전체 파이프라인 실행

```bash
# 기본 실행 (2페이지 크롤링, 5개 분석)
python main.py

# 커스텀 설정
python main.py --max-pages 5 --max-analyze 10 --min-quality 8
```

### 개별 모듈 실행

```bash
# 1. 크롤링만
python main.py --mode crawl --max-pages 5

# 2. 분석만 (크롤링된 데이터 필요)
python main.py --mode analyze --max-analyze 10

# 3. 블로그 생성만 (분석된 데이터 필요)
python main.py --mode generate

# 4. 발행 준비만 (생성된 블로그 글 필요)
python main.py --mode publish
```

### 개별 스크립트 실행

```bash
# 페이지 구조 분석 (크롤링 전 필수!)
python scripts/analyze_site_structure.py

# 상담글 크롤링
python -m src.crawler.nodong_crawler

# AI 분석
python -m src.analyzer.case_analyzer

# 블로그 생성
python -m src.generator.blog_generator

# 발행 준비
python -m src.publisher.naver_publisher
```

## 프로젝트 구조

```
blawg/
├── src/
│   ├── crawler/           # 웹 크롤러
│   │   └── nodong_crawler.py
│   ├── analyzer/          # AI 분석 엔진
│   │   └── case_analyzer.py
│   ├── generator/         # 블로그 생성기
│   │   └── blog_generator.py
│   └── publisher/         # 네이버 블로그 발행
│       └── naver_publisher.py
├── data/                  # 수집 및 생성된 데이터
│   ├── nodong_articles.json       # 크롤링된 상담글
│   ├── analyzed_cases.json        # AI 분석 결과
│   ├── blog_posts.json            # 생성된 블로그 글
│   ├── blog_html/                 # HTML 파일
│   ├── blog_text/                 # 텍스트 파일
│   └── ready_to_publish/          # 발행 준비 파일
├── config/                # 설정 파일
│   └── crawler_config.yaml
├── main.py                # 메인 실행 스크립트
├── requirements.txt
└── README.md
```

## 워크플로우

```
1. 크롤링
   └─> data/nodong_articles.json

2. AI 분석
   └─> data/analyzed_cases.json

3. 블로그 생성
   ├─> data/blog_posts.json
   ├─> data/blog_html/*.html
   └─> data/blog_text/*.txt

4. 발행 준비
   └─> data/ready_to_publish/*.txt
```

## 중요 사항

### 크롤러 설정

크롤러를 실제로 사용하기 전에 반드시 다음을 수행하세요:

1. 노동OK 웹사이트를 직접 방문하여 구조 확인
2. `config/crawler_config.yaml` 파일에서 CSS 셀렉터 업데이트
3. 작은 페이지 수로 테스트 실행
4. 웹사이트 이용 약관 및 robots.txt 확인

### 봇 탐지 우회 (Anti-Bot Detection)

이 시스템은 Selenium을 사용하여 실제 브라우저처럼 동작합니다:

**적용된 기술:**
- `--disable-blink-features=AutomationControlled`: 자동화 플래그 제거
- `navigator.webdriver` 속성 숨기기
- 실제 Chrome User-Agent 사용
- CDP(Chrome DevTools Protocol)로 User-Agent 오버라이드
- 실제 브라우저 창 크기 설정
- 자동화 확장 기능 비활성화

**주의사항:**
- 크롤링은 웹사이트 이용 약관을 준수해야 합니다
- `delay_seconds` 설정으로 서버 부담을 줄이세요 (권장: 2-3초)
- 과도한 크롤링은 IP 차단의 원인이 될 수 있습니다
- 개인적인 용도로만 사용하세요

### API 사용량

Claude API 사용량에 주의하세요:
- 상담글 1개당 약 1회의 API 호출
- `--max-analyze` 옵션으로 분석 개수 제한 가능
- 품질 필터링으로 고품질 사례만 선별

### 네이버 블로그 발행

현재 네이버 블로그는 자동 발행 API를 제공하지 않으므로:
- `data/ready_to_publish/` 디렉토리의 파일을 수동으로 복사/붙여넣기
- 또는 다른 블로그 플랫폼 고려 (티스토리 등)

## 예시 출력

### 블로그 글 구조

```
제목: [실제 사례] 퇴직금 미지급 시 대응 방법

📌 주요 쟁점
1. 퇴직금 지급 의무
2. 지급 기한 위반 시 대응

⚖️ 관련 법리
1. 근로자퇴직급여 보장법 제9조
   - 법조문: ...
   - 본 사례 적용: ...

💡 해결 방안
▶ 즉시 조치사항: ...
▶ 향후 진행 절차:
  1. 내용증명 발송
  2. 노동청 진정
  3. 소송 준비

✅ 마무리
...
```

## 라이선스

이 프로젝트는 개인적인 용도로 사용하세요.
크롤링 시 웹사이트 이용 약관을 준수하고, 생성된 콘텐츠의 저작권에 유의하세요.

## 문의

문제가 발생하거나 개선 제안이 있다면 이슈를 등록해주세요.
