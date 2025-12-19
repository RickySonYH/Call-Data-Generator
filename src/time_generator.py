# [advice from AI] 발화 시간 생성기
"""
실제 대화처럼 자연스러운 타임스탬프 생성
"""
import random
from datetime import datetime, timedelta
from typing import List, Tuple
from src.config import config


class TimeGenerator:
    """대화 시간 생성기"""
    
    def __init__(
        self,
        work_start_hour: int = 9,
        work_end_hour: int = 18,
        min_gap: int = 5,
        max_gap: int = 25,
    ):
        self.work_start_hour = work_start_hour
        self.work_end_hour = work_end_hour
        self.min_gap = min_gap
        self.max_gap = max_gap
    
    def generate_call_start_time(self, date: datetime) -> datetime:
        """
        상담 시작 시간 생성 (9:00~17:55)
        실제 콜센터 패턴 반영: 점심시간 전후, 오후에 더 많음
        """
        # [advice from AI] 시간대별 가중치 (실제 콜센터 패턴 반영)
        hour_weights = {
            9: 0.8,   # 오전 시작, 비교적 한산
            10: 1.2,  # 증가
            11: 1.5,  # 점심 전 피크
            12: 0.6,  # 점심시간
            13: 0.8,  # 점심 후
            14: 1.4,  # 오후 피크 시작
            15: 1.5,  # 오후 피크
            16: 1.3,  # 퇴근 전
            17: 1.0,  # 마감 전
        }
        
        # 가중치 기반 시간 선택
        hours = list(hour_weights.keys())
        weights = list(hour_weights.values())
        selected_hour = random.choices(hours, weights=weights, k=1)[0]
        
        # 분, 초 랜덤 생성
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        
        return date.replace(
            hour=selected_hour,
            minute=minute,
            second=second,
            microsecond=0
        )
    
    def generate_utterance_timestamps(
        self,
        start_time: datetime,
        turn_count: int,
        min_duration: int = 180,
        max_duration: int = 300,
    ) -> Tuple[List[datetime], datetime]:
        """
        각 발화의 타임스탬프 생성
        
        Args:
            start_time: 상담 시작 시간
            turn_count: 발화 턴 수
            min_duration: 최소 대화 시간 (초)
            max_duration: 최대 대화 시간 (초)
            
        Returns:
            (타임스탬프 리스트, 종료 시간)
        """
        # [advice from AI] 목표 대화 시간 계산
        target_duration = random.randint(min_duration, max_duration)
        
        # 평균 발화 간격 계산
        avg_gap = target_duration / turn_count
        
        timestamps = [start_time]
        current_time = start_time
        
        for i in range(1, turn_count):
            # [advice from AI] 발화 간격에 자연스러운 변동 추가
            # 상담사 응답은 좀 더 빠르고, 고객 발화 후에는 잠시 대기
            is_agent_turn = (i % 2 == 0)  # 짝수 턴은 상담사
            
            if is_agent_turn:
                # 상담사는 2~8초 후 응답
                gap = random.uniform(2, min(8, avg_gap * 0.5))
            else:
                # 고객은 5~20초 후 발화 (생각 시간)
                gap = random.uniform(5, min(20, avg_gap * 1.5))
            
            # 가끔 긴 대기 시간 (정보 조회 등)
            if random.random() < 0.1:  # 10% 확률
                gap += random.randint(10, 30)  # 추가 대기
            
            current_time = current_time + timedelta(seconds=gap)
            timestamps.append(current_time)
        
        # 마지막 발화 후 종료
        end_time = current_time + timedelta(seconds=random.randint(2, 5))
        
        return timestamps, end_time
    
    def distribute_calls_across_day(
        self,
        date: datetime,
        count: int
    ) -> List[datetime]:
        """
        하루 동안의 상담 시작 시간 분포 생성
        
        Args:
            date: 날짜
            count: 해당 날짜의 상담 건수
            
        Returns:
            상담 시작 시간 리스트
        """
        start_times = []
        
        for _ in range(count):
            start_time = self.generate_call_start_time(date)
            start_times.append(start_time)
        
        # 시간순 정렬
        start_times.sort()
        
        return start_times


# [advice from AI] 싱글톤 인스턴스
_generator: TimeGenerator = None


def get_time_generator() -> TimeGenerator:
    """TimeGenerator 싱글톤 반환"""
    global _generator
    if _generator is None:
        _generator = TimeGenerator(
            work_start_hour=config.work_start_hour,
            work_end_hour=config.work_end_hour,
            min_gap=config.min_utterance_gap,
            max_gap=config.max_utterance_gap,
        )
    return _generator

