"""
상담 사례 AI 분석기
Claude API를 사용하여 상담 내용을 분석하고 블로그 콘텐츠로 변환
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional
from anthropic import Anthropic
from dotenv import load_dotenv


class CaseAnalyzer:
    """상담 사례 분석 및 블로그 콘텐츠 생성"""

    def __init__(self):
        """초기화"""
        load_dotenv()
        api_key = os.getenv('ANTHROPIC_API_KEY')

        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

        self.client = Anthropic(api_key=api_key)
        self.analyzed_cases = []

    def analyze_case(self, article: Dict) -> Optional[Dict]:
        """
        상담 사례 분석

        Args:
            article: 상담글 데이터

        Returns:
            분석 결과 (쟁점, 관련 법리, 해결방안)
        """
        title = article.get('title', '')
        content = article.get('content', '')

        if not content:
            print(f"내용이 없는 상담글: {title}")
            return None

        prompt = f"""
당신은 노동법 전문 변호사입니다. 다음 노동 상담 사례를 분석하여 변호사 블로그 글로 작성해주세요.

## 상담 내용
제목: {title}
내용:
{content}

## 요구사항
다음 형식으로 JSON 응답을 제공해주세요:

{{
  "title": "블로그 글 제목 (SEO 최적화, 30-50자)",
  "summary": "상담 사례 요약 (2-3줄, 핵심만 간단히)",
  "issues": [
    "핵심 쟁점 1",
    "핵심 쟁점 2"
  ],
  "legal_basis": [
    {{
      "law": "관련 법령명 (예: 근로기준법 제26조)",
      "content": "법조문 내용 요약",
      "application": "이 사례에 어떻게 적용되는지"
    }}
  ],
  "solution": {{
    "immediate_action": "즉시 취해야 할 조치",
    "procedure": [
      "1단계: ...",
      "2단계: ...",
      "3단계: ..."
    ],
    "tips": "변호사로서의 조언 및 주의사항"
  }},
  "conclusion": "마무리 멘트 (전문가로서의 조언)"
}}

**중요**:
- 실제 상담 사례처럼 작성하되, 개인정보는 익명화
- 법리는 정확하고 구체적으로
- 해결방안은 실용적이고 실행 가능하게
- 블로그 독자(일반인)가 이해하기 쉽게 작성
"""

        try:
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # 응답에서 JSON 추출
            response_text = message.content[0].text

            # JSON 블록 추출 (```json ... ``` 형식 처리)
            if '```json' in response_text:
                json_start = response_text.find('```json') + 7
                json_end = response_text.find('```', json_start)
                json_text = response_text[json_start:json_end].strip()
            elif '```' in response_text:
                json_start = response_text.find('```') + 3
                json_end = response_text.find('```', json_start)
                json_text = response_text[json_start:json_end].strip()
            else:
                json_text = response_text.strip()

            analysis = json.loads(json_text)

            # 원본 정보 추가
            analysis['original_article'] = {
                'title': title,
                'url': article.get('url', ''),
                'date': article.get('date', ''),
                'category': article.get('category', '')
            }

            print(f"분석 완료: {analysis['title']}")
            return analysis

        except Exception as e:
            print(f"분석 중 오류 발생: {e}")
            print(f"응답: {response_text if 'response_text' in locals() else 'N/A'}")
            return None

    def analyze_batch(self, articles: List[Dict], limit: Optional[int] = None) -> List[Dict]:
        """
        여러 상담 사례를 일괄 분석

        Args:
            articles: 상담글 리스트
            limit: 분석할 최대 개수 (None이면 전체)

        Returns:
            분석 결과 리스트
        """
        if limit:
            articles = articles[:limit]

        print(f"{len(articles)}개 상담글 분석 시작...")

        analyzed = []
        for i, article in enumerate(articles, 1):
            print(f"\n[{i}/{len(articles)}] 분석 중...")
            result = self.analyze_case(article)
            if result:
                analyzed.append(result)

        self.analyzed_cases = analyzed
        print(f"\n분석 완료: {len(analyzed)}개 사례")

        return analyzed

    def filter_quality_cases(self, min_score: int = 7) -> List[Dict]:
        """
        고품질 사례 필터링

        Args:
            min_score: 최소 품질 점수 (1-10)

        Returns:
            필터링된 사례 리스트
        """
        # 품질 평가 기준:
        # - 쟁점이 명확한가?
        # - 법리가 구체적인가?
        # - 해결방안이 실용적인가?

        filtered = []
        for case in self.analyzed_cases:
            score = 0

            # 쟁점 점수 (최대 3점)
            if len(case.get('issues', [])) >= 2:
                score += 3
            elif len(case.get('issues', [])) >= 1:
                score += 2

            # 법리 점수 (최대 4점)
            legal_basis = case.get('legal_basis', [])
            if len(legal_basis) >= 2:
                score += 4
            elif len(legal_basis) >= 1:
                score += 3

            # 해결방안 점수 (최대 3점)
            solution = case.get('solution', {})
            if solution.get('procedure') and len(solution['procedure']) >= 3:
                score += 3
            elif solution.get('procedure'):
                score += 2

            if score >= min_score:
                case['quality_score'] = score
                filtered.append(case)

        print(f"고품질 사례 필터링: {len(filtered)}/{len(self.analyzed_cases)}개 선택")
        return filtered

    def save_to_json(self, output_path: str = "data/analyzed_cases.json"):
        """
        분석 결과를 JSON으로 저장

        Args:
            output_path: 출력 파일 경로
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.analyzed_cases, f, ensure_ascii=False, indent=2)

        print(f"분석 결과 저장 완료: {output_path}")

    def load_from_json(self, input_path: str = "data/analyzed_cases.json"):
        """
        JSON에서 분석 결과 로드

        Args:
            input_path: 입력 파일 경로
        """
        input_file = Path(input_path)
        if input_file.exists():
            with open(input_file, 'r', encoding='utf-8') as f:
                self.analyzed_cases = json.load(f)
            print(f"분석 결과 로드 완료: {len(self.analyzed_cases)}개 사례")
        else:
            print(f"파일이 존재하지 않습니다: {input_path}")


def main():
    """분석기 실행"""
    # 크롤링된 데이터 로드
    input_file = Path("data/nodong_articles.json")

    if not input_file.exists():
        print("크롤링된 데이터가 없습니다. 먼저 크롤러를 실행하세요.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        articles = json.load(f)

    print(f"{len(articles)}개 상담글 로드 완료")

    # 분석 실행
    analyzer = CaseAnalyzer()
    analyzed = analyzer.analyze_batch(articles, limit=5)  # 테스트용으로 5개만

    # 고품질 사례 필터링
    quality_cases = analyzer.filter_quality_cases(min_score=7)

    # 저장
    analyzer.save_to_json()

    # 결과 출력
    if quality_cases:
        print("\n=== 고품질 사례 예시 ===")
        print(json.dumps(quality_cases[0], ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
