# [advice from AI] 배치 처리 시스템
"""
대량의 대화 데이터를 효율적으로 생성하고 저장
"""
import os
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
import orjson
from tqdm import tqdm

from src.config import config, SpecialIssue
from src.models import Conversation, DailyConversations
from src.conversation_generator import ConversationGenerator, create_generator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BatchProcessor:
    """배치 처리기"""
    
    def __init__(
        self,
        output_dir: str = None,
        generator: Optional[ConversationGenerator] = None,
    ):
        self.output_dir = Path(output_dir or config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generator = generator or create_generator()
        self.special_issue_dates = config.get_special_issue_dates()
        
        logger.info(f"출력 디렉토리: {self.output_dir}")
        logger.info(f"특별 이슈 날짜: {len(self.special_issue_dates)}개")
        for date, issue in self.special_issue_dates.items():
            logger.info(f"  - {date.strftime('%Y-%m-%d')}: {issue.value}")
    
    def _calculate_statistics(
        self,
        conversations: List[Conversation]
    ) -> Dict:
        """통계 계산"""
        category_dist = {}
        resolution_dist = {}
        customer_type_dist = {}
        
        for conv in conversations:
            # 카테고리 분포
            cat = conv.category
            category_dist[cat] = category_dist.get(cat, 0) + 1
            
            # 해결 상태 분포
            res = conv.resolution_status
            resolution_dist[res] = resolution_dist.get(res, 0) + 1
            
            # 고객 유형 분포
            ctype = conv.customer.customer_type
            customer_type_dist[ctype] = customer_type_dist.get(ctype, 0) + 1
        
        return {
            "category_distribution": category_dist,
            "resolution_distribution": resolution_dist,
            "customer_type_distribution": customer_type_dist,
        }
    
    async def process_single_day(
        self,
        date: datetime,
        count: int,
        progress_callback=None,
    ) -> DailyConversations:
        """
        단일 날짜 처리
        
        Args:
            date: 처리할 날짜
            count: 생성할 대화 수
            progress_callback: 진행 상황 콜백
            
        Returns:
            DailyConversations 객체
        """
        # [advice from AI] 특별 이슈 확인
        special_issue = self.special_issue_dates.get(date)
        
        logger.info(f"날짜 {date.strftime('%Y-%m-%d')} 처리 시작 "
                   f"(건수: {count}, 이슈: {special_issue.value if special_issue else '없음'})")
        
        # 대화 생성
        conversations = await self.generator.generate_batch(
            date=date,
            count=count,
            special_issue=special_issue,
            max_concurrent=config.max_concurrent_requests,
        )
        
        # 통계 계산
        stats = self._calculate_statistics(conversations)
        
        # DailyConversations 생성
        daily = DailyConversations(
            date=date.strftime("%Y-%m-%d"),
            special_issue=special_issue.value if special_issue else None,
            total_count=len(conversations),
            conversations=conversations,
            category_distribution=stats["category_distribution"],
            resolution_distribution=stats["resolution_distribution"],
            customer_type_distribution=stats["customer_type_distribution"],
        )
        
        logger.info(f"날짜 {date.strftime('%Y-%m-%d')} 완료: {len(conversations)}건 생성")
        
        return daily
    
    def save_daily_data(
        self,
        daily: DailyConversations,
        format: str = "json"
    ) -> str:
        """
        일별 데이터 저장
        
        Args:
            daily: DailyConversations 객체
            format: 저장 형식 (json)
            
        Returns:
            저장된 파일 경로
        """
        filename = f"conversations_{daily.date}.json"
        filepath = self.output_dir / filename
        
        # [advice from AI] orjson으로 빠른 JSON 직렬화
        data = daily.model_dump()
        
        # datetime 객체를 문자열로 변환
        def convert_datetime(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            elif isinstance(obj, dict):
                return {k: convert_datetime(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_datetime(item) for item in obj]
            return obj
        
        data = convert_datetime(data)
        
        with open(filepath, "wb") as f:
            f.write(orjson.dumps(data, option=orjson.OPT_INDENT_2))
        
        logger.info(f"저장 완료: {filepath}")
        return str(filepath)
    
    async def process_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        daily_count: int = 500,
    ) -> List[str]:
        """
        날짜 범위 처리
        
        Args:
            start_date: 시작 날짜
            end_date: 종료 날짜
            daily_count: 일일 생성 건수
            
        Returns:
            저장된 파일 경로 리스트
        """
        # [advice from AI] 날짜 리스트 생성
        dates = config.get_date_range()
        dates = [d for d in dates if start_date <= d <= end_date]
        
        saved_files = []
        
        # 진행 상황 표시
        with tqdm(total=len(dates), desc="전체 진행", unit="일") as pbar:
            for date in dates:
                try:
                    # 단일 날짜 처리
                    daily = await self.process_single_day(
                        date=date,
                        count=daily_count,
                    )
                    
                    # 저장
                    filepath = self.save_daily_data(daily)
                    saved_files.append(filepath)
                    
                    pbar.update(1)
                    pbar.set_postfix({
                        "날짜": date.strftime("%Y-%m-%d"),
                        "건수": daily.total_count,
                    })
                    
                except Exception as e:
                    logger.error(f"날짜 {date.strftime('%Y-%m-%d')} 처리 실패: {e}")
                    continue
        
        return saved_files
    
    async def process_all(self) -> List[str]:
        """
        전체 날짜 범위 처리 (설정 기반)
        
        Returns:
            저장된 파일 경로 리스트
        """
        dates = config.get_date_range()
        start_date = min(dates)
        end_date = max(dates)
        
        logger.info(f"전체 처리 시작: {start_date.strftime('%Y-%m-%d')} ~ {end_date.strftime('%Y-%m-%d')}")
        logger.info(f"총 {len(dates)}일, 일일 {config.daily_count}건, 총 {len(dates) * config.daily_count}건 예정")
        
        return await self.process_date_range(
            start_date=start_date,
            end_date=end_date,
            daily_count=config.daily_count,
        )


# [advice from AI] 간편 실행 함수
async def run_batch_generation(
    output_dir: str = None,
    daily_count: int = None,
) -> List[str]:
    """
    배치 생성 실행
    
    Args:
        output_dir: 출력 디렉토리 (기본: 설정값)
        daily_count: 일일 생성 건수 (기본: 설정값)
        
    Returns:
        저장된 파일 경로 리스트
    """
    if daily_count:
        config.daily_count = daily_count
    
    processor = BatchProcessor(output_dir=output_dir)
    return await processor.process_all()

