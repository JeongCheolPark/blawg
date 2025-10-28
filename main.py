"""
변호사 블로그 자동화 시스템 - 메인 실행 스크립트

전체 파이프라인:
1. 노동OK 웹사이트 크롤링
2. AI 분석 (쟁점, 법리, 해결방안)
3. 블로그 콘텐츠 생성
4. 발행 준비
"""

import argparse
import json
from pathlib import Path

from src.crawler.nodong_crawler import NodongCrawler
from src.analyzer.case_analyzer import CaseAnalyzer
from src.generator.blog_generator import BlogGenerator
from src.publisher.naver_publisher import NaverPublisher


def run_full_pipeline(max_pages: int = 2, max_analyze: int = 5, min_quality: int = 7):
    """
    전체 파이프라인 실행

    Args:
        max_pages: 크롤링할 최대 페이지 수
        max_analyze: 분석할 최대 상담글 수
        min_quality: 최소 품질 점수
    """
    print("=" * 60)
    print("변호사 블로그 자동화 시스템")
    print("=" * 60)

    # 1. 크롤링
    print("\n[1/4] 노동OK 웹사이트 크롤링 시작...")
    print("=" * 60)

    crawler = NodongCrawler()
    articles = crawler.crawl_all(max_pages=max_pages)

    if not articles:
        print("크롤링된 상담글이 없습니다. 크롤러 설정을 확인하세요.")
        return

    crawler.save_to_json()
    print(f"\n✓ 크롤링 완료: {len(articles)}개 상담글")

    # 2. AI 분석
    print("\n[2/4] AI 분석 시작...")
    print("=" * 60)

    analyzer = CaseAnalyzer()
    analyzed = analyzer.analyze_batch(articles, limit=max_analyze)

    if not analyzed:
        print("분석된 사례가 없습니다.")
        return

    # 고품질 사례 필터링
    quality_cases = analyzer.filter_quality_cases(min_score=min_quality)
    analyzer.analyzed_cases = quality_cases  # 고품질 사례만 저장
    analyzer.save_to_json()

    print(f"\n✓ 분석 완료: {len(analyzed)}개 중 {len(quality_cases)}개 고품질 사례 선별")

    # 3. 블로그 생성
    print("\n[3/4] 블로그 콘텐츠 생성 시작...")
    print("=" * 60)

    generator = BlogGenerator()
    posts = generator.generate_batch(quality_cases)

    generator.save_to_json()
    generator.save_html_files()
    generator.save_text_files()

    print(f"\n✓ 생성 완료: {len(posts)}개 블로그 글")

    # 4. 발행 준비
    print("\n[4/4] 발행 준비...")
    print("=" * 60)

    publisher = NaverPublisher()
    publisher.export_for_manual_publish(posts)

    print("\n" + "=" * 60)
    print("전체 파이프라인 완료!")
    print("=" * 60)
    print(f"\n생성된 파일:")
    print(f"- 크롤링 데이터: data/nodong_articles.json")
    print(f"- 분석 결과: data/analyzed_cases.json")
    print(f"- 블로그 글: data/blog_posts.json")
    print(f"- HTML 파일: data/blog_html/")
    print(f"- 텍스트 파일: data/blog_text/")
    print(f"- 발행 준비: data/ready_to_publish/")


def run_crawler_only(max_pages: int = 2):
    """크롤링만 실행"""
    print("노동OK 크롤링 시작...")
    crawler = NodongCrawler()
    articles = crawler.crawl_all(max_pages=max_pages)
    crawler.save_to_json()
    print(f"크롤링 완료: {len(articles)}개")


def run_analyzer_only(limit: int = None):
    """분석만 실행"""
    input_file = Path("data/nodong_articles.json")

    if not input_file.exists():
        print("크롤링된 데이터가 없습니다. 먼저 크롤러를 실행하세요.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        articles = json.load(f)

    print(f"분석 시작: {len(articles)}개 상담글")
    analyzer = CaseAnalyzer()
    analyzed = analyzer.analyze_batch(articles, limit=limit)
    quality_cases = analyzer.filter_quality_cases()
    analyzer.analyzed_cases = quality_cases
    analyzer.save_to_json()
    print(f"분석 완료: {len(quality_cases)}개 고품질 사례")


def run_generator_only():
    """생성만 실행"""
    input_file = Path("data/analyzed_cases.json")

    if not input_file.exists():
        print("분석된 데이터가 없습니다. 먼저 분석기를 실행하세요.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        analyses = json.load(f)

    print(f"블로그 생성 시작: {len(analyses)}개 사례")
    generator = BlogGenerator()
    posts = generator.generate_batch(analyses)
    generator.save_to_json()
    generator.save_html_files()
    generator.save_text_files()
    print(f"생성 완료: {len(posts)}개 블로그 글")


def run_publisher_only():
    """발행만 실행"""
    input_file = Path("data/blog_posts.json")

    if not input_file.exists():
        print("생성된 블로그 글이 없습니다. 먼저 생성기를 실행하세요.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        posts = json.load(f)

    publisher = NaverPublisher()
    publisher.export_for_manual_publish(posts)


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(description='변호사 블로그 자동화 시스템')

    parser.add_argument('--mode', type=str, default='full',
                        choices=['full', 'crawl', 'analyze', 'generate', 'publish'],
                        help='실행 모드 (기본값: full)')

    parser.add_argument('--max-pages', type=int, default=2,
                        help='크롤링할 최대 페이지 수 (기본값: 2)')

    parser.add_argument('--max-analyze', type=int, default=5,
                        help='분석할 최대 상담글 수 (기본값: 5)')

    parser.add_argument('--min-quality', type=int, default=7,
                        help='최소 품질 점수 (기본값: 7)')

    args = parser.parse_args()

    if args.mode == 'full':
        run_full_pipeline(
            max_pages=args.max_pages,
            max_analyze=args.max_analyze,
            min_quality=args.min_quality
        )
    elif args.mode == 'crawl':
        run_crawler_only(max_pages=args.max_pages)
    elif args.mode == 'analyze':
        run_analyzer_only(limit=args.max_analyze)
    elif args.mode == 'generate':
        run_generator_only()
    elif args.mode == 'publish':
        run_publisher_only()


if __name__ == '__main__':
    main()
