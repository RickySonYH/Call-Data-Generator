# [advice from AI] 도메인 기반 대화 생성기 v2
"""
도메인을 지원하는 대화 생성 엔진
"""
import random
import asyncio
import logging
import orjson
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from pathlib import Path

from src.domains.base import BaseDomain, CategoryInfo, SpecialIssueInfo
from src.models import Conversation, Utterance, Customer, Agent, SpeakerType
from src.ollama_client import OllamaClient, get_ollama_client
from src.time_generator import TimeGenerator, get_time_generator
from src.config import generate_korean_name, generate_agent_pool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DomainConversationGenerator:
    """도메인 기반 대화 생성기"""
    
    def __init__(
        self,
        domain: BaseDomain,
        ollama_client: Optional[OllamaClient] = None,
        agent_count: int = 30,
    ):
        self.domain = domain
        self.client = ollama_client or get_ollama_client()
        self.time_generator = get_time_generator()
        self.agent_pool = generate_agent_pool(agent_count)
        self.customer_counter = 0
        self.conversation_counter = 0
    
    def _select_category(
        self,
        special_issue: Optional[str] = None
    ) -> CategoryInfo:
        """카테고리 선택 (비율 기반)"""
        ratios = self.domain.get_category_ratios(special_issue)
        categories = self.domain.get_categories()
        
        cat_names = list(ratios.keys())
        weights = list(ratios.values())
        
        selected_name = random.choices(cat_names, weights=weights, k=1)[0]
        
        for cat in categories:
            if cat.name == selected_name:
                return cat
        
        return categories[0]
    
    def _select_customer_type(self) -> Dict[str, Any]:
        """고객 유형 선택"""
        customer_types = self.domain.get_customer_types()
        types = [ct.code for ct in customer_types]
        weights = [ct.ratio for ct in customer_types]
        
        selected_code = random.choices(types, weights=weights, k=1)[0]
        
        for ct in customer_types:
            if ct.code == selected_code:
                return {
                    "code": ct.code,
                    "name": ct.name,
                    "characteristics": ct.characteristics,
                }
        
        return {"code": "normal", "name": "일반", "characteristics": ""}
    
    def _select_resolution_status(self) -> str:
        """해결 상태 선택"""
        # [advice from AI] 해결 상태 비율: resolved 70%, transferred 8%, unresolved 17%, callback 5%
        statuses = ["resolved", "transferred", "unresolved", "callback"]
        weights = [0.70, 0.08, 0.17, 0.05]
        return random.choices(statuses, weights=weights, k=1)[0]
    
    def _get_special_issue_info(self, issue_code: str) -> Optional[SpecialIssueInfo]:
        """특별 이슈 정보 조회"""
        for issue in self.domain.get_special_issues():
            if issue.code == issue_code:
                return issue
        return None
    
    def _build_prompt(
        self,
        category: CategoryInfo,
        customer_type: Dict[str, Any],
        resolution_status: str,
        customer_name: str,
        agent_name: str,
        order_number: str,
        product_name: str,
        special_issue: Optional[str] = None,
        turn_count: int = 20,
    ) -> str:
        """프롬프트 생성"""
        # 시나리오 선택
        scenario = random.choice(category.scenarios) if category.scenarios else "일반 문의"
        sub_category = random.choice(category.sub_categories) if category.sub_categories else category.name
        
        # 특별 이슈 설명
        issue_desc = ""
        if special_issue:
            issue_info = self._get_special_issue_info(special_issue)
            if issue_info:
                issue_desc = f"""
특별 상황: {issue_info.name}
- {issue_info.description}
- 상담사가 이 상황에 대해 설명해야 함
- 고객이 이 상황으로 인해 문의할 수 있음
"""
        
        # 해결 상태 설명
        resolution_desc = {
            "resolved": "문제가 해결됨, 긍정적으로 마무리, 감사 인사",
            "transferred": "다른 부서로 전달 필요, 완전히 끝나지 않음",
            "unresolved": "해결 안됨, 고객이 끊거나 통화 끊김, 마무리 인사 없을 수 있음",
            "callback": "확인 후 다시 연락 예정, 콜백 시간 안내",
        }
        
        prompt = f"""다음 조건에 맞는 {self.domain.domain_name} 콜센터 상담 대화를 생성하세요.

## 기본 정보
- 회사명: {self.domain.company_name}
- 고객명: {customer_name}
- 상담사명: {agent_name}
- 주문/계좌/서비스 번호: {order_number}
- 상품/서비스명: {product_name}

## 상담 정보
- 카테고리: {category.name}
- 세부 유형: {sub_category}
- 상황: {scenario}

## 고객 특성 ({customer_type['name']})
{customer_type['characteristics']}

## 상담 결과: {resolution_status}
{resolution_desc.get(resolution_status, '')}
{issue_desc}

## 출력 형식
반드시 아래 JSON 형식으로만 응답하세요:

{{
  "utterances": [
    {{"speaker": "agent", "text": "상담사 발화 내용"}},
    {{"speaker": "customer", "text": "고객 발화 내용"}},
    ...
  ],
  "final_sentiment": "positive/neutral/negative/angry"
}}

## 요구사항
1. 발화 수: 약 {turn_count}턴 내외
2. 상담사 첫 인사로 시작
3. {resolution_status} 상태로 종료
4. 각 발화는 1~3문장
5. 자연스럽고 현실적인 대화
6. 반복 표현 금지
7. 한국어로 작성

JSON으로만 응답하세요:"""

        return prompt
    
    async def generate_single(
        self,
        date: datetime,
        start_time: datetime,
        special_issue: Optional[str] = None,
    ) -> Optional[Conversation]:
        """단일 대화 생성"""
        try:
            # 파라미터 결정
            category = self._select_category(special_issue)
            customer_type = self._select_customer_type()
            resolution_status = self._select_resolution_status()
            
            # 참여자 정보
            customer_name = generate_korean_name()
            agent = random.choice(self.agent_pool)
            
            # 상품/서비스 정보
            product_samples = self.domain.get_product_samples()
            product_name = random.choice(product_samples) if product_samples else "서비스"
            
            # 주문/계좌 번호
            date_str = date.strftime("%Y%m%d")
            order_number = f"{self.domain.domain_id.upper()[:3]}-{date_str}-{random.randint(100000, 999999)}"
            
            # 발화 수
            turn_count = random.randint(15, 30)
            
            # 프롬프트 생성
            prompt = self._build_prompt(
                category=category,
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
                system_prompt=self.domain.get_system_prompt(),
                temperature=0.85,
            )
            
            # 결과 파싱
            raw_utterances = result.get("utterances", [])
            final_sentiment = result.get("final_sentiment", "neutral")
            
            if not raw_utterances:
                logger.warning("빈 발화 목록")
                return None
            
            # 타임스탬프 생성
            timestamps, end_time = self.time_generator.generate_utterance_timestamps(
                start_time=start_time,
                turn_count=len(raw_utterances),
                min_duration=180,
                max_duration=300,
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
            
            # 대화 ID 생성
            self.conversation_counter += 1
            conv_id = f"CONV-{self.domain.domain_id.upper()[:3]}-{date_str}-{self.conversation_counter:05d}"
            
            # 고객 ID
            self.customer_counter += 1
            customer_id = f"CUST-{self.customer_counter:06d}"
            
            # 세부 카테고리
            sub_cat = random.choice(category.sub_categories) if category.sub_categories else category.name
            
            # Conversation 객체 생성
            conversation = Conversation(
                conversation_id=conv_id,
                call_date=date.strftime("%Y-%m-%d"),
                call_start_time=start_time,
                call_end_time=end_time,
                duration_seconds=int((end_time - start_time).total_seconds()),
                category=category.name,
                sub_category=sub_cat,
                special_issue=special_issue,
                customer=Customer(
                    customer_id=customer_id,
                    customer_type=customer_type["name"],
                    name=customer_name,
                ),
                agent=Agent(
                    agent_id=agent["agent_id"],
                    name=agent["name"],
                ),
                resolution_status=resolution_status,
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
        special_issue: Optional[str] = None,
        max_concurrent: int = 5,
    ) -> List[Conversation]:
        """배치 생성"""
        # 시작 시간 분포
        start_times = self.time_generator.distribute_calls_across_day(date, count)
        
        conversations = []
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def generate_with_semaphore(start_time: datetime) -> Optional[Conversation]:
            async with semaphore:
                return await self.generate_single(date, start_time, special_issue)
        
        # 병렬 생성
        tasks = [generate_with_semaphore(st) for st in start_times]
        
        from tqdm.asyncio import tqdm_asyncio
        results = await tqdm_asyncio.gather(*tasks, desc="생성 중")
        
        for result in results:
            if isinstance(result, Conversation):
                conversations.append(result)
        
        conversations.sort(key=lambda c: c.call_start_time)
        return conversations


async def generate_daily_conversations(
    domain: BaseDomain,
    date: datetime,
    count: int,
    special_issue: Optional[str] = None,
    output_dir: str = "/app/data/output",
    max_concurrent: int = 5,
) -> Optional[Dict[str, Any]]:
    """
    하루치 대화 생성 및 저장
    
    Returns:
        {"count": 생성된 건수, "file": 저장된 파일 경로}
    """
    generator = DomainConversationGenerator(domain=domain)
    
    # 생성
    conversations = await generator.generate_batch(
        date=date,
        count=count,
        special_issue=special_issue,
        max_concurrent=max_concurrent,
    )
    
    if not conversations:
        return None
    
    # 통계 계산
    category_dist = {}
    resolution_dist = {}
    customer_type_dist = {}
    
    for conv in conversations:
        category_dist[conv.category] = category_dist.get(conv.category, 0) + 1
        resolution_dist[conv.resolution_status] = resolution_dist.get(conv.resolution_status, 0) + 1
        customer_type_dist[conv.customer.customer_type] = customer_type_dist.get(conv.customer.customer_type, 0) + 1
    
    # 데이터 구성
    data = {
        "domain": domain.domain_id,
        "domain_name": domain.domain_name,
        "company_name": domain.company_name,
        "date": date.strftime("%Y-%m-%d"),
        "special_issue": special_issue,
        "total_count": len(conversations),
        "category_distribution": category_dist,
        "resolution_distribution": resolution_dist,
        "customer_type_distribution": customer_type_dist,
        "conversations": [conv.model_dump() for conv in conversations],
    }
    
    # datetime 변환
    def convert_datetime(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, dict):
            return {k: convert_datetime(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_datetime(item) for item in obj]
        return obj
    
    data = convert_datetime(data)
    
    # 저장
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    filename = f"{domain.domain_id}_conversations_{date.strftime('%Y%m%d')}.json"
    filepath = output_path / filename
    
    with open(filepath, "wb") as f:
        f.write(orjson.dumps(data, option=orjson.OPT_INDENT_2))
    
    return {
        "count": len(conversations),
        "file": str(filepath),
    }

