# [advice from AI] 메인 실행 파일
"""
이커머스 상담 대화록 데이터셋 생성기 메인 진입점
- 대화형 CLI 모드 지원
- 배치 모드 지원
"""
import asyncio
import argparse
import logging
import sys
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_interactive_mode():
    """대화형 CLI 모드 실행"""
    from src.cli import InteractiveCLI
    cli = InteractiveCLI()
    await cli.run()


async def run_quick_test():
    """빠른 테스트 (연결 및 단일 생성)"""
    from src.ollama_client import get_ollama_client
    from src.domains import DomainRegistry
    from src.domains.ecommerce import EcommerceDomain  # 등록을 위해 import
    from src.generator_v2 import DomainConversationGenerator
    
    print("=" * 60)
    print("  빠른 테스트 모드")
    print("=" * 60)
    
    # Ollama 연결 테스트
    print("\n🔌 Ollama 서버 연결 테스트...")
    client = get_ollama_client()
    
    if not await client.health_check():
        print("✗ Ollama 서버 연결 실패")
        return False
    
    print("✓ Ollama 서버 연결 성공")
    
    # 도메인 목록
    domains = DomainRegistry.list_domains()
    print(f"\n📋 등록된 도메인: {len(domains)}개")
    for d in domains:
        print(f"   - {d['name']} ({d['id']})")
    
    # 단일 대화 생성 테스트
    print("\n🔄 단일 대화 생성 테스트...")
    
    domain = DomainRegistry.get("ecommerce")
    if not domain:
        print("✗ 도메인 로드 실패")
        return False
    
    generator = DomainConversationGenerator(domain=domain)
    
    test_date = datetime.now()
    start_time = test_date.replace(hour=10, minute=30, second=0)
    
    conversation = await generator.generate_single(
        date=test_date,
        start_time=start_time,
    )
    
    if conversation:
        print("✓ 단일 대화 생성 성공")
        print(f"   - ID: {conversation.conversation_id}")
        print(f"   - 카테고리: {conversation.category}")
        print(f"   - 고객유형: {conversation.customer.customer_type}")
        print(f"   - 발화수: {len(conversation.utterances)}")
        print(f"   - 상담시간: {conversation.duration_seconds}초")
        print("\n   샘플 발화:")
        for utt in conversation.utterances[:3]:
            text_preview = utt.text[:50] + "..." if len(utt.text) > 50 else utt.text
            print(f"     [{utt.speaker.value}] {text_preview}")
        return True
    else:
        print("✗ 대화 생성 실패")
        return False


async def run_batch_mode(
    domain_id: str,
    start_date: str,
    end_date: str,
    daily_count: int,
    special_issue: str = None,
    output_dir: str = None,
):
    """배치 모드 실행"""
    from src.domains import DomainRegistry
    # 도메인 등록을 위해 import
    from src.domains.ecommerce import EcommerceDomain
    from src.domains.finance import FinanceDomain
    from src.domains.telecom import TelecomDomain
    from src.domains.public_service import PublicServiceDomain
    from src.generator_v2 import generate_daily_conversations
    from src.ollama_client import get_ollama_client
    from datetime import timedelta
    
    print("=" * 60)
    print("  배치 생성 모드")
    print("=" * 60)
    
    # Ollama 연결 확인
    client = get_ollama_client()
    if not await client.health_check():
        print("✗ Ollama 서버 연결 실패")
        return
    
    # 도메인 로드
    domain = DomainRegistry.get(domain_id)
    if not domain:
        print(f"✗ 도메인 '{domain_id}' 없음")
        print(f"  사용 가능: {[d['id'] for d in DomainRegistry.list_domains()]}")
        return
    
    # 날짜 파싱
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        print("✗ 날짜 형식 오류 (YYYY-MM-DD)")
        return
    
    if end < start:
        print("✗ 종료일이 시작일보다 앞설 수 없음")
        return
    
    # 날짜 리스트
    dates = []
    current = start
    while current <= end:
        dates.append(current)
        current += timedelta(days=1)
    
    total = len(dates) * daily_count
    
    print(f"\n도메인: {domain.domain_name}")
    print(f"기간: {start_date} ~ {end_date} ({len(dates)}일)")
    print(f"일일 건수: {daily_count}")
    print(f"총 예상: {total:,}건")
    print(f"특별 이슈: {special_issue or '없음'}")
    print()
    
    total_generated = 0
    
    for i, date in enumerate(dates):
        print(f"[{i+1}/{len(dates)}] {date.strftime('%Y-%m-%d')} 생성 중...")
        
        try:
            result = await generate_daily_conversations(
                domain=domain,
                date=date,
                count=daily_count,
                special_issue=special_issue,
                output_dir=output_dir or "/app/data/output",
            )
            
            if result:
                total_generated += result['count']
                print(f"  ✓ {result['count']}건 → {result['file']}")
            else:
                print(f"  ⚠️ 실패")
                
        except Exception as e:
            logger.error(f"오류: {e}")
            print(f"  ✗ 오류: {e}")
    
    print(f"\n{'=' * 60}")
    print(f"  🎉 완료! 총 {total_generated:,}건 생성")
    print(f"{'=' * 60}")


async def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description="콜센터 대화록 데이터셋 생성기",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  # 대화형 모드
  python -m src.main --mode interactive
  
  # 빠른 테스트
  python -m src.main --mode test
  
  # 배치 모드
  python -m src.main --mode batch \\
    --domain ecommerce \\
    --start-date 2025-12-01 \\
    --end-date 2025-12-31 \\
    --daily-count 500
        """
    )
    
    parser.add_argument(
        "--mode",
        choices=["interactive", "test", "batch"],
        default="interactive",
        help="실행 모드"
    )
    
    # 배치 모드 옵션
    parser.add_argument("--domain", type=str, help="도메인 ID (ecommerce, finance, telecom, public)")
    parser.add_argument("--start-date", type=str, help="시작 날짜 (YYYY-MM-DD)")
    parser.add_argument("--end-date", type=str, help="종료 날짜 (YYYY-MM-DD)")
    parser.add_argument("--daily-count", type=int, default=500, help="일일 생성 건수")
    parser.add_argument("--special-issue", type=str, help="특별 이슈 코드")
    parser.add_argument("--output-dir", type=str, help="출력 디렉토리")
    
    args = parser.parse_args()
    
    if args.mode == "interactive":
        await run_interactive_mode()
        
    elif args.mode == "test":
        success = await run_quick_test()
        if not success:
            sys.exit(1)
        print("\n✓ 모든 테스트 통과!")
        
    elif args.mode == "batch":
        if not all([args.domain, args.start_date, args.end_date]):
            print("배치 모드에는 --domain, --start-date, --end-date 필수")
            sys.exit(1)
        
        await run_batch_mode(
            domain_id=args.domain,
            start_date=args.start_date,
            end_date=args.end_date,
            daily_count=args.daily_count,
            special_issue=args.special_issue,
            output_dir=args.output_dir,
        )


if __name__ == "__main__":
    asyncio.run(main())
