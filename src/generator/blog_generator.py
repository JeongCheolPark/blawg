"""
블로그 콘텐츠 생성기
분석된 사례를 네이버 블로그 형식의 HTML로 변환
"""

import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime


class BlogGenerator:
    """블로그 콘텐츠 생성"""

    def __init__(self):
        """초기화"""
        self.blog_posts = []

    def generate_post(self, analysis: Dict) -> str:
        """
        분석 결과를 블로그 글로 변환

        Args:
            analysis: AI 분석 결과

        Returns:
            HTML 형식의 블로그 글
        """
        title = analysis.get('title', '')
        summary = analysis.get('summary', '')
        issues = analysis.get('issues', [])
        legal_basis = analysis.get('legal_basis', [])
        solution = analysis.get('solution', {})
        conclusion = analysis.get('conclusion', '')

        # HTML 생성
        html = f"""
<article class="blog-post">
    <h1>{title}</h1>

    <div class="intro">
        <p class="summary">{summary}</p>
        <p class="disclaimer">
            <em>※ 본 글은 실제 상담 사례를 바탕으로 작성되었으며, 개인정보는 익명화되었습니다.</em>
        </p>
    </div>

    <section class="issues">
        <h2>📌 주요 쟁점</h2>
        <ul>
"""

        for issue in issues:
            html += f"            <li>{issue}</li>\n"

        html += """        </ul>
    </section>

    <section class="legal-basis">
        <h2>⚖️ 관련 법리</h2>
"""

        for i, legal in enumerate(legal_basis, 1):
            html += f"""
        <div class="legal-item">
            <h3>{i}. {legal.get('law', '')}</h3>
            <div class="law-content">
                <p><strong>법조문:</strong> {legal.get('content', '')}</p>
            </div>
            <div class="application">
                <p><strong>본 사례 적용:</strong> {legal.get('application', '')}</p>
            </div>
        </div>
"""

        html += """    </section>

    <section class="solution">
        <h2>💡 해결 방안</h2>

        <div class="immediate-action">
            <h3>즉시 조치사항</h3>
"""

        html += f"            <p>{solution.get('immediate_action', '')}</p>\n"

        html += """        </div>

        <div class="procedure">
            <h3>향후 진행 절차</h3>
            <ol>
"""

        for step in solution.get('procedure', []):
            html += f"                <li>{step}</li>\n"

        html += """            </ol>
        </div>

        <div class="tips">
            <h3>변호사의 조언</h3>
"""

        html += f"            <p>{solution.get('tips', '')}</p>\n"

        html += """        </div>
    </section>

    <section class="conclusion">
        <h2>✅ 마무리</h2>
"""

        html += f"        <p>{conclusion}</p>\n"

        html += """
        <div class="contact-info">
            <p><strong>노동 문제로 고민이신가요?</strong></p>
            <p>유사한 사례로 어려움을 겪고 계신다면, 전문 변호사와 상담하시는 것을 권해드립니다.</p>
        </div>
    </section>

    <footer class="post-footer">
        <p class="tags">#노동법 #노동상담 #변호사상담</p>
    </footer>
</article>
"""

        return html

    def generate_plain_text(self, analysis: Dict) -> str:
        """
        분석 결과를 플레인 텍스트로 변환 (네이버 블로그 에디터용)

        Args:
            analysis: AI 분석 결과

        Returns:
            플레인 텍스트 블로그 글
        """
        title = analysis.get('title', '')
        summary = analysis.get('summary', '')
        issues = analysis.get('issues', [])
        legal_basis = analysis.get('legal_basis', [])
        solution = analysis.get('solution', {})
        conclusion = analysis.get('conclusion', '')

        text = f"{title}\n\n"
        text += "=" * 50 + "\n\n"

        text += f"{summary}\n\n"
        text += "※ 본 글은 실제 상담 사례를 바탕으로 작성되었으며, 개인정보는 익명화되었습니다.\n\n"

        text += "=" * 50 + "\n\n"
        text += "📌 주요 쟁점\n\n"
        for i, issue in enumerate(issues, 1):
            text += f"{i}. {issue}\n"
        text += "\n"

        text += "=" * 50 + "\n\n"
        text += "⚖️ 관련 법리\n\n"
        for i, legal in enumerate(legal_basis, 1):
            text += f"[{i}] {legal.get('law', '')}\n\n"
            text += f"법조문: {legal.get('content', '')}\n\n"
            text += f"본 사례 적용: {legal.get('application', '')}\n\n"

        text += "=" * 50 + "\n\n"
        text += "💡 해결 방안\n\n"

        text += "▶ 즉시 조치사항\n"
        text += f"{solution.get('immediate_action', '')}\n\n"

        text += "▶ 향후 진행 절차\n"
        for step in solution.get('procedure', []):
            text += f"  {step}\n"
        text += "\n"

        text += "▶ 변호사의 조언\n"
        text += f"{solution.get('tips', '')}\n\n"

        text += "=" * 50 + "\n\n"
        text += "✅ 마무리\n\n"
        text += f"{conclusion}\n\n"

        text += "노동 문제로 고민이신가요?\n"
        text += "유사한 사례로 어려움을 겪고 계신다면, 전문 변호사와 상담하시는 것을 권해드립니다.\n\n"

        text += "#노동법 #노동상담 #변호사상담\n"

        return text

    def generate_batch(self, analyses: List[Dict]) -> List[Dict]:
        """
        여러 분석 결과를 일괄 변환

        Args:
            analyses: 분석 결과 리스트

        Returns:
            블로그 포스트 리스트
        """
        posts = []

        for i, analysis in enumerate(analyses, 1):
            print(f"[{i}/{len(analyses)}] 블로그 글 생성 중...")

            post = {
                'title': analysis.get('title', ''),
                'html': self.generate_post(analysis),
                'plain_text': self.generate_plain_text(analysis),
                'metadata': {
                    'original_url': analysis.get('original_article', {}).get('url', ''),
                    'original_date': analysis.get('original_article', {}).get('date', ''),
                    'category': analysis.get('original_article', {}).get('category', ''),
                    'quality_score': analysis.get('quality_score', 0),
                    'generated_at': datetime.now().isoformat()
                },
                'tags': ['노동법', '노동상담', '변호사상담']
            }

            # 카테고리별 태그 추가
            category = analysis.get('original_article', {}).get('category', '')
            if '임금' in category or '임금' in analysis.get('title', ''):
                post['tags'].extend(['임금', '급여'])
            if '해고' in category or '해고' in analysis.get('title', ''):
                post['tags'].extend(['해고', '부당해고'])
            if '퇴직금' in category or '퇴직금' in analysis.get('title', ''):
                post['tags'].extend(['퇴직금', '퇴직'])
            if '휴가' in category or '연차' in analysis.get('title', ''):
                post['tags'].extend(['연차', '휴가'])

            posts.append(post)

        self.blog_posts = posts
        print(f"블로그 글 생성 완료: {len(posts)}개")

        return posts

    def save_to_json(self, output_path: str = "data/blog_posts.json"):
        """
        생성된 블로그 글을 JSON으로 저장

        Args:
            output_path: 출력 파일 경로
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.blog_posts, f, ensure_ascii=False, indent=2)

        print(f"블로그 글 저장 완료: {output_path}")

    def save_html_files(self, output_dir: str = "data/blog_html"):
        """
        각 블로그 글을 개별 HTML 파일로 저장

        Args:
            output_dir: 출력 디렉토리
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for i, post in enumerate(self.blog_posts, 1):
            filename = f"post_{i:03d}.html"
            filepath = output_path / filename

            # 완전한 HTML 문서 생성
            html_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{post['title']}</title>
    <style>
        body {{
            font-family: 'Malgun Gothic', sans-serif;
            line-height: 1.8;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            color: #333;
        }}
        h1 {{
            font-size: 28px;
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            font-size: 22px;
            color: #34495e;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 15px;
        }}
        h3 {{
            font-size: 18px;
            color: #555;
        }}
        .summary {{
            background: #f8f9fa;
            padding: 15px;
            border-left: 4px solid #3498db;
            font-size: 16px;
        }}
        .disclaimer {{
            color: #7f8c8d;
            font-size: 14px;
            font-style: italic;
        }}
        .legal-item {{
            background: #ecf0f1;
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
        }}
        .contact-info {{
            background: #e8f5e9;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
            border: 2px solid #4caf50;
        }}
        .tags {{
            color: #3498db;
            font-weight: bold;
        }}
    </style>
