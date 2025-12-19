# [advice from AI] 대화 생성 엔진
"""
LLM을 활용한 이커머스 상담 대화 생성
"""
import random
import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, List, Any, Tuple

from src.config import (
    config, Category, SubCategory, CustomerType, ResolutionStatus,
    SpecialIssue, CATEGORY_SUB_MAPPING, generate_korean_name,
    generate_agent_pool
)
from src.models import Conversation, Utterance, Customer, Agent, SpeakerType
from src.ollama_client import OllamaClient, get_ollama_client
from src.prompt_templates import (
    SYSTEM_PROMPT, build_conversation_prompt, PRODUCT_SAMPLES
)
from src.time_generator import get_time_generator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ConversationGenerator:
    """대화 생성기"""
    
    def __init__(self, ollama_client: Optional[OllamaClient] = None):
        self.client = ollama_client or get_ollama_client()
        self.time_generator = get_time_generator()
        self.agent_pool = generate_agent_pool(config.agent_count)
        self.customer_counter = 0
        self.conversation_counter = 0
    
    def _select_category(
        self,
        special_issue: Optional[SpecialIssue] = None
    ) -> Tuple[Category, SubCategory]:
        """
        비율에 따라 카테고리 및 세부 카테고리 선택
        """
        # [advice from AI] 특별 이슈가 있으면 해당 비율 사용
        if special_issue:
            ratios = config.category_ratio.issue_ratios.get(
                special_issue, 
                config.category_ratio.normal_ratios
            )
        else:
            ratios = config.category_ratio.normal_ratios
        
        # 카테고리 선택
        categories = list(ratios.keys())
        weights = list(ratios.values())
        category = random.choices(categories, weights=weights, k=1)[0]
        
        # 세부 카테고리 선택
        sub_categories = CATEGORY_SUB_MAPPING.get(category, [])
        sub_category = random.choice(sub_categories) if sub_categories else None
        
        return category, sub_category
    
    def _select_customer_type(self) -> CustomerType:
        """비율에 따라 고객 유형 선택"""
        ratios = config.customer_type_ratio.ratios
        types = list(ratios.keys())
        weights = list(ratios.values())
        return random.choices(types, weights=weights, k=1)[0]
    
    def _select_resolution_status(self) -> ResolutionStatus:
        """비율에 따라 상담 완료 상태 선택"""
        ratios = config.resolution_ratio.ratios
        statuses = list(ratios.keys())
        weights = list(ratios.values())
        return random.choices(statuses, weights=weights, k=1)[0]
    
    def _generate_order_number(self, date: datetime) -> str:
        """주문번호 생성"""
        date_str = date.strftime("%Y%m%d")
        random_num = random.randint(100000, 999999)
        return f"ORD-{date_str}-{random_num}"
    
    def _generate_customer_id(self) -> str:
        """고객 ID 생성"""
        self.customer_counter += 1
        return f"CUST-{self.customer_counter:06d}"
    
    def _generate_conversation_id(self, date: datetime) -> str:
        """대화 ID 생성"""
        self.conversation_counter += 1
        date_str = date.strftime("%Y%m%d")
        return f"CONV-{date_str}-{self.conversation_counter:05d}"
    
    async def generate_single_conversation(
        self,
        date: datetime,
        start_time: datetime,
        special_issue: Optional[SpecialIssue] = None,
    ) -> Optional[Conversation]:
        """
        단일 대화 생성
        
        Args:
            date: 상담 날짜
            start_time: 상담 시작 시간
            special_issue: 특별 이슈 (있는 경우)
            
        Returns:
            생성된 대화 또는 None
        """
        try:
            # [advice from AI] 대화 파라미터 결정
            category, sub_category = self._select_category(special_issue)
            customer_type = self._select_customer_type()
            resolution_status = self._select_resolution_status()
            
            # 참여자 정보
            customer_name = generate_korean_name()
            agent = random.choice(self.agent_pool)
            
            # 상품 및 주문 정보
            product_name = random.choice(PRODUCT_SAMPLES)
            order_number = self._generate_order_number(date)
            
            # 발화 수 결정
            turn_count = random.randint(config.min_turns, config.max_turns)
            
            # [advice from AI] LLM으로 대화 생성
            prompt = build_conversation_prompt(
                shop_name=config.shop_name,
                category=category,
                sub_category=sub_category,
                customer_type=customer_type,
                resolution_status=resolution_status,
                customer_name=customer_name,
                agent_name=agent["name"],
                order_number=order_number,
                product_name=product_name,
                special_issue=special_issue,
                turn_count=turn_count,
            )
            
            # LLM 호출
            result = await self.client.generate_json(
                prompt=prompt,
                system_prompt=SYSTEM_PROMPT,
                temperature=0.85,  # 다양성을 위해 약간 높게
            )
            
            # 결과 파싱
            raw_utterances = result.get("utterances", [])
            final_sentiment = result.get("final_sentiment", "neutral")
            
            if not raw_utterances:
                logger.warning("빈 발화 목록 반환됨")
                return None
            
            # [advice from AI] 타임스탬프 생성
            timestamps, end_time = self.time_generator.generate_utterance_timestamps(
                start_time=start_time,
                turn_count=len(raw_utterances),
                min_duration=config.min_duration_seconds,
                max_duration=config.max_duration_seconds,
            )
            
            # Utterance 객체 생성
            utterances = []
            for i, (raw_utt, timestamp) in enumerate(zip(raw_utterances, timestamps)):
                speaker = SpeakerType.AGENT if raw_utt.get("speaker") == "agent" else SpeakerType.CUSTOMER
                utterances.append(Utterance(
                    turn=i + 1,
                    speaker=speaker,
                    timestamp=timestamp,
                    text=raw_utt.get("text", ""),
                ))
            
            # 대화 객체 생성
            conversation = Conversation(
                conversation_id=self._generate_conversation_id(date),
                call_date=date.strftime("%Y-%m-%d"),
                call_start_time=start_time,
                call_end_time=end_time,
                duration_seconds=int((end_time - start_time).total_seconds()),
                category=category.value,
                sub_category=sub_category.value if sub_category else "",
                special_issue=special_issue.value if special_issue else None,
                customer=Customer(
                    customer_id=self._generate_customer_id(),
                    customer_type=customer_type.value,
                    name=customer_name,
                ),
                agent=Agent(
                    agent_id=agent["agent_id"],
                    name=agent["name"],
                ),
                resolution_status=resolution_status.value,
                customer_sentiment=final_sentiment,
                utterances=utterances,
            )
            
            return conversation
            
        except Exception as e:
            logger.error(f"대화 생성 실패: {e}")
            return None
    
    async def generate_batch(
        self,
        date: datetime,
        count: int,
        special_issue: Optional[SpecialIssue] = None,
        max_concurrent: int = 5,
    ) -> List[Conversation]:
        """
        배치 대화 생성
        
        Args:
            date: 상담 날짜
            count: 생성할 대화 수
            special_issue: 특별 이슈
            max_concurrent: 최대 동시 요청 수
            
        Returns:
            생성된 대화 리스트
        """
        # [advice from AI] 하루 동안의 시작 시간 분포 생성
        start_times = self.time_generator.distribute_calls_across_day(date, count)
        
        conversations = []
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def generate_with_semaphore(start_time: datetime) -> Optional[Conversation]:
            async with semaphore:
                return await self.generate_single_conversation(
                    date=date,
                    start_time=start_time,
                    special_issue=special_issue,
                )
        
        # 병렬 생성
        tasks = [generate_with_semaphore(st) for st in start_times]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, Conversation):
                conversations.append(result)
            elif isinstance(result, Exception):
                logger.error(f"배치 생성 중 오류: {result}")
        
        # 시간순 정렬
        conversations.sort(key=lambda c: c.call_start_time)
        
        return conversations


# [advice from AI] 팩토리 함수
def create_generator() -> ConversationGenerator:
    """ConversationGenerator 인스턴스 생성"""
    return ConversationGenerator()

