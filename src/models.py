# [advice from AI] Pydantic 데이터 모델 정의
"""
대화록 데이터 구조를 정의하는 Pydantic 모델
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from enum import Enum


class SpeakerType(str, Enum):
    """화자 유형"""
    AGENT = "agent"
    CUSTOMER = "customer"


class CustomerSentiment(str, Enum):
    """고객 감정 상태"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    ANGRY = "angry"


class Utterance(BaseModel):
    """개별 발화"""
    turn: int = Field(..., description="발화 순번")
    speaker: SpeakerType = Field(..., description="화자 (agent/customer)")
    timestamp: datetime = Field(..., description="발화 시간")
    text: str = Field(..., description="발화 내용")


class Customer(BaseModel):
    """고객 정보"""
    customer_id: str = Field(..., description="고객 ID")
    customer_type: str = Field(..., description="고객 유형 (일반/VIP/진상)")
    name: str = Field(..., description="고객 이름")


class Agent(BaseModel):
    """상담사 정보"""
    agent_id: str = Field(..., description="상담사 ID")
    name: str = Field(..., description="상담사 이름")


class Conversation(BaseModel):
    """대화록 전체 구조"""
    conversation_id: str = Field(..., description="대화 고유 ID")
    call_date: str = Field(..., description="상담 날짜 (YYYY-MM-DD)")
    call_start_time: datetime = Field(..., description="상담 시작 시간")
    call_end_time: datetime = Field(..., description="상담 종료 시간")
    duration_seconds: int = Field(..., description="상담 시간 (초)")
    category: str = Field(..., description="상담 카테고리")
    sub_category: str = Field(..., description="세부 카테고리")
    special_issue: Optional[str] = Field(None, description="특별 이슈 (있는 경우)")
    customer: Customer = Field(..., description="고객 정보")
    agent: Agent = Field(..., description="상담사 정보")
    resolution_status: str = Field(..., description="상담 완료 상태")
    customer_sentiment: str = Field(..., description="고객 최종 감정")
    utterances: List[Utterance] = Field(..., description="발화 목록")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DailyConversations(BaseModel):
    """일별 대화록 묶음"""
    date: str = Field(..., description="날짜 (YYYY-MM-DD)")
    special_issue: Optional[str] = Field(None, description="해당 날짜 특별 이슈")
    total_count: int = Field(..., description="총 대화 수")
    conversations: List[Conversation] = Field(..., description="대화 목록")
    
    # 통계
    category_distribution: dict = Field(default_factory=dict, description="카테고리별 분포")
    resolution_distribution: dict = Field(default_factory=dict, description="해결 상태별 분포")
    customer_type_distribution: dict = Field(default_factory=dict, description="고객 유형별 분포")

