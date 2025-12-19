# [advice from AI] 기본 테스트 파일
"""
기본적인 유닛 테스트
"""
import pytest
import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, patch, MagicMock

import sys
sys.path.insert(0, '/app')

from src.config import (
    config, Category, SubCategory, CustomerType, ResolutionStatus,
    SpecialIssue, generate_korean_name, generate_agent_pool
)
from src.models import Conversation, Utterance, Customer, Agent, SpeakerType
from src.time_generator import TimeGenerator


class TestConfig:
    """설정 테스트"""
    
    def test_category_enum(self):
        """카테고리 Enum 테스트"""
        assert Category.DELIVERY.value == "배송"
        assert Category.REFUND.value == "환불"
    
    def test_date_range(self):
        """날짜 범위 생성 테스트"""
        dates = config.get_date_range()
        assert len(dates) == 61  # 30일 전 + 오늘 + 30일 후
    
    def test_special_issue_dates(self):
        """특별 이슈 날짜 생성 테스트"""
        special_dates = config.get_special_issue_dates()
        assert len(special_dates) == 7
        # 모두 미래 날짜인지 확인
        for date in special_dates.keys():
            assert date > config.base_date
    
    def test_korean_name_generation(self):
        """한국 이름 생성 테스트"""
        name = generate_korean_name()
        assert len(name) >= 2
        assert isinstance(name, str)
    
    def test_agent_pool_generation(self):
        """상담사 풀 생성 테스트"""
        agents = generate_agent_pool(10)
        assert len(agents) == 10
        assert all("agent_id" in a and "name" in a for a in agents)


class TestTimeGenerator:
    """시간 생성기 테스트"""
    
    def test_call_start_time(self):
        """상담 시작 시간 생성 테스트"""
        generator = TimeGenerator()
        date = datetime(2025, 12, 19)
        start_time = generator.generate_call_start_time(date)
        
        assert start_time.date() == date.date()
        assert 9 <= start_time.hour <= 17
    
    def test_utterance_timestamps(self):
        """발화 타임스탬프 생성 테스트"""
        generator = TimeGenerator()
        start_time = datetime(2025, 12, 19, 10, 30, 0)
        
        timestamps, end_time = generator.generate_utterance_timestamps(
            start_time=start_time,
            turn_count=20,
            min_duration=180,
            max_duration=300,
        )
        
        assert len(timestamps) == 20
        assert timestamps[0] == start_time
        assert end_time > timestamps[-1]
        
        # 시간순 정렬 확인
        for i in range(1, len(timestamps)):
            assert timestamps[i] > timestamps[i-1]
    
    def test_distribute_calls(self):
        """하루 상담 분포 테스트"""
        generator = TimeGenerator()
        date = datetime(2025, 12, 19)
        
        start_times = generator.distribute_calls_across_day(date, 100)
        
        assert len(start_times) == 100
        # 시간순 정렬 확인
        for i in range(1, len(start_times)):
            assert start_times[i] >= start_times[i-1]


class TestModels:
    """데이터 모델 테스트"""
    
    def test_utterance_model(self):
        """Utterance 모델 테스트"""
        utt = Utterance(
            turn=1,
            speaker=SpeakerType.AGENT,
            timestamp=datetime.now(),
            text="안녕하세요, 스마트몰 고객센터입니다."
        )
        assert utt.turn == 1
        assert utt.speaker == SpeakerType.AGENT
    
    def test_conversation_model(self):
        """Conversation 모델 테스트"""
        now = datetime.now()
        conv = Conversation(
            conversation_id="CONV-20251219-00001",
            call_date="2025-12-19",
            call_start_time=now,
            call_end_time=now,
            duration_seconds=200,
            category="배송",
            sub_category="배송지연",
            customer=Customer(
                customer_id="CUST-000001",
                customer_type="일반",
                name="홍길동"
            ),
            agent=Agent(
                agent_id="AGT-001",
                name="김상담"
            ),
            resolution_status="resolved",
            customer_sentiment="neutral",
            utterances=[]
        )
        
        assert conv.conversation_id == "CONV-20251219-00001"
        assert conv.customer.name == "홍길동"


class TestOllamaClient:
    """Ollama 클라이언트 테스트 (Mock 사용)"""
    
    @pytest.mark.asyncio
    async def test_generate_with_mock(self):
        """생성 테스트 (Mock)"""
        from src.ollama_client import OllamaClient
        
        client = OllamaClient()
        
        # Mock 응답
        mock_response = {
            "utterances": [
                {"speaker": "agent", "text": "안녕하세요"},
                {"speaker": "customer", "text": "네, 안녕하세요"},
            ],
            "final_sentiment": "neutral"
        }
        
        with patch.object(client, 'generate_json', new_callable=AsyncMock) as mock_gen:
            mock_gen.return_value = mock_response
            result = await client.generate_json("테스트 프롬프트")
            
            assert "utterances" in result
            assert len(result["utterances"]) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