</head>
<body>
{post['html']}
</body>
</html>"""

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_doc)

        print(f"HTML 파일 저장 완료: {output_dir} ({len(self.blog_posts)}개)")

    def save_text_files(self, output_dir: str = "data/blog_text"):
        """
        각 블로그 글을 개별 텍스트 파일로 저장

        Args:
            output_dir: 출력 디렉토리
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for i, post in enumerate(self.blog_posts, 1):
            filename = f"post_{i:03d}.txt"
            filepath = output_path / filename

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(post['plain_text'])

        print(f"텍스트 파일 저장 완료: {output_dir} ({len(self.blog_posts)}개)")


def main():
    """블로그 생성기 실행"""
    # 분석된 데이터 로드
    input_file = Path("data/analyzed_cases.json")

    if not input_file.exists():
        print("분석된 데이터가 없습니다. 먼저 분석기를 실행하세요.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        analyses = json.load(f)

    print(f"{len(analyses)}개 분석 결과 로드 완료")

    # 블로그 글 생성
    generator = BlogGenerator()
    posts = generator.generate_batch(analyses)

    # 저장
    generator.save_to_json()
    generator.save_html_files()
    generator.save_text_files()

    # 결과 출력
    if posts:
        print("\n=== 생성된 블로그 글 예시 ===")
        print(posts[0]['plain_text'][:500])
        print("...(이하 생략)")


if __name__ == '__main__':
    main()
