# [advice from AI] 통신사 도메인 설정
"""
통신사 콜센터 도메인 - 요금제, 기기, 통화품질, 로밍 등
"""
from typing import List
from src.domains.base import (
    BaseDomain, DomainRegistry, CategoryInfo, 
    SpecialIssueInfo, CustomerTypeInfo
)


@DomainRegistry.register
class TelecomDomain(BaseDomain):
    """통신사 도메인"""
    
    @property
    def domain_id(self) -> str:
        return "telecom"
    
    @property
    def domain_name(self) -> str:
        return "통신"
    
    @property
    def company_name(self) -> str:
        return "스마트텔레콤"
    
    @property
    def greeting_template(self) -> str:
        return "안녕하세요, {company_name} 고객센터입니다. {agent_name} 상담사입니다. 어떻게 도와드릴까요?"
    
    def get_categories(self) -> List[CategoryInfo]:
        return [
            CategoryInfo(
                name="요금제",
                sub_categories=["요금제변경", "요금조회", "요금이의", "부가서비스", "할인문의"],
                scenarios=[
                    "요금제를 바꾸고 싶어요",
                    "이번 달 요금이 왜 이렇게 많이 나왔죠?",
                    "데이터가 부족해서 요금제 업그레이드하려고요",
                    "쓰지 않는 부가서비스 해지해주세요",
                    "가족결합 할인 받고 싶어요",
                    "결합할인 조건이 뭔가요?",
                ],
                ratio=0.30
            ),
            CategoryInfo(
                name="기기",
                sub_categories=["기기변경", "할부문의", "분실신고", "보험청구", "AS문의"],
                scenarios=[
                    "핸드폰 바꾸려고 하는데요",
                    "할부금이 얼마나 남았나요?",
                    "핸드폰을 잃어버렸어요",
                    "화면이 깨졌는데 보험 청구하려고요",
                    "AS 센터가 어디 있나요?",
                ],
                ratio=0.20
            ),
            CategoryInfo(
                name="통화/데이터",
                sub_categories=["통화품질", "데이터속도", "데이터충전", "국제전화"],
                scenarios=[
                    "통화 품질이 안 좋아요",
                    "데이터가 느려요",
                    "데이터 충전하고 싶어요",
                    "해외 전화 요금이 궁금해요",
                    "집에서 전화가 안 터져요",
                ],
                ratio=0.15
            ),
            CategoryInfo(
                name="로밍",
                sub_categories=["로밍신청", "로밍요금", "로밍해제", "해외데이터"],
                scenarios=[
                    "해외여행 가는데 로밍 신청하려고요",
                    "로밍 요금이 얼마예요?",
                    "로밍 해제해주세요",
                    "해외에서 데이터 쓰려면 어떻게 해요?",
                ],
                ratio=0.10
            ),
            CategoryInfo(
                name="해지/번호이동",
                sub_categories=["해지문의", "번호이동", "일시정지", "재개통"],
                scenarios=[
                    "해지하려고 하는데요",
                    "번호 이동하려면 어떻게 해야 하나요?",
                    "한동안 안 쓸 건데 일시정지 되나요?",
                    "정지했던 거 다시 쓰려고요",
                ],
                ratio=0.15
            ),
            CategoryInfo(
                name="기타",
                sub_categories=["멤버십", "포인트", "이벤트", "앱문의"],
                scenarios=[
                    "멤버십 혜택이 뭐가 있어요?",
                    "포인트 사용하려고요",
                    "이벤트 참여하고 싶어요",
                    "앱이 안 열려요",
                ],
                ratio=0.10
            ),
        ]
    
    def get_special_issues(self) -> List[SpecialIssueInfo]:
        return [
            SpecialIssueInfo(
                name="기지국 장애",
                code="base_station_failure",
                description="특정 지역 기지국 장애로 통신 불가",
                affected_categories=["통화/데이터"],
                ratio_changes={
                    "요금제": 0.15,
                    "기기": 0.10,
                    "통화/데이터": 0.50,
                    "로밍": 0.05,
                    "해지/번호이동": 0.10,
                    "기타": 0.10,
                }
            ),
            SpecialIssueInfo(
                name="신규 요금제 출시",
                code="new_plan_launch",
                description="새로운 요금제 출시로 변경 문의 급증",
                affected_categories=["요금제"],
                ratio_changes={
                    "요금제": 0.55,
                    "기기": 0.15,
                    "통화/데이터": 0.10,
                    "로밍": 0.05,
                    "해지/번호이동": 0.10,
                    "기타": 0.05,
                }
            ),
            SpecialIssueInfo(
                name="해킹 사고",
                code="hacking_incident",
                description="개인정보 유출 우려로 문의 급증",
                affected_categories=["기타", "기기"],
                ratio_changes={
                    "요금제": 0.10,
                    "기기": 0.20,
                    "통화/데이터": 0.10,
                    "로밍": 0.05,
                    "해지/번호이동": 0.15,
                    "기타": 0.40,
                }
            ),
            SpecialIssueInfo(
                name="대규모 통화 장애",
                code="major_outage",
                description="전국적인 통화/데이터 장애 발생",
                affected_categories=["통화/데이터", "요금제"],
                ratio_changes={
                    "요금제": 0.25,
                    "기기": 0.05,
                    "통화/데이터": 0.45,
                    "로밍": 0.05,
                    "해지/번호이동": 0.15,
                    "기타": 0.05,
                }
            ),
        ]
    
    def get_customer_types(self) -> List[CustomerTypeInfo]:
        return [
            CustomerTypeInfo(
                name="일반",
                code="normal",
                ratio=0.78,
                characteristics="일반적인 문의, 협조적인 태도"
            ),
            CustomerTypeInfo(
                name="VIP",
                code="vip",
                ratio=0.07,
                characteristics="장기 고객, 프리미엄 요금제, 특별 케어 기대"
            ),
            CustomerTypeInfo(
                name="진상",
                code="difficult",
                ratio=0.10,
                characteristics="요금 불만, 서비스 불만, 강한 항의"
            ),
            CustomerTypeInfo(
                name="고령",
                code="elderly",
                ratio=0.05,
                characteristics="기기 사용 어려움, 상세 설명 필요"
            ),
        ]
    
    def get_product_samples(self) -> List[str]:
        return [
            "5G 프리미엄 요금제",
            "5G 심플 요금제",
            "LTE 데이터 무제한",
            "시니어 요금제",
            "청소년 요금제",
            "갤럭시 S24 울트라",
            "아이폰 15 프로맥스",
            "갤럭시 Z폴드5",
            "아이폰 SE",
            "갤럭시 A54",
            "인터넷 기가라이트",
            "TV 프리미엄",
            "결합상품 올인원",
            "와이파이 에그",
            "스마트워치 요금제",
        ]

