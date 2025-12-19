# [advice from AI] 대화형 CLI 인터페이스
"""
콜센터 대화록 데이터셋 생성기 - 대화형 CLI
날짜 범위, 일일 생성량, 도메인, 특별 이슈 설정 가능
"""
import asyncio
import sys
import os
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
from pathlib import Path

from src.domains import DomainRegistry, BaseDomain
from src.domains.ecommerce import EcommerceDomain
from src.domains.finance import FinanceDomain
from src.domains.telecom import TelecomDomain
from src.domains.public_service import PublicServiceDomain
from src.ollama_client import get_ollama_client
from src.generator_v2 import DomainConversationGenerator
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class InteractiveCLI:
    """대화형 CLI"""
    
    def __init__(self):
        self.domain: Optional[BaseDomain] = None
        self.start_date: Optional[datetime] = None
        self.end_date: Optional[datetime] = None
        self.daily_count: int = 500
        self.special_issue: Optional[str] = None
        self.output_dir: str = "/app/data/output"
    
    def clear_screen(self):
        """화면 지우기"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_header(self):
        """헤더 출력"""
        print("=" * 60)
        print("   콜센터 대화록 데이터셋 생성기 v2.0")
        print("   로컬 LLM (Ollama) 기반 대화 생성")
        print("=" * 60)
        print()
    
    def print_menu(self, title: str, options: List[Tuple[str, str]]):
        """메뉴 출력"""
        print(f"\n{'─' * 40}")
        print(f"  {title}")
        print(f"{'─' * 40}")
        for key, value in options:
            print(f"  [{key}] {value}")
        print()
    
    def get_input(self, prompt: str, default: Optional[str] = None) -> str:
        """입력 받기"""
        if default:
            prompt = f"{prompt} (기본값: {default}): "
        else:
            prompt = f"{prompt}: "
        
        value = input(prompt).strip()
        return value if value else (default or "")
    
    def select_domain(self) -> bool:
        """도메인 선택"""
        domains = DomainRegistry.list_domains()
        
        if not domains:
            print("⚠️  등록된 도메인이 없습니다.")
            return False
        
        options = [(str(i+1), f"{d['name']} ({d['company']})") for i, d in enumerate(domains)]
        options.append(("0", "종료"))
        
        self.print_menu("도메인 선택", options)
        
        choice = self.get_input("선택")
        
        if choice == "0":
            return False
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(domains):
                domain_id = domains[idx]['id']
                self.domain = DomainRegistry.get(domain_id)
                print(f"\n✓ '{self.domain.domain_name}' 도메인이 선택되었습니다.")
                return True
        except (ValueError, IndexError):
            pass
        
        print("⚠️  잘못된 선택입니다.")
        return self.select_domain()
    
    def input_date_range(self) -> bool:
        """날짜 범위 입력"""
        print(f"\n{'─' * 40}")
        print("  날짜 범위 설정")
        print(f"{'─' * 40}")
        print("  날짜 형식: YYYY-MM-DD (예: 2025-12-01)")
        print("  단일 날짜만 입력하면 해당 날짜만 생성")
        print()
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        # 시작일 입력
        start_str = self.get_input("시작 날짜", today)
        try:
            self.start_date = datetime.strptime(start_str, "%Y-%m-%d")
        except ValueError:
            print("⚠️  날짜 형식이 올바르지 않습니다.")
            return self.input_date_range()
        
        # 종료일 입력
        end_str = self.get_input("종료 날짜", start_str)
        try:
            self.end_date = datetime.strptime(end_str, "%Y-%m-%d")
        except ValueError:
            print("⚠️  날짜 형식이 올바르지 않습니다.")
            return self.input_date_range()
        
        if self.end_date < self.start_date:
            print("⚠️  종료일이 시작일보다 앞설 수 없습니다.")
            return self.input_date_range()
        
        # 날짜 수 계산
        days = (self.end_date - self.start_date).days + 1
        print(f"\n✓ {self.start_date.strftime('%Y-%m-%d')} ~ {self.end_date.strftime('%Y-%m-%d')} ({days}일)")
        
        return True
    
    def input_daily_count(self) -> bool:
        """일일 생성량 입력"""
        print(f"\n{'─' * 40}")
        print("  일일 생성량 설정")
        print(f"{'─' * 40}")
        
        count_str = self.get_input("일일 생성 건수", "500")
        
        try:
            self.daily_count = int(count_str)
            if self.daily_count < 1:
                raise ValueError()
        except ValueError:
            print("⚠️  올바른 숫자를 입력해주세요.")
            return self.input_daily_count()
        
        print(f"\n✓ 일일 {self.daily_count}건 생성")
        return True
    
    def select_special_issue(self) -> bool:
        """특별 이슈 선택"""
        if not self.domain:
            return False
        
        issues = self.domain.get_special_issues()
        
        options = [("0", "없음 (일반 상황)")]
        for i, issue in enumerate(issues):
            options.append((str(i+1), f"{issue.name} - {issue.description}"))
        
        self.print_menu("특별 이슈 설정 (선택)", options)
        
        choice = self.get_input("선택", "0")
        
        if choice == "0":
            self.special_issue = None
            print("\n✓ 특별 이슈 없음 (일반 상황)")
            return True
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(issues):
                self.special_issue = issues[idx].code
                print(f"\n✓ 특별 이슈: {issues[idx].name}")
                return True
        except (ValueError, IndexError):
            pass
        
        print("⚠️  잘못된 선택입니다.")
        return self.select_special_issue()
    
    def confirm_settings(self) -> bool:
        """설정 확인"""
        days = (self.end_date - self.start_date).days + 1
        total = days * self.daily_count
        
        print(f"\n{'=' * 60}")
        print("  생성 설정 확인")
        print(f"{'=' * 60}")
        print(f"  도메인:      {self.domain.domain_name} ({self.domain.company_name})")
        print(f"  날짜 범위:   {self.start_date.strftime('%Y-%m-%d')} ~ {self.end_date.strftime('%Y-%m-%d')}")
        print(f"  일수:        {days}일")
        print(f"  일일 건수:   {self.daily_count}건")
        print(f"  총 생성량:   {total:,}건")
        print(f"  특별 이슈:   {self.special_issue or '없음'}")
        print(f"  출력 경로:   {self.output_dir}")
        print(f"{'=' * 60}")
        
        # 예상 소요 시간
        estimated_minutes = (total * 12) / 60  # 건당 약 12초 가정
        estimated_hours = estimated_minutes / 60
        
        if estimated_hours >= 1:
            print(f"\n  ⏱️  예상 소요 시간: 약 {estimated_hours:.1f}시간")
        else:
            print(f"\n  ⏱️  예상 소요 시간: 약 {estimated_minutes:.0f}분")
        
        print()
        confirm = self.get_input("생성을 시작하시겠습니까? (y/n)", "y")
        
        return confirm.lower() in ["y", "yes", "ㅛ"]
    
    async def check_ollama_connection(self) -> bool:
        """Ollama 연결 확인"""
        print("\n🔌 Ollama 서버 연결 확인 중...")
        client = get_ollama_client()
        
        if await client.health_check():
            print("✓ Ollama 서버 연결 성공")
            return True
        else:
            print("✗ Ollama 서버 연결 실패")
            print("  - Ollama 서버가 실행 중인지 확인해주세요")
            print("  - 환경변수 OLLAMA_HOST, OLLAMA_PORT 확인")
            return False
    
    async def run_generation(self):
        """생성 실행"""
        from src.generator_v2 import DomainConversationGenerator, generate_daily_conversations
        
        print("\n🚀 데이터 생성 시작...")
        print()
        
        # 날짜 리스트 생성
        current = self.start_date
        dates = []
        while current <= self.end_date:
            dates.append(current)
            current += timedelta(days=1)
        
        # 출력 디렉토리 생성
        output_path = Path(self.output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        total_generated = 0
        
        for i, date in enumerate(dates):
            print(f"\n📅 [{i+1}/{len(dates)}] {date.strftime('%Y-%m-%d')} 생성 중...")
            
            try:
                result = await generate_daily_conversations(
                    domain=self.domain,
                    date=date,
                    count=self.daily_count,
                    special_issue=self.special_issue,
                    output_dir=self.output_dir,
                )
                
                if result:
                    total_generated += result['count']
                    print(f"   ✓ {result['count']}건 생성 완료 → {result['file']}")
                else:
                    print(f"   ⚠️ 생성 실패")
                    
            except Exception as e:
                logger.error(f"생성 오류: {e}")
                print(f"   ✗ 오류 발생: {e}")
        
        print(f"\n{'=' * 60}")
        print(f"  🎉 생성 완료!")
        print(f"  총 {total_generated:,}건 생성됨")
        print(f"  저장 경로: {self.output_dir}")
        print(f"{'=' * 60}")
    
    async def run(self):
        """CLI 실행"""
        self.clear_screen()
        self.print_header()
        
        # Ollama 연결 확인
        if not await self.check_ollama_connection():
            return
        
        # 도메인 선택
        if not self.select_domain():
            print("\n프로그램을 종료합니다.")
            return
        
        # 날짜 범위 입력
        if not self.input_date_range():
            return
        
        # 일일 생성량 입력
        if not self.input_daily_count():
            return
        
        # 특별 이슈 선택
        if not self.select_special_issue():
            return
        
        # 설정 확인
        if not self.confirm_settings():
            print("\n생성이 취소되었습니다.")
            return
        
        # 생성 실행
        await self.run_generation()


async def main():
    """메인 함수"""
    cli = InteractiveCLI()
    await cli.run()


if __name__ == "__main__":
    asyncio.run(main())

