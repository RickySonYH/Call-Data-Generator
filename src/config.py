# [advice from AI] 이커머스 대화록 생성기 설정 파일
"""
카테고리 비율, 특별 이슈 날짜, 고객 유형 등 모든 설정 관리
"""
import random
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class Category(Enum):
    """상담 카테고리"""
    DELIVERY = "배송"
    RETURN_EXCHANGE = "반품/교환"
    REFUND = "환불"
    QUALITY = "상품품질"
    ORDER_PAYMENT = "주문/결제"
    OTHER = "기타"


class SubCategory(Enum):
    """세부 카테고리"""
    # 배송
    DELIVERY_DELAY = "배송지연"
    DELIVERY_STATUS = "배송현황조회"
    DELIVERY_ADDRESS_CHANGE = "배송지변경"
    DELIVERY_MISSING = "미배송"
    DELIVERY_DAMAGED = "배송중파손"
    
    # 반품/교환
    RETURN_REQUEST = "반품요청"
    EXCHANGE_REQUEST = "교환요청"
    RETURN_PICKUP = "반품수거"
    RETURN_STATUS = "반품현황"
    
    # 환불
    REFUND_REQUEST = "환불요청"
    REFUND_STATUS = "환불현황"
    REFUND_DELAY = "환불지연"
    PARTIAL_REFUND = "부분환불"
    
    # 상품품질
    DEFECT = "제품불량"
    WRONG_PRODUCT = "오배송"
    MISSING_PARTS = "구성품누락"
    DIFFERENT_FROM_IMAGE = "상품상이"
    
    # 주문/결제
    ORDER_CANCEL = "주문취소"
    PAYMENT_ERROR = "결제오류"
    PAYMENT_CHANGE = "결제수단변경"
    ORDER_MODIFY = "주문수정"
    
    # 기타
    POINTS = "적립금문의"
    MEMBERSHIP = "회원정보"
    COUPON = "쿠폰문의"
    GENERAL = "일반문의"


class CustomerType(Enum):
    """고객 유형"""
    NORMAL = "일반"
    VIP = "VIP"
    DIFFICULT = "진상"


class ResolutionStatus(Enum):
    """상담 완료 상태"""
    RESOLVED = "resolved"
    TRANSFERRED = "transferred"
    UNRESOLVED = "unresolved"
    CALLBACK = "callback"


class SpecialIssue(Enum):
    """특별 이슈 유형"""
    LOGISTICS_FIRE = "물류센터_화재"
    CARD_SYSTEM_ERROR = "카드사_장애"
    COURIER_STRIKE = "택배사_파업"
    SYSTEM_MAINTENANCE = "시스템_점검"
    POST_SALE_EVENT = "대규모_할인행사_후"


# [advice from AI] 카테고리별 세부 카테고리 매핑
CATEGORY_SUB_MAPPING: Dict[Category, List[SubCategory]] = {
    Category.DELIVERY: [
        SubCategory.DELIVERY_DELAY,
        SubCategory.DELIVERY_STATUS,
        SubCategory.DELIVERY_ADDRESS_CHANGE,
        SubCategory.DELIVERY_MISSING,
        SubCategory.DELIVERY_DAMAGED,
    ],
    Category.RETURN_EXCHANGE: [
        SubCategory.RETURN_REQUEST,
        SubCategory.EXCHANGE_REQUEST,
        SubCategory.RETURN_PICKUP,
        SubCategory.RETURN_STATUS,
    ],
    Category.REFUND: [
        SubCategory.REFUND_REQUEST,
        SubCategory.REFUND_STATUS,
        SubCategory.REFUND_DELAY,
        SubCategory.PARTIAL_REFUND,
    ],
    Category.QUALITY: [
        SubCategory.DEFECT,
        SubCategory.WRONG_PRODUCT,
        SubCategory.MISSING_PARTS,
        SubCategory.DIFFERENT_FROM_IMAGE,
    ],
    Category.ORDER_PAYMENT: [
        SubCategory.ORDER_CANCEL,
        SubCategory.PAYMENT_ERROR,
        SubCategory.PAYMENT_CHANGE,
        SubCategory.ORDER_MODIFY,
    ],
    Category.OTHER: [
        SubCategory.POINTS,
        SubCategory.MEMBERSHIP,
        SubCategory.COUPON,
        SubCategory.GENERAL,
    ],
}


@dataclass
class CategoryRatio:
    """카테고리별 비율 설정"""
    # 기본 비율 (합계 100%)
    normal_ratios: Dict[Category, float] = field(default_factory=lambda: {
        Category.DELIVERY: 0.35,
        Category.RETURN_EXCHANGE: 0.25,
        Category.REFUND: 0.15,
        Category.QUALITY: 0.10,
        Category.ORDER_PAYMENT: 0.10,
        Category.OTHER: 0.05,
    })
    
    # 특별 이슈별 비율 조정
    issue_ratios: Dict[SpecialIssue, Dict[Category, float]] = field(default_factory=lambda: {
        SpecialIssue.LOGISTICS_FIRE: {
            Category.DELIVERY: 0.60,
            Category.RETURN_EXCHANGE: 0.15,
            Category.REFUND: 0.10,
            Category.QUALITY: 0.05,
            Category.ORDER_PAYMENT: 0.05,
            Category.OTHER: 0.05,
        },
        SpecialIssue.CARD_SYSTEM_ERROR: {
            Category.DELIVERY: 0.15,
            Category.RETURN_EXCHANGE: 0.10,
            Category.REFUND: 0.15,
            Category.QUALITY: 0.05,
            Category.ORDER_PAYMENT: 0.50,
            Category.OTHER: 0.05,
        },
        SpecialIssue.COURIER_STRIKE: {
            Category.DELIVERY: 0.55,
            Category.RETURN_EXCHANGE: 0.20,
            Category.REFUND: 0.10,
            Category.QUALITY: 0.05,
            Category.ORDER_PAYMENT: 0.05,
            Category.OTHER: 0.05,
        },
        SpecialIssue.SYSTEM_MAINTENANCE: {
            Category.DELIVERY: 0.20,
            Category.RETURN_EXCHANGE: 0.10,
            Category.REFUND: 0.10,
            Category.QUALITY: 0.05,
            Category.ORDER_PAYMENT: 0.50,
            Category.OTHER: 0.05,
        },
        SpecialIssue.POST_SALE_EVENT: {
            Category.DELIVERY: 0.20,
            Category.RETURN_EXCHANGE: 0.40,
            Category.REFUND: 0.25,
            Category.QUALITY: 0.05,
            Category.ORDER_PAYMENT: 0.05,
            Category.OTHER: 0.05,
        },
    })


