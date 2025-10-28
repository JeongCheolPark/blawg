"""
네이버 블로그 발행기
생성된 블로그 글을 네이버 블로그에 발행
"""

import os
import json
from pathlib import Path
from typing import Dict, List
import requests
from dotenv import load_dotenv


class NaverPublisher:
    """네이버 블로그 발행"""

    def __init__(self):
        """초기화"""
        load_dotenv()

        self.client_id = os.getenv('NAVER_CLIENT_ID')
        self.client_secret = os.getenv('NAVER_CLIENT_SECRET')
        self.blog_id = os.getenv('NAVER_BLOG_ID')

        if not all([self.client_id, self.client_secret, self.blog_id]):
            print("경고: 네이버 API 인증 정보가 설정되지 않았습니다.")
            print(".env 파일에 다음 항목을 설정하세요:")
            print("- NAVER_CLIENT_ID")
            print("- NAVER_CLIENT_SECRET")
            print("- NAVER_BLOG_ID")

    def publish_post(self, post: Dict, draft_only: bool = True) -> bool:
        """
        블로그 글 발행

        Args:
            post: 블로그 포스트 데이터
            draft_only: True면 임시저장만 (기본값: True)

        Returns:
            성공 여부
        """
        # 네이버 블로그 API는 현재 공식적으로 포스팅 API를 제공하지 않습니다.
        # 실제 발행을 위해서는:
        # 1. 네이버 블로그 관리자 화면에서 수동 복사/붙여넣기
        # 2. 또는 Selenium을 사용한 자동화 (권장하지 않음)
        # 3. 또는 다른 블로그 플랫폼 (티스토리 등) 고려

        print(f"발행 준비: {post['title']}")
        print("현재 네이버 블로그 API는 자동 발행을 지원하지 않습니다.")
        print("생성된 텍스트 파일을 복사하여 네이버 블로그에 붙여넣으세요.")

        return False

    def export_for_manual_publish(self, posts: List[Dict], output_dir: str = "data/ready_to_publish"):
        """
        수동 발행을 위한 파일 생성

        Args:
            posts: 블로그 포스트 리스트
            output_dir: 출력 디렉토리
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for i, post in enumerate(posts, 1):
            # 제목을 파일명으로 사용 (특수문자 제거)
            safe_title = "".join(c for c in post['title'] if c.isalnum() or c in (' ', '_', '-'))[:50]
            filename = f"{i:02d}_{safe_title}.txt"
            filepath = output_path / filename

            # 발행용 텍스트 생성
            content = f"""제목: {post['title']}

태그: {', '.join(post.get('tags', []))}

카테고리: 노동법 상담

{"=" * 60}

{post['plain_text']}

{"=" * 60}

작성 메모:
- 원본 출처: {post['metadata'].get('original_url', 'N/A')}
- 품질 점수: {post['metadata'].get('quality_score', 0)}/10
- 생성일시: {post['metadata'].get('generated_at', '')}
"""

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

        print(f"\n발행 준비 완료: {output_dir}")
        print(f"{len(posts)}개 파일이 생성되었습니다.")
        print("\n다음 단계:")
        print("1. 생성된 텍스트 파일을 열어서 내용을 확인하세요")
        print("2. 네이버 블로그 관리자 화면에서 새 글 쓰기를 클릭하세요")
        print("3. 텍스트 파일의 내용을 복사하여 붙여넣으세요")
        print("4. 카테고리와 태그를 설정하고 발행하세요")


def main():
    """발행기 실행"""
    # 생성된 블로그 글 로드
    input_file = Path("data/blog_posts.json")

    if not input_file.exists():
        print("생성된 블로그 글이 없습니다. 먼저 블로그 생성기를 실행하세요.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        posts = json.load(f)

    print(f"{len(posts)}개 블로그 글 로드 완료")

    # 수동 발행용 파일 생성
    publisher = NaverPublisher()
    publisher.export_for_manual_publish(posts)


if __name__ == '__main__':
    main()