@dataclass
class CustomerTypeRatio:
    """고객 유형 비율"""
    ratios: Dict[CustomerType, float] = field(default_factory=lambda: {
        CustomerType.NORMAL: 0.80,
        CustomerType.VIP: 0.08,
        CustomerType.DIFFICULT: 0.12,
    })


@dataclass
class ResolutionRatio:
    """상담 완료 상태 비율"""
    ratios: Dict[ResolutionStatus, float] = field(default_factory=lambda: {
        ResolutionStatus.RESOLVED: 0.70,
        ResolutionStatus.TRANSFERRED: 0.08,
        ResolutionStatus.UNRESOLVED: 0.17,
        ResolutionStatus.CALLBACK: 0.05,
    })


@dataclass
class GeneratorConfig:
    """전체 생성기 설정"""
    # 기본 설정
    shop_name: str = "스마트몰"
    base_date: datetime = field(default_factory=lambda: datetime(2025, 12, 19))
    days_before: int = 30
    days_after: int = 30
    daily_count: int = 500
    
    # 상담 시간 설정
    work_start_hour: int = 9
    work_end_hour: int = 18
    
    # 대화 길이 설정 (3~5분 = 180~300초)
    min_duration_seconds: int = 180
    max_duration_seconds: int = 300
    min_turns: int = 15
    max_turns: int = 30
    
    # 발화 간격 (초)
    min_utterance_gap: int = 5
    max_utterance_gap: int = 25
    
    # 상담사 수
    agent_count: int = 30
    
    # 특별 이슈 날짜 수 (미래 30일 중)
    special_issue_days: int = 7
    
    # Ollama 설정
    ollama_host: str = "host.docker.internal"
    ollama_port: int = 11434
    ollama_model: str = "qwen2.5:14b"
    
    # 비율 설정
    category_ratio: CategoryRatio = field(default_factory=CategoryRatio)
    customer_type_ratio: CustomerTypeRatio = field(default_factory=CustomerTypeRatio)
    resolution_ratio: ResolutionRatio = field(default_factory=ResolutionRatio)
    
    # 병렬 처리 설정
    max_concurrent_requests: int = 5
    
    # 출력 설정
    output_dir: str = "/app/data/output"
    
    def get_date_range(self) -> List[datetime]:
        """생성할 날짜 범위 반환"""
        dates = []
        start_date = self.base_date - timedelta(days=self.days_before)
        end_date = self.base_date + timedelta(days=self.days_after)
        
        current = start_date
        while current <= end_date:
            dates.append(current)
            current += timedelta(days=1)
        
        return dates
    
    def get_special_issue_dates(self) -> Dict[datetime, SpecialIssue]:
        """특별 이슈 날짜 생성 (미래 30일 중 랜덤 7일)"""
        random.seed(42)  # 재현성을 위한 시드
        future_dates = [
            self.base_date + timedelta(days=i) 
            for i in range(1, self.days_after + 1)
        ]
        
        selected_dates = random.sample(future_dates, self.special_issue_days)
        issues = list(SpecialIssue)
        
        result = {}
        for date in sorted(selected_dates):
            result[date] = random.choice(issues)
        
        return result


# [advice from AI] 한국 이름 생성용 데이터
KOREAN_LAST_NAMES = [
    "김", "이", "박", "최", "정", "강", "조", "윤", "장", "임",
    "한", "오", "서", "신", "권", "황", "안", "송", "류", "전",
    "홍", "고", "문", "양", "손", "배", "조", "백", "허", "유",
]

KOREAN_FIRST_NAMES = [
    "민준", "서준", "예준", "도윤", "시우", "주원", "하준", "지호", "지후", "준서",
    "서연", "서윤", "지우", "서현", "민서", "하은", "하윤", "윤서", "지민", "채원",
    "영희", "철수", "영수", "미영", "정희", "수진", "민지", "유진", "은지", "혜진",
    "준혁", "민혁", "지훈", "성민", "현우", "정우", "승현", "태민", "건우", "우진",
]


def generate_korean_name() -> str:
    """한국 이름 랜덤 생성"""
    return random.choice(KOREAN_LAST_NAMES) + random.choice(KOREAN_FIRST_NAMES)


def generate_agent_pool(count: int) -> List[Dict[str, str]]:
    """상담사 풀 생성"""
    agents = []
    for i in range(1, count + 1):
        agents.append({
            "agent_id": f"AGT-{i:03d}",
            "name": generate_korean_name(),
        })
    return agents


# [advice from AI] 전역 설정 인스턴스
config = GeneratorConfig()

